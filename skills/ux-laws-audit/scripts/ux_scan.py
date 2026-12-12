#!/usr/bin/env python3
"""ux_scan.py: a static pre-scan for the UX laws audit.

Reads HTML, CSS, JSX, TSX, Vue and Svelte source (Tailwind classes included)
and flags likely problems for the nine UX laws and their accessibility guard
rails. It does not render the page, so every result is a lead to confirm on
the real screen, not a finding.

Usage:
    python3 ux_scan.py <file or folder> [more paths] [--json] [--strict]

Exit codes: 0 no FAIL (WARN and INFO may still print), 2 at least one FAIL
(or at least one WARN with --strict; INFO never fails the run), 1 could not
read the input or unknown option. Files over 1 MB and *.min.* files are
skipped as generated code. Standard library only, Python 3.8 or newer.
"""

import bisect
import json
import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte", ".js", ".ts"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", "out", "coverage", ".svelte-kit", "vendor", "storybook-static"}
MAX_BYTES = 1000000  # larger files are usually generated; skipped with a note
ICON_LIBS = re.compile(r"lucide|heroicons|react-icons|radix-ui/react-icons|tabler/icons|phosphor|@mui/icons|feather|iconify|fontawesome")

# Tailwind font sizes and their default line heights, in px.
TW_TEXT = {"xs": (12, 16), "sm": (14, 20), "base": (16, 24), "lg": (18, 28), "xl": (20, 28),
           "2xl": (24, 32), "3xl": (30, 36), "4xl": (36, 40), "5xl": (48, 48), "6xl": (60, 60),
           "7xl": (72, 72), "8xl": (96, 96), "9xl": (128, 128)}
NEUTRALS = {"gray", "slate", "zinc", "neutral", "stone", "white", "black", "transparent",
            "background", "muted", "card", "popover", "accent", "secondary", "inherit", "current"}
SEMANTIC = {"red", "destructive", "rose"}
CHROMATIC = r"(?:primary|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|brand)"

SEV_ORDER = {"FAIL": 0, "WARN": 1, "INFO": 2}

RULES = {
    "tap-target": ("Fitts", "Raise the tappable height with padding (44 pt iOS, 48 dp Android, 44 CSS px for primary web controls). Keep the label size."),
    "tap-target-floor": ("Fitts", "Below the WCAG 2.2 AA floor of 24 x 24 CSS px. Enlarge it, or give it 24 px of clear space."),
    "checkbox-target": ("Fitts", "Make the label clickable (wrap the input in <label> or use htmlFor) so the target is the whole row."),
    "equal-primaries": ("Hick, Von Restorff", "Keep one filled primary per region; make the other outline, ghost or text style."),
    "accent-families": ("Von Restorff, Aesthetic-usability", "Reserve one accent for interactive primaries; move other colours to tokens for states or decoration."),
    "long-form": ("Miller", "Cut or defer fields that are not needed now, and group the rest under headings. Split into steps only along natural groups."),
    "placeholder-label": ("Miller, guard rail", "Add a visible label; placeholder text disappears as soon as people type."),
    "type-scale": ("Aesthetic-usability", "Map one-off sizes to the type scale tokens."),
    "spacing-scale": ("Aesthetic-usability", "Map one-off spacing to the spacing scale (4 or 8 px base)."),
    "loader-no-status": ("Doherty, guard rail", "Announce the wait: role=\"status\" or aria-live on the loader, with text that says what is happening."),
    "blank-while-loading": ("Doherty", "Render a skeleton of the coming layout instead of nothing."),
    "steps-no-progress": ("Goal-gradient", "Show where people are: \"Step 2 of 4\" or a labelled stepper. Count only real completed work as progress."),
    "no-reduced-motion": ("Guard rail", "Respect prefers-reduced-motion (Tailwind motion-reduce:, CSS @media, or useReducedMotion)."),
    "icon-button-no-name": ("Jakob, guard rail", "Give icon-only buttons an accessible name: aria-label, or visually hidden text."),
    "bare-ending": ("Peak-end", "End on the outcome: show what the person now has and the next step, not only a confirmation and OK."),
    "side-stripe": ("Aesthetic-usability, house rule", "Replace the one-side coloured stripe with a full hairline border, a background tint or a label."),
}


class Finding:
    def __init__(self, sev, rule, path, line, msg):
        self.sev, self.rule, self.path, self.line, self.msg = sev, rule, path, line, msg

    def as_dict(self):
        return {"severity": self.sev, "rule": self.rule, "law": RULES[self.rule][0],
                "file": self.path, "line": self.line, "message": self.msg, "fix": RULES[self.rule][1]}


# ---------- reading ----------

def collect(paths):
    files = []
    for p in paths:
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
                for n in sorted(names):
                    if os.path.splitext(n)[1].lower() in EXTS and ".min." not in n:
                        files.append(os.path.join(root, n))
        else:
            raise FileNotFoundError(p)
    out = []
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        try:
            if os.path.getsize(f) > MAX_BYTES:
                SKIPPED.append(f)
                continue
            with open(f, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        if ext in (".js", ".ts") and "className" not in text and "class=" not in text:
            continue
        if ext in (".js", ".ts") and re.search(r"\b(?:describe|it|test)\(", text):
            continue
        out.append((f, ext, text))
    return out


SKIPPED = []
_LINES = {"text": None, "starts": [0]}


def line_of(text, idx):
    if _LINES["text"] is not text:
        _LINES["text"] = text
        _LINES["starts"] = [0] + [m.end() for m in re.finditer("\n", text)]
    return bisect.bisect_right(_LINES["starts"], idx)


def tags(text):
    """Yield (name, attrs, start, end, self_closing) for each opening tag, skipping > inside quotes and braces."""
    i, n = 0, len(text)
    while True:
        i = text.find("<", i)
        if i < 0 or i + 1 >= n:
            return
        if not (text[i + 1].isalpha()):
            i += 1
            continue
        m = re.match(r"<([A-Za-z][\w.\-]*)", text[i:])
        name = m.group(1)
        j, depth, quote = i + len(m.group(0)), 0, None
        while j < n:
            c = text[j]
            if quote:
                if c == quote:
                    quote = None
            elif c in "\"'`":
                quote = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth = max(0, depth - 1)
            elif c == ">" and depth == 0:
                break
            j += 1
        attrs = text[i + len(m.group(0)):j]
        yield name, attrs, i, j + 1, attrs.rstrip().endswith("/")
        i = j + 1


def attr(attrs, name):
    m = re.search(r"(?<![\w-])" + re.escape(name) + r"\s*=\s*(\"[^\"]*\"|'[^']*'|\{)", attrs)
    if not m:
        return None
    v = m.group(1)
    if v != "{":
        return v[1:-1]
    j, depth = m.end(), 1
    while j < len(attrs) and depth:
        depth += {"{": 1, "}": -1}.get(attrs[j], 0)
        j += 1
    return attrs[m.end():j - 1]


def classes(attrs):
    raw = (attr(attrs, "className") or "") + " " + (attr(attrs, "class") or "")
    strings = re.findall(r"\"([^\"]*)\"|'([^']*)'|`([^`]*)`", raw)
    if strings:
        raw = " ".join(a or b or c for a, b, c in strings) + " " + raw
    return [t for t in re.split(r"\s+", raw) if t and re.match(r"^[!\w:\[\]\-./#%()]+$", t)]


def base(token):
    return token.split(":")[-1].lstrip("!")


def tw_px(value):
    """Tailwind spacing value to px, or None."""
    if value == "px":
        return 1.0
    m = re.match(r"^\[(\d+(?:\.\d+)?)(px|rem)\]$", value)
    if m:
        return float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
    if re.match(r"^\d+(?:\.\d+)?$", value):
        return float(value) * 4
    return None


# ---------- shadcn/ui Button sizes ----------

def button_sizes(files):
    """Read size variants from a components/ui/button file if present (shadcn/ui pattern)."""
    for f, ext, text in files:
        norm = f.replace("\\", "/")
        if re.search(r"components/ui/button\.(t|j)sx?$", norm):
            m = re.search(r"size\s*:\s*\{(.*?)\}", text, re.S)
            if not m:
                continue
            sizes = {}
            for key, val in re.findall(r"[\"']?([\w-]+)[\"']?\s*:\s*[\"'`]([^\"'`]*)[\"'`]", m.group(1)):
                h = re.search(r"(?<![\w-])(?:h|size)-(\[?[\d.]+(?:px|rem)?\]?)", val)
                if h:
                    sizes[key] = tw_px(h.group(1))
            return sizes
    return {}


# ---------- checks ----------

def label_just_before(near, id_):
    """True when a label sits between the previous field and this one and does not point at another field."""
    seg = re.split(r"<(?:input|Input|textarea|Textarea|select|Select)\b", near)[-1]
    for m in re.finditer(r"<(label|Label|FormLabel)\b([^>]*)>", seg):
        target = attr(m.group(2), "htmlFor") or attr(m.group(2), "for")
        if not target or (id_ and target == id_):
            return True
    return False


BUTTONISH = re.compile(r"^(button|Button|IconButton|a|Link|NavLink|input|summary)$")


def element_height(cls, name, attrs, shadcn):
    # Touch is judged at phone width, so only unprefixed classes count
    # (md:h-8 applies on larger screens). Take the larger of h-*, min-h-*, size-*.
    best = None
    for c in cls:
        if c != base(c):
            continue
        m = re.match(r"^(?:min-h|h|size)-(.+)$", c)
        if m:
            v = tw_px(m.group(1))
            if v is not None and (best is None or v > best[0]):
                best = (v, "class " + c)
    if best:
        return best
    if name == "Button" and shadcn:
        size = attr(attrs, "size") or "default"
        if size in shadcn and shadcn[size]:
            return shadcn[size], 'Button size="%s"' % size
    m = re.search(r"height\s*:\s*['\"]?(\d+)(?:px)?", attr(attrs, "style") or "")
    if m:
        return float(m.group(1)), "inline style"
    return None, None


def is_buttonish(name, attrs, cls):
    if not BUTTONISH.match(name):
        return attr(attrs, "role") == "button"
    if name in ("a", "Link", "NavLink"):
        return any(re.search(r"btn|button", c) for c in cls) or any(re.match(r"^bg-" + CHROMATIC, base(c)) for c in cls)
    if name == "input":
        return (attr(attrs, "type") or "").lower() in ("submit", "button", "reset")
    return True


def filled_primary(name, attrs, cls):
    variant = attr(attrs, "variant")
    if variant and variant not in ("default", "primary", "contained", "solid"):
        return None
    for c in cls:
        b = base(c)
        if c != b:
            continue
        m = re.match(r"^bg-(" + CHROMATIC + r")(?:-(\d{3}))?$", b)
        if m and (not m.group(2) or int(m.group(2)) >= 400):
            return m.group(1)
    if name == "Button" and not variant and not any(base(c).startswith("bg-") for c in cls):
        return "primary"
    return None


def scan_file(path, ext, text, shadcn, out, project):
    is_markup = ext not in (".css", ".scss")
    style_text = text
    if is_markup:
        tag_list = list(tags(text))
        icon_names = set()
        for im in re.finditer(r"import\s*\{([^}]*)\}\s*from\s*[\"']([^\"']+)[\"']", text):
            if ICON_LIBS.search(im.group(2)):
                icon_names.update(n.split(" as ")[-1].strip() for n in im.group(1).split(","))
        primaries = []
        unlabelled = []
        for name, attrs, start, end, selfc in tag_list:
            cls = classes(attrs)
            ln = line_of(text, start)
            # --- tap targets ---
            if is_buttonish(name, attrs, cls):
                h, why = element_height(cls, name, attrs, shadcn)
                if h is not None and h < 44 and why.startswith("Button size="):
                    # Size comes from the shared button component: report once per size, not per use
                    project["shadcn_uses"].setdefault((why, h), []).append((path, ln))
                    h = None
                if h is not None and h < 24:
                    out.append(Finding("FAIL", "tap-target-floor", path, ln, "<%s> about %d px tall (%s)" % (name, h, why)))
                elif h is not None and h < 44:
                    out.append(Finding("WARN", "tap-target", path, ln,
                                       "<%s> about %d px tall (%s): fine for desktop pointers, small for touch" % (name, h, why)))
                fam = filled_primary(name, attrs, cls)
                if fam:
                    primaries.append((ln, name, fam))
                    project["accents"].setdefault(fam, (path, ln))
                # icon-only button with no name
                if name in ("button", "Button", "IconButton") and not selfc:
                    close = re.search(r"</%s\s*>" % re.escape(name), text[end:end + 4000])
                    if close:
                        inner = text[end:end + close.start()]
                        has_name = re.search(r"aria-label|aria-labelledby|title=", attrs) or "sr-only" in inner \
                            or "visually-hidden" in inner
                        comps = re.findall(r"<(svg|[A-Z][\w.]*)", inner)
                        only_icons = "{" not in inner and comps and \
                            all(c == "svg" or c.endswith("Icon") or c in icon_names for c in comps) and \
                            not re.sub(r"<[^>]*>", "", re.sub(r"<svg.*?</svg>", "", inner, flags=re.S)).strip()
                        if only_icons and not has_name:
                            out.append(Finding("FAIL", "icon-button-no-name", path, ln, "<%s> holds only an icon and has no accessible name" % name))
            # --- checkbox / radio ---
            if name == "input" and (attr(attrs, "type") or "").lower() in ("checkbox", "radio"):
                h, why = element_height(cls, name, attrs, shadcn)
                id_ = attr(attrs, "id")
                labelled = (id_ and re.search(r"(?:htmlFor|for)\s*=\s*[\"']%s[\"']" % re.escape(id_), text)) or \
                    text.rfind("<label", 0, start) > text.rfind("</label", 0, start)
                if h is not None and h < 24 and not labelled:
                    out.append(Finding("WARN", "checkbox-target", path, ln, "%s is %d px with no clickable label" % (attr(attrs, "type"), h)))
            # --- placeholder as the only label ---
            if name in ("input", "Input", "textarea", "Textarea") and attr(attrs, "placeholder") is not None:
                t = (attr(attrs, "type") or "").lower()
                if t not in ("hidden", "submit", "button", "checkbox", "radio", "search"):
                    id_ = attr(attrs, "id")
                    near = text[max(0, start - 400):start]
                    labelled = attr(attrs, "aria-label") or attr(attrs, "aria-labelledby") or \
                        (id_ and re.search(r"(?:htmlFor|for)\s*=\s*[\"'{]+%s" % re.escape(id_), text)) or \
                        label_just_before(near, id_) or \
                        near.rfind("<label") > near.rfind("</label")
                    if not labelled:
                        unlabelled.append((ln, name, (attr(attrs, "placeholder") or "")[:40]))
            # --- side stripe (house rule) ---
            bases = [base(c) for c in cls if c == base(c)]
            stripe = [b for b in bases if re.match(r"^border-[ltbrse]-(\d+|\[\d+px\])$", b) and not b.endswith("-0") and not b.endswith("-1")]
            colour = [b for b in bases if re.match(r"^border-(" + CHROMATIC + r")", b) or re.match(r"^border-(l|t|b|r|s|e)-(" + CHROMATIC + r")", b)]
            if stripe and colour and name not in ("input", "Input", "hr"):
                out.append(Finding("WARN", "side-stripe", path, ln, "%s with %s on <%s>" % (stripe[0], colour[0], name)))
        if unlabelled:
            ln, nm, ph = unlabelled[0]
            more = " and %d more" % (len(unlabelled) - 1) if len(unlabelled) > 1 else ""
            out.append(Finding("WARN", "placeholder-label", path, ln,
                               "<%s placeholder=\"%s\">%s use placeholder text as the only label" % (nm, ph, more)))
        # bare ending (peak-end)
        for m in re.finditer(r">\s*(Complete|Completed|Success|Done|All done|You're all set|Thank you)!?\s*<", text):
            after = text[m.end():m.end() + 400]
            btn = re.search(r"<(button|Button)\b[^>]*>\s*(OK|Ok|Okay|Close|Done|Continue)\s*</(button|Button)>", after)
            if btn and not re.search(r"\{[^}]*\}", after[:btn.start()]):
                out.append(Finding("INFO", "bare-ending", path, line_of(text, m.start()),
                                   "\"%s\" followed only by an %s button" % (m.group(1), btn.group(2))))
        # equal-weight filled primaries close together
        primaries.sort()
        flagged = set()
        lines = text.split("\n")
        for a, b in zip(primaries, primaries[1:]):
            between = "\n".join(lines[a[0] - 1:b[0] - 1])
            other_branch = re.search(r"^\s*\)\s*\}\s*$|(?:&&|\?|:)\s*\(\s*$|</form>", between, re.M)
            same_line_ternary = a[0] == b[0] and re.search(r"\?.*:", lines[a[0] - 1])
            if b[0] - a[0] <= 12 and a[0] not in flagged and not other_branch and not same_line_ternary:
                out.append(Finding("WARN", "equal-primaries", path, a[0],
                                   "two filled primary buttons close together (lines %d and %d)" % (a[0], b[0])))
                flagged.add(a[0])
        # forms
        blocks = [(m.start(), m.end()) for m in re.finditer(r"<form\b.*?</form\s*>", text, re.S)] or ([(0, len(text))] if ext != ".html" else [])
        for s, e in blocks:
            chunk = text[s:e]
            fields = [m for m in re.finditer(r"<(input|Input|select|Select|textarea|Textarea)\b([^>]*)", chunk)
                      if not re.search(r"type\s*=\s*[\"'](hidden|submit|button|reset)[\"']", m.group(2))]
            fields = [m for m in fields if not (m.group(1) in ("Select",) and "SelectTrigger" in m.group(0))]
            grouped = re.search(r"<(fieldset|legend|h2|h3|h4|FieldGroup|FormSection|section)\b", chunk)
            n = len(fields)
            if n > 12 or (n > 7 and not grouped):
                out.append(Finding("WARN", "long-form", path, line_of(text, s),
                                   "%d fields in one %s%s" % (n, "form" if chunk.startswith("<form") else "file",
                                                               "" if grouped else " with no headings or fieldsets")))
        # loaders
        loader_lines = set()
        for m in re.finditer(r"animate-spin|<(Loader2|Spinner|CircularProgress|ClipLoader|Oval)\b|class(Name)?=[\"'][^\"']*\bspinner\b|>\s*Loading\.\.\.", text):
            if line_of(text, m.start()) in loader_lines:
                continue
            loader_lines.add(line_of(text, m.start()))
            win = text[max(0, m.start() - 500):m.end() + 400]
            if not re.search(r"role\s*=\s*[\"']status|aria-live|aria-busy|sr-only|<output\b", win):
                out.append(Finding("WARN", "loader-no-status", path, line_of(text, m.start()), "loader with no status announcement"))
        for m in re.finditer(r"if\s*\(\s*(?:is)?[Ll]oading\w*\s*\)\s*\{?\s*return\s+null|(?:is)?[Ll]oading\w*\s*\?\s*null\b|(?:is)?[Ll]oading\w*\s*&&\s*null", text):
            out.append(Finding("WARN", "blank-while-loading", path, line_of(text, m.start()), "renders nothing while loading"))
        # steps with no progress
        if re.search(r"\bset(Current|Active)?Step\b|\b(current|active)Step\b|useState\(\s*[01]\s*\)[^\n]*[Ss]tep", text):
            if not re.search(r"role\s*=\s*[\"']progressbar|<progress\b|<Progress\b|Stepper|aria-valuenow|[Ss]tep\s*\{[^}]*\}\s*of|of\s*\{\s*(total|steps)", text):
                m = re.search(r"[Ss]tep", text)
                out.append(Finding("WARN", "steps-no-progress", path, line_of(text, m.start()), "multi-step state with no progress indicator in this file"))
        # collect styles from markup
        style_text = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S)) + " " + \
            " ".join(re.findall(r"style\s*=\s*\"([^\"]*)\"", text))
        for name, attrs, start, end, selfc in tag_list:
            ln = line_of(text, start)
            for c in classes(attrs):
                b = base(c)
                m = re.match(r"^text-(xs|sm|base|lg|[2-9]?xl)$", b)
                if m:
                    project["sizes"].setdefault(str(TW_TEXT[m.group(1)][0]) + "px", (path, ln))
                m = re.match(r"^text-\[(\d+(?:\.\d+)?)(px|rem)\]$", b)
                if m:
                    px = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
                    project["sizes"].setdefault("%gpx" % px, (path, ln))
                    project["oneoff_sizes"].append((path, ln, b))
                m = re.match(r"^-?(?:p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|gap|gap-x|gap-y|space-x|space-y)-\[(\d+(?:\.\d+)?)px\]$", b)
                if m and float(m.group(1)) % 4 and float(m.group(1)) > 2:
                    project["oneoff_space"].append((path, ln, b))
        if re.search(r"animate-(?!spin|pulse|none)[\w\[]|framer-motion|@keyframes|<motion\.", text):
            project["animated"].setdefault(path, line_of(text, re.search(r"animate-(?!spin|pulse|none)[\w\[]|framer-motion|@keyframes|<motion\.", text).start()))
    # CSS (files and <style> blocks)
    css_src = text if not is_markup else style_text
    for m in re.finditer(r"font-size\s*:\s*(\d+(?:\.\d+)?)(px|rem)", css_src):
        px = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
        project["sizes"].setdefault("%gpx" % px, (path, line_of(text, text.find(m.group(0))) if m.group(0) in text else 0))
    for m in re.finditer(r"(?:margin|padding|gap)(?:-\w+)?\s*:\s*([^;}\"]+)", css_src):
        for v in re.findall(r"(\d+(?:\.\d+)?)px", m.group(1)):
            if float(v) % 4 and float(v) > 2:
                ln = line_of(text, text.find(m.group(0))) if m.group(0) in text else 0
                project["oneoff_space"].append((path, ln, m.group(0).strip()[:40]))
    for m in re.finditer(r"border-(?:left|right|top|bottom|inline-start)\s*:\s*([3-9]|\d{2,})px\s+solid\s+(?!#?(?:e5e7eb|ddd|eee|ccc)\b)", css_src):
        ln = line_of(text, text.find(m.group(0))) if m.group(0) in text else 0
        out.append(Finding("WARN", "side-stripe", path, ln, m.group(0).strip()[:50]))
    for m in re.finditer(r"(?:min-)?height\s*:\s*(\d+)px", css_src):
        pre = css_src[max(0, m.start() - 200):m.start()]
        sel = pre[pre.rfind("}") + 1:].split("{")[0].strip() if "{" in pre else ""
        if re.search(r"button|\.btn|\[type=.?submit|\[role=.?button", sel):
            h = int(m.group(1))
            ln = line_of(text, text.find(m.group(0))) if m.group(0) in text else 0
            if h < 24:
                out.append(Finding("FAIL", "tap-target-floor", path, ln, "%s { height: %dpx }" % (sel[-40:], h)))
            elif h < 44:
                out.append(Finding("WARN", "tap-target", path, ln, "%s { height: %dpx }: small for touch" % (sel[-40:], h)))
    if re.search(r"@keyframes|animation\s*:", css_src):
        project["animated"].setdefault(path, 1)
    if re.search(r"prefers-reduced-motion|motion-reduce:|motion-safe:|useReducedMotion|reducedMotion", text):
        project["reduced"] = True


def scan(paths):
    files = collect(paths)
    shadcn = button_sizes(files)
    out = []
    project = {"accents": {}, "sizes": {}, "oneoff_sizes": [], "oneoff_space": [], "animated": {}, "reduced": False, "shadcn_uses": {}}
    for f, ext, text in files:
        scan_file(f, ext, text, shadcn, out, project)
    for (why, h), uses in project["shadcn_uses"].items():
        p, ln = uses[0]
        nfiles = len({u[0] for u in uses})
        where = "%d use%s in %d file%s, first here" % (len(uses), "" if len(uses) == 1 else "s", nfiles, "" if nfiles == 1 else "s")
        if h < 24:
            out.append(Finding("FAIL", "tap-target-floor", p, ln, "<Button> about %d px tall (%s in the button component): %s" % (h, why, where)))
        else:
            out.append(Finding("WARN", "tap-target", p, ln, "<Button> about %d px tall (%s in the button component): small for touch; %s" % (h, why, where)))
    fams = [k for k in project["accents"] if k not in SEMANTIC and k not in NEUTRALS]
    if len(fams) > 1:
        p, ln = project["accents"][fams[1]]
        out.append(Finding("WARN", "accent-families", p, ln, "filled buttons use %d accent colours: %s" % (len(fams), ", ".join(fams))))
    if len(project["sizes"]) > 8:
        p, ln = next(iter(project["sizes"].values()))
        out.append(Finding("WARN", "type-scale", p, ln, "%d different font sizes: %s" % (
            len(project["sizes"]), ", ".join(sorted(project["sizes"], key=lambda s: float(s[:-2]))))))
    if project["oneoff_sizes"]:
        p, ln, b = project["oneoff_sizes"][0]
        out.append(Finding("INFO", "type-scale", p, ln, "%d one-off font size%s, first: %s" % (len(project["oneoff_sizes"]), "" if len(project["oneoff_sizes"]) == 1 else "s", b)))
    if project["oneoff_space"]:
        p, ln, b = project["oneoff_space"][0]
        out.append(Finding("WARN", "spacing-scale", p, ln, "%d spacing value%s off a 4 px scale, first: %s" % (len(project["oneoff_space"]), "" if len(project["oneoff_space"]) == 1 else "s", b)))
    if project["animated"] and not project["reduced"]:
        p, ln = next(iter(project["animated"].items()))
        out.append(Finding("WARN", "no-reduced-motion", p, ln, "animation found and no reduced-motion handling anywhere"))
    out.sort(key=lambda x: (SEV_ORDER[x.sev], x.path, x.line))
    return out, len(files)


def main(argv):
    args = [a for a in argv if not a.startswith("-")]
    flags = {a for a in argv if a.startswith("-")}
    if flags & {"--help", "-h"}:
        print(__doc__)
        return 0
    unknown = flags - {"--json", "--strict"}
    if unknown:
        print("unknown option: %s (use --json, --strict or --help)" % ", ".join(sorted(unknown)), file=sys.stderr)
        return 1
    if not args:
        print(__doc__, file=sys.stderr)
        return 1
    try:
        findings, n = scan(args)
    except FileNotFoundError as e:
        print("could not read: %s" % e, file=sys.stderr)
        return 1
    if n == 0:
        print("no readable source files found", file=sys.stderr)
        return 1
    if "--json" in flags:
        print(json.dumps({"files": n, "skipped_large": SKIPPED, "findings": [f.as_dict() for f in findings]}, indent=2))
    else:
        for f in findings:
            print("%-4s %-20s %-19s %s:%d  %s" % (f.sev, f.rule, RULES[f.rule][0].split(",")[0], f.path, f.line, f.msg))
            print("     fix: %s" % RULES[f.rule][1])
        c = {s: sum(1 for f in findings if f.sev == s) for s in SEV_ORDER}
        print("\n%d file%s read. %d FAIL, %d WARN, %d INFO. These are leads: confirm each on the rendered screen." % (n, "" if n == 1 else "s", c["FAIL"], c["WARN"], c["INFO"]))
        if SKIPPED:
            print("Skipped %d file%s over 1 MB (usually generated): %s" % (len(SKIPPED), "" if len(SKIPPED) == 1 else "s", ", ".join(SKIPPED[:3]) + (" ..." if len(SKIPPED) > 3 else "")))
    bad = any(f.sev == "FAIL" for f in findings) or ("--strict" in flags and any(f.sev == "WARN" for f in findings))
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
