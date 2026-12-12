# The nine laws: what the research says, what to check, when it is fine

Each law has five parts:
- **Research:** what the source actually says.
- **Check:** what to look for on each screen, with numbers where a primary source gives one.
- **Fine when:** the common false alarms. A finding that matches one is dropped or noted as INFO.
- **Fixes:** patterns that solve it without breaking the brand's design system.
- **Correction:** where the popular "9 UX laws" prompt overstates the law.

Sources are numbered [S1] to [S14] and listed in `sources.md`.

Platform labels used below: **iOS**, **Android**, **mobile web** (a site or web app on a phone), **desktop web**. Always decide the platform first; several thresholds change with it.

---

## 1. Jakob's Law

**Research.** Users spend most of their time on other sites and apps, so they expect yours to work the same way [S1]. Apple's guidance says to build on concepts people already know and keep interactions consistent [S2].

**Check.**
- Navigation uses the platform's standard pattern:
  - iOS and Android apps with 3 to 5 top destinations: a tab bar (iOS) or navigation bar (Android) at the bottom.
  - Mobile web: a header with the logo and a menu control; a bottom bar only for app-like web apps.
  - Desktop web: logo top left linking home, main navigation across the top or down the left, search and account or cart top right where they exist.
- Standard controls look and behave as standard: links look like links, checkboxes toggle, back goes back, the logo goes home.
- Every custom gesture (swipe to delete, long press, pull to act) has a visible alternative such as a button [S2]. Anything done by dragging also works with a single tap or click (WCAG 2.2 SC 2.5.7 Dragging Movements, AA) [S8].
- Icons that carry meaning alone are the widely known ones (search, menu, close, share). Uncommon icons have a text label.

**Fine when.** The product's own users have learned a different pattern on purpose (pro tools, games), or a creative brand page breaks convention where nothing is at stake, such as a portfolio intro. Note it as INFO and keep the conventions that carry trust: navigation, the primary action, checkout and forms.

**Fixes.** Swap the custom pattern for the platform control, keep the brand in colour, type and imagery. Add a label to an unclear icon. Add a button next to a hidden gesture.

**Correction.** "Missing tab bar" applies to native and app-like mobile products with a few top destinations, not to every screen or every website.

---

## 2. Hick's Law

**Research.** Decision time grows roughly with the logarithm of the number of equally likely choices [S3, S1]. It does not hold for searching an unsorted list, where time grows in a straight line with the number of items, and studies found little or no slowdown for familiar choices [S3].

**Check.**
- The screen has one clear primary action. Flag two or more buttons with the same visual weight that lead to different outcomes (for example two filled buttons side by side).
- Choices of similar weight shown together with no default, no recommended option and no grouping.
- Long option lists that are unsorted and have no search or type-ahead.
- Onboarding or first screens that ask the person to configure many things before they see any value.

**Fine when.** Navigation menus, settings pages, dashboards and catalogues are meant to show many options; judge them by grouping and sort order, not by count. A long list that is sorted and searchable (countries, time zones) is fine. A secondary action (Cancel, Skip, Back) next to the primary is fine when it is visibly lighter.

**Fixes.** Make one action primary and demote the rest to secondary or text style. Offer a sensible default or a "Recommended" option. Group options under headings. Sort lists and add search when a list is too long to scan at a glance (as a working rule of thumb, around 10 items; the research gives no fixed number). Move rare options behind "More options". Defer setup until after the first useful moment.

**Correction.** "Each screen has one primary action" is a sound hierarchy rule, but it is not what Hick's Law measures. "More than five choices" is not in the research; there is no fixed number. Flag weak hierarchy and unsorted lists, not counts.

---

## 3. Fitts's Law

**Research.** The time to reach a target depends on its distance and size [S1]. Minimum sizes come from the platforms and WCAG:

| Platform | Size to design for | Hard floor |
|---|---|---|
| iOS, iPadOS | 44 x 44 pt default control size [S4] | 28 x 28 pt minimum [S4] |
| Android | 48 x 48 dp, with 8 dp or more between targets [S5] | Same |
| Web (WCAG 2.2 AA) | 44 x 44 CSS px for important controls, the AAA level in 2.5.5 [S6] | 24 x 24 CSS px, or enough space around it, under 2.5.8 [S6] |

Steven Hoober's observation of real phone use found that people shift their grip to reach anywhere on the screen, that the centre is the most accurate area, and that the top and bottom edges need larger targets and more spacing (he gives about 7 mm for targets in the centre and 10 to 12 mm at the top and bottom edges) [S7].

**Check.**
- Measure every interactive element's tappable area on the rendered screen, not its visible label. Text links inside sentences are exempt under WCAG [S6].
- Primary actions meet the "design for" size; nothing interactive falls under the hard floor.
- Spacing between adjacent targets (icon rows, list actions, pagination).
- Placement:
  - Phone: on long forms and flows, the primary action is reachable without scrolling back up, for example a sticky bottom bar that respects the safe area. A sticky bar must not cover the field or control that has keyboard focus (WCAG 2.2 SC 2.4.11 Focus Not Obscured, AA) [S8]. Targets at the very top or bottom edge are larger.
  - Desktop: the primary sits at the end of the reading path, next to what it acts on (under the form, beside the field group). Very wide full-width buttons on desktop are a smell.
- Destructive actions sit away from the primary and are not the easiest target.

**Fine when.** Dense tools for expert desktop users (tables, editors) use smaller targets with keyboard shortcuts. Inline links in body text.

**Fixes.** Increase padding rather than font size to grow the target. Add hit area with padding or a pseudo-element. Space icon buttons apart. Use a sticky action bar on long mobile forms. Move the primary next to the content it completes.

**Correction.** 44 points is Apple's default, not a universal rule: Android uses 48 dp and the WCAG AA floor is 24 CSS px. "Close to full width in the bottom third" fits phone flows only. Hoober's research does not support "the bottom third is where the thumb reaches" as a blanket rule; the edges are the hardest to hit precisely [S7].

---

## 4. Von Restorff effect (isolation effect)

**Research.** When several similar items are present, the one that differs is most likely to be remembered [S1]. Colour alone is not a safe way to make it differ: WCAG 1.4.1 and Apple both ask for a second cue such as shape, text or an icon [S2, S8].

**Check.**
- The primary action is the most visually distinct element in its region (fill, size, weight, contrast), and nothing else competes with it.
- Flag screens where several elements share the primary's treatment (two or three filled accent buttons, accent badges and banners next to the button).
- Flag accent colour used for decoration (headings, dividers, icons) so heavily that the primary no longer stands out.
- Flag meaning carried by colour alone: required fields, errors, selected tabs, status.

**Fine when.** Links, focus rings, selected states and progress can share the accent; that is the system working. Semantic colours (error, warning, success) are separate from the accent and expected.

**Fixes.** Reserve the filled accent style for one action per region. Demote others to outline or text buttons. Move decorative accent use to a neutral or a tint. Add icons or text to colour-coded states.

**Correction.** "The primary action is the only element in the accent colour" is too absolute; links, focus and selection legitimately use it. The test is whether the primary is the most distinct thing, by more than colour.

---

## 5. Doherty threshold

**Research.** Doherty and Thadani (IBM, 1982) set 400 ms as the system response time that keeps people and computers working without either waiting [S1]. Nielsen's response time limits: about 0.1 s feels instant, under 1 s keeps the flow of thought, and about 10 s is the limit before attention drifts [S9]. For the web, Google treats Interaction to Next Paint of 200 ms or less at the 75th percentile as good and over 500 ms as poor [S10].

**Check.**
- Every tap or click shows a visible response at once (pressed, active or selected state), well inside 100 ms. That is separate from how long the result takes.
- Waits:
  - Under about 1 s: no loader is needed; a spinner that flashes for a moment adds noise.
  - About 1 to 10 s: a skeleton of the coming layout or an indicator with context ("Saving your plan").
  - Over about 10 s: a progress indicator with what is happening, and a way to keep working or leave.
- Flag blank or white screens while data loads, layout that jumps when content arrives, and buttons that can be pressed twice during a submit.
- Web: measure INP and note interactions over 200 ms.
- Loaders are announced to screen readers (`role="status"` or `aria-live`) and respect reduced motion.

**Fine when.** A short deliberate delay that builds trust in a result (a search that "checks" sources) is a known pattern [S1], as long as it is honest and short.

**Fixes.** Add pressed and disabled states. Use skeletons that match the real layout. Use optimistic updates where an action can be undone. Disable or show progress on the submit button. Reserve space for content to stop layout shift.

**Correction.** 400 ms is the response budget for the system, not the budget for feedback; the pressed state should appear almost at once. Bare spinners are fine for short waits; the real failures are blank screens, no feedback and long waits with no context.

---

## 6. Miller's Law

**Research.** Miller (1956) described a limit of about seven, plus or minus two, items in short-term memory [S1]. The Laws of UX page itself warns: "Don't use the 'magical number seven' to justify unnecessary design limitations" and recommends chunking content instead [S11].

**Check.**
- Places where the person must remember something from a previous screen: a code, an earlier choice, a price, instructions. Flag them; show the information instead (recognition over recall). Two WCAG 2.2 criteria back this up: information already entered in the same process is filled in or offered again, not asked for twice (SC 3.3.7 Redundant Entry, A), and sign in does not depend on remembering or transcribing a code when another way such as paste, a password manager or a magic link is possible (SC 3.3.8 Accessible Authentication (Minimum), AA) [S8].
- Long blocks of content or options with no grouping, headings or chunking (card numbers, phone numbers and codes shown unchunked).
- Forms: every field must earn its place. Flag fields that could be inferred, deferred until later or dropped. Flag long forms with no grouping.

**Fine when.** A long form whose fields are grouped under clear headings, in one column, with only necessary fields. Splitting a short form into steps adds taps and can do more harm than good.

**Fixes.** Cut or defer fields. Group related fields with headings (contact, delivery, payment). Chunk long numbers (4 4 4 4). Keep earlier choices visible in a summary. Split into steps only along natural groups, and pair steps with a progress indicator (law 7).

**Correction.** Miller's Law is about working memory, not a cap of five form fields. A form field on screen does not need to be memorised. The audit flags memory load and ungrouped forms, not field counts.

---

## 7. Goal-gradient effect

**Research.** People push harder as they get closer to a goal [S1]. Nunes and Drèze (2006) found that giving people artificial progress (a 10-stamp card with 2 stamps already filled, against an 8-stamp card with none) raised completion and sped it up; the effect depends on the reason given for the head start [S12].

**Check.**
- Flows of three or more steps show where the person is: "Step 2 of 4", a labelled stepper or a progress bar.
- The indicator is accurate: the number of steps does not change halfway, and steps that may be skipped are handled.
- Long tasks such as profile setup show what is done and what is left (a checklist).

**Fine when.** A two-step flow can use simple "Step 1 of 2" text. Flows whose length depends on answers can show sections instead of a count.

**Fixes.** Add a labelled stepper or "Step X of Y". Count genuine completed work as progress (an account that was just created, a verified email). Show a checklist on long setup with completed items ticked.

**Correction.** An unearned head start does raise completion [S12], which is why it gets abused. This audit counts only real completed work as progress, because a fake head start misleads people and breaks trust when they notice.

---

## 8. Aesthetic-usability effect

**Research.** People tend to see attractive design as easier to use (Kurosu and Kashimura, 1995) [S1, S13]. The same effect can hide real usability problems during testing, because people forgive what looks good [S1].

**Check.** This is where consistency of the design system is audited.
- Spacing comes from one scale (for example a 4 or 8 px base). Flag off-scale one-off values.
- Type comes from one scale. Flag one-off sizes. As a working rule of thumb, not a research number, more than about 8 distinct sizes on one product suggests there is no real scale.
- Colour comes from tokens: one brand accent for interaction, plus semantic colours (error, warning, success, info) and neutrals. Flag stray hex values and competing accents.
- Components look the same for the same job across screens (buttons, inputs, cards, empty states).
- Contrast meets WCAG AA: 4.5:1 for normal text, 3:1 for large text and for UI components [S8].

**Fine when.** A marketing hero or a campaign page uses a display size outside the product's type scale on purpose. Illustration colours outside the token set.

**Fixes.** Map one-off values to the nearest token. Merge near-duplicate components. Move hard-coded colours into tokens.

**Correction.** "One accent colour" is too strict; semantic state colours are part of any sound system. Treat this law as a consistency check, and never let polish stand in for usability findings.

---

## 9. Peak-end rule

**Research.** People judge an experience mostly by how it felt at its most intense point and at its end, not by the average (Kahneman and colleagues, 1993) [S1, S14].

**Check.**
- The end of onboarding lands the person in the product with something real: their data, their first result, a clear next step. Flag an ending that is only "Complete" and an OK button.
- The end of each main task (purchase, booking, publish, submit) confirms what happened, shows the key details (what, when, how much, reference number) and says what happens next.
- The likely peaks, good and bad: the first success moment, and the worst pain point (payment failure, a lost draft, an error). Flag error states that blame the person, lose their input or leave no way forward.

**Fine when.** Small, frequent actions (save, like, archive) only need a quiet inline confirmation or a toast with Undo, not a celebration.

**Fixes.** Replace "Success" modals with a summary of the outcome and the next step. Show the first result immediately after onboarding. Rewrite error states to say what happened, keep the input and offer the fix. Add Undo to destructive actions.

**Correction.** The prompt's instinct is right. It misses the peak half: the worst moment in a flow often shapes the memory as much as the ending.

---

## Guard rails checked on every screen

These are not UX laws, but no fix may break them, and the audit flags them when it sees them:
- Text contrast WCAG AA (4.5:1, large text 3:1) and non-text contrast 3:1 [S8].
- Visible keyboard focus on web.
- Every input has a visible label (placeholder text is not a label); icon-only buttons have an accessible name.
- Meaning never depends on colour alone [S8].
- Motion respects reduced-motion settings [S2].
- No fix adds a card or box with a coloured stripe on one side, top or bottom. It is a generic template look, adds no hierarchy, and is a house rule of this skill.
