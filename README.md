# UX Laws Audit for Claude

A Claude skill that audits an app or website screen by screen against nine UX laws, the way a senior product designer would. It checks each law as the research states it, not as the viral shorthand states it, judges sizes by platform (iOS, Android, mobile web, desktop web), puts evidence on every finding, and reports before it changes anything.

It returns one table ordered by what a new user sees first, with severity and effort for each fix. Then it stops and waits. You pick the fixes, and it makes them one screen at a time with a before and after check.

Works in claude.ai, Claude Code, and any AI builder that takes a prompt (Lovable, Bolt, Cursor, v0).

## What changes from the prompt going round

| Popular rule | What the research supports |
|---|---|
| Tap targets at least 44 pt | 44 x 44 pt on iOS, 48 x 48 dp on Android, a 24 x 24 CSS px floor on the web (WCAG 2.2 AA), and 44 x 44 CSS px (WCAG 2.5.5, AAA) as the target for primary controls |
| Primary button in the bottom third | Fits phone flows only. People shift their grip; the screen edges are the hardest to hit precisely |
| No more than 5 choices (Hick) | No fixed number. Sort, group and default long lists; keep one clear primary per region |
| Max 5 form fields (Miller) | Miller is about memory, not field counts. Do not make people remember; cut and group fields |
| Primary is the only thing in the accent colour | Make it the most distinct thing by size, weight and position as well as colour. Colour alone is not enough |
| Respond in under 400 ms (Doherty) | Feedback within about 0.1 s; skeletons or status for 1 to 10 s waits; progress and a way out beyond that |
| Start progress bars partly filled | A head start works even when it is unearned, which is why it gets abused. Count only real work anyway, because faking it misleads people |
| End with a celebration (peak-end) | Fix the worst moment first, then end on the outcome and the next step |

Plus four checks the original leaves out: evidence on every finding, platform split, severity next to effort, and an accessibility floor (contrast, focus, labels, reduced motion) that no fix may break.

## What's inside

| Path | What it is |
|---|---|
| `skills/ux-laws-audit/SKILL.md` | The audit workflow: scope, gather evidence, check, report, stop, fix one screen at a time |
| `skills/ux-laws-audit/references/laws.md` | Each law: what the research says, what to check with numbers, when it is fine, fix patterns, and where the popular version overstates it |
| `skills/ux-laws-audit/references/sources.md` | The research and platform guidelines behind every number |
| `skills/ux-laws-audit/scripts/ux_scan.py` | A code pre-scan for React, Tailwind, shadcn/ui, HTML, CSS, Vue and Svelte. Python 3.8+, standard library only |
| `PROMPT.md` | A paste-in version for builders, no install needed |
| `examples/` | A made-up studio's sign up flow, before and after, with the scanner output and a full sample report |
| `dist/ux-laws-audit.zip` | The skill packed for upload to claude.ai |

## Worked example

`examples/before/Onboarding.tsx` is a sign up flow for Harbour Yoga, a made-up studio, written with common problems: two filled buttons in different colours, 36 px buttons on a phone, ten placeholder-only fields, a blank screen while loading, no step progress, and an ending that says "Complete!" and nothing else.

Three of the twelve rows the skill reports for it:

| # | Screen | Law | What's wrong (evidence) | The fix | Severity 1 to 3 | Effort 1 to 3 |
|---|---|---|---|---|---|---|
| 2 | All | Jakob, guard rail | The close button holds only an X icon with no accessible name, and is 24 px square in the top corner (Onboarding.tsx:13, Code) | Add `aria-label="Close"` and grow the hit area to 44 px with padding | 3 | 1 |
| 5 | Sign up | Miller | 10 fields with placeholder text as the only label and no grouping; labels vanish as people type (lines 20 to 29, Code) | Cut to what a first class needs (name, email, password) and ask the rest later; add visible labels and group under "About you" | 3 | 2 |
| 12 | Finish | Peak-end | Ends on "Complete!" and an OK button, with nothing about what the person now has (lines 50 and 51, Code) | Show two classes that match the level picked and a "Book my first class" button | 2 | 2 |

The scanner gives the leads behind those rows:

```
$ python3 skills/ux-laws-audit/scripts/ux_scan.py examples/before
FAIL icon-button-no-name  Jakob               examples/before/Onboarding.tsx:13  <button> holds only an icon and has no accessible name
WARN placeholder-label    Miller              examples/before/Onboarding.tsx:20  <Input placeholder="First name"> and 9 more use placeholder text as the only label
WARN equal-primaries      Hick                examples/before/Onboarding.tsx:34  two filled primary buttons close together (lines 34 and 35)
...
2 files read. 1 FAIL, 13 WARN, 2 INFO. These are leads: confirm each on the rendered screen.
```

The full scanner output is in `examples/output/before.txt`. The full report, with all twelve rows and the stop line, is in `examples/audit-report-example.md`. The fixed flow in `examples/after/` scans clean.

## What the scanner catches

| Rule | Law | Catches |
|---|---|---|
| `tap-target`, `tap-target-floor`, `checkbox-target` | Fitts | Buttons, button-styled links and submit inputs under the touch size, checkboxes and radios under 24 px with no clickable label, and anything under the 24 px WCAG floor, from Tailwind classes at phone width, CSS, or your shared shadcn button sizes (reported once per size, not once per button) |
| `equal-primaries` | Hick | Two filled primary buttons close together (within 12 lines) |
| `accent-families` | Von Restorff | Filled buttons in more than one accent colour |
| `long-form`, `placeholder-label` | Miller | Long ungrouped forms, and placeholder text used as the only label |
| `blank-while-loading`, `loader-no-status` | Doherty | Blank screens while loading, and spinners with no status text |
| `steps-no-progress` | Goal-gradient | Multi-step state with no progress indicator |
| `type-scale`, `spacing-scale`, `side-stripe` | Aesthetic-usability | More than 8 font sizes and one-off arbitrary sizes, spacing off a 4 px scale, one-side coloured stripes |
| `bare-ending` | Peak-end | A "Success" or "Complete" message followed only by OK or Close |
| `icon-button-no-name`, `no-reduced-motion` | Guard rails | Icon-only buttons with no accessible name, and animation with no reduced-motion handling |

Its output is a list of leads. The skill confirms each one on the rendered screen before it goes in the report.

## Install

### claude.ai (no terminal)
1. Turn on code execution: **Create and edit files** in Settings > Capabilities.
2. Download `ux-laws-audit.zip` from [`dist/`](dist/) or the
   [latest release](../../releases/latest).
3. In Claude, go to **Customize > Skills**, click **+**, then **+ Create skill** > **Upload a
   skill**, and upload the zip.
4. On a Team or Enterprise plan, an organisation owner may need to turn on skills and code
   execution in the organisation settings first.
5. Start a chat, for example:
   - *"Run a UX laws audit on these screenshots of my sign up flow."*
   - *"Here's my React onboarding code. What would a senior product designer fix first?"*

### Claude Code

```bash
git clone https://github.com/MarketingManiac-Farhan/claude-ux-laws-audit.git
mkdir -p ~/.claude/skills
cp -r claude-ux-laws-audit/skills/ux-laws-audit ~/.claude/skills/
```

Then ask Claude Code to audit the UX of the project you are in. With a browser tool available it renders each screen and measures it; without one it works from the code and marks findings as inferred.

### In a builder (Lovable, Bolt, Cursor, v0)

Paste the prompt in `PROMPT.md`.

### Just the scanner

```bash
python3 skills/ux-laws-audit/scripts/ux_scan.py path/to/your/project
python3 skills/ux-laws-audit/scripts/ux_scan.py path/to/your/project --json
```

| Exit code | Meaning |
|---|---|
| 0 | No FAIL. WARN and INFO lines may still print |
| 2 | At least one FAIL, or at least one WARN with `--strict` |
| 1 | Could not read the input, or an unknown option |

INFO never fails the run. Files over 1 MB are skipped with a note; `*.min.*` files are skipped as generated code. Run the tests with `python3 -m unittest discover tests`.

## Limits

- The scanner reads code, not rendered pages. It cannot see sizes set by JavaScript at run time, CSS from external stylesheets it is not given, or contrast. Confirm everything on screen.
- Measuring sizes and timings needs a browser tool. With screenshots only, findings are marked as seen, not measured.
- An audit finds likely problems. It does not replace watching five real people try your main tasks, or your own funnel data.
- It is not a full WCAG audit. It checks the accessibility basics a UX fix must not break.

## More from the same set

- [claude-design-director](https://github.com/MarketingManiac-Farhan/claude-design-director): website design direction where every choice cites a source, with offline checks for the look of AI-made sites
- [claude-shopify-geo-skills](https://github.com/MarketingManiac-Farhan/claude-shopify-geo-skills): Shopify blog articles AI answer engines can quote
- [claude-seo-content-skills](https://github.com/MarketingManiac-Farhan/claude-seo-content-skills): monthly SEO content strategy, writing and client reports from Search Console data
- [claude-authority-stack](https://github.com/MarketingManiac-Farhan/claude-authority-stack): off-page SEO trackers and schema templates
- [claude-job-kit](https://github.com/MarketingManiac-Farhan/claude-job-kit): job posting triage and an ATS-safe CV checker

## Credits

The nine laws as named on [Laws of UX](https://lawsofux.com) by Jon Yablonski. Sizes from Apple's Human Interface Guidelines, Android accessibility guidance and WCAG 2.2. Research by Steven Hoober, Jakob Nielsen, Doherty and Thadani, Nunes and Dreze, Kurosu and Kashimura, and Kahneman and colleagues. Full list in `skills/ux-laws-audit/references/sources.md` and `NOTICE.md`.

Built by Farhan Arshad at Marketing Maniacs.

## Licence

MIT. See `LICENSE`.
