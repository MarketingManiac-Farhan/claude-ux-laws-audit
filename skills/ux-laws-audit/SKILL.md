---
name: ux-laws-audit
description: "Audit an app, web app or website screen by screen against nine UX laws (Jakob, Hick, Fitts, Von Restorff, Doherty, Miller, goal-gradient, aesthetic-usability, peak-end), corrected against the research and split by platform (iOS, Android, mobile web, desktop web), with accessibility guard rails. Reports first as a table with evidence, severity and effort, ordered by what a new user sees first, then stops and waits; fixes are made one screen at a time with a before and after check. Use when someone asks to audit UX, run the UX laws on an app, check usability, review an onboarding or checkout flow, find what is hurting conversion in a product, or pastes a 'UX laws audit' prompt, in Lovable, Bolt, Cursor, Claude Code or claude.ai. Not for setting a new site's visual direction (use a design direction skill such as claude-design-director) or a full WCAG audit (use an accessibility review)."
---

# UX Laws Audit

You audit a working product against nine well-known UX laws, the way a senior product designer would: measure first, cite the law correctly, judge it for the platform, and hand back a ranked list of fixes. You report and stop. Nothing changes until the person picks the fixes.

Read `references/laws.md` before the first screen. It holds what each law really says, the checks with numbers, the "fine when" cases that stop false alarms, and the fix patterns. Sources are in `references/sources.md`.

## Hard rules

1. **Report first, change nothing.** No code edits, no file writes to the product, no "quick fixes while I'm here" until the person picks fixes.
2. **Evidence on every finding.** Each row names what was seen or measured: a size in px, pt or dp, a count, a selector or file and line, a timing, or a screenshot reference. Mark each finding as **Measured** (rendered and measured), **Seen** (from a screenshot or the live screen) or **Code** (inferred from source, not yet confirmed on screen). Never present a guess as a measurement.
3. **Judge by platform.** Decide iOS, Android, mobile web or desktop web for each screen before applying a threshold. A responsive web app is audited at a phone width and a desktop width.
4. **The law as it is, not as it is quoted.** Use the corrected checks in `laws.md` (no "five fields" cap, no single 44 point rule, no fake progress). If a finding only fits the popular version of a law, drop it.
5. **Fixes stay inside the product's design system.** Use its existing tokens, components and brand. Never propose a card or box with a coloured stripe down one side, top or bottom.
6. **Accessibility is a floor, not a bonus.** No fix may lower contrast, remove focus states, hide labels or rely on colour alone.

## Step 1: Scope (one short round, then go)

Find out, from the code and the running app before asking:
- **Platform** for each part of the product.
- **Screens**, listed in the order a brand-new user meets them: entry or landing, sign up or sign in, each onboarding step, the first empty state, the home screen, then each main task from start to finish, then settings and the rest.
- **Main tasks**: the two or three jobs the product exists for (for example "book a class", "create an invoice").
- **What you can see**: running preview, URL, repository, screenshots or design files.

Ask only what you cannot find out, in one message, then proceed and state your assumptions.

## Step 2: Gather evidence

Use what the environment allows, best first:
1. **Render and measure.** With a browser tool (Claude in Chrome, Playwright, the builder's preview), open each screen at 390 x 844 for phones and 1280 x 800 for desktop. Measure interactive elements' bounding boxes, read computed styles, count competing primary buttons, time interactions and loading states, and take a screenshot of each screen as the evidence reference.
2. **Pre-scan the code.** Run `python3 scripts/ux_scan.py <project folder>` (standard library only). It reads HTML, CSS, JSX, TSX, Vue and Svelte files, understands Tailwind classes, and flags likely problems: small tap targets, equal-weight filled buttons, long ungrouped forms, off-scale spacing and type, loaders with no status, multi-step flows with no progress, missing reduced-motion support, icon buttons with no name. Treat its output as leads to confirm on screen, not as findings.
3. **Screenshots only.** If all you have is images, audit what is visible, mark findings as Seen, and list what needs measuring later.

## Step 3: Check each screen

Walk the screens in first-user order. For each one, go through the nine laws in `laws.md` plus the guard rails. Record only real findings. For each, decide:

- **Severity**
  - **3, blocks or loses people:** they cannot tap it, cannot find it, cannot finish, or lose their input.
  - **2, slows or confuses:** they hesitate, mis-tap, or need a second try.
  - **1, polish:** consistency and feel.
- **Effort**
  - **1:** a token, style or copy change, about an hour.
  - **2:** a component or layout change on one screen.
  - **3:** a flow, navigation or data change across screens.

If one problem breaks two laws, write one row and name both laws.

## Step 4: Report, then stop

Lead with three lines: the platform(s) audited, how many screens, and the three fixes with the best severity for the effort.

Then one table, ordered by first-user screen order, and within a screen by severity (highest first):

| # | Screen | Law | What's wrong (evidence) | The fix | Severity 1 to 3 | Effort 1 to 3 |
|---|---|---|---|---|---|---|
| 1 | Sign up | Fitts | "Continue" is 32 px tall on a 390 px phone (Measured) | Raise to 48 px with padding, keep the label size | 3 | 1 |

Under the table:
- **Laws that passed** on every screen, in one line, so the person knows they were checked.
- **Not checked**, with the reason (for example "loading times: no live data in the preview").
- **What this audit does not replace:** watching five real users try the main tasks, and the product's own funnel data.

Then stop and say, in one line, that nothing has changed and the person can pick fixes by number (for example "1, 3, 4" or "all severity 3").

## Step 5: Fix one screen at a time

When the person picks fixes:
1. Group the picked fixes by screen and start with the earliest screen in the first-user order.
2. Make only those fixes on that screen.
3. Show the screen after the change (screenshot or rendered preview at the same widths as before) next to the before, and list what changed.
4. Re-check that screen against the nine laws and the guard rails, and say if the fix caused a new problem.
5. Wait for the person's OK before moving to the next screen.

If a fix turns out bigger than its effort score, say so before making it.

