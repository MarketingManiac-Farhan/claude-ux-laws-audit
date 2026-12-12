# Example report: Harbour Yoga onboarding

This is the report the skill returns for `examples/before/`, a made-up yoga studio's sign up flow written with common problems on purpose. The code was scanned with `ux_scan.py` and read by hand; no live preview was available, so every row is marked **Code**. In a real audit each row is confirmed on the rendered screen and marked **Measured** or **Seen**.

**Platform:** mobile web, audited at 390 px wide (the flow is phone-first). **Screens:** 3 (sign up, pick your level, finish). **Best value fixes:** #2 (name and size the close button), #5 (real labels and fewer fields), #6 (one clear primary).

| # | Screen | Law | What's wrong (evidence) | The fix | Severity 1 to 3 | Effort 1 to 3 |
|---|---|---|---|---|---|---|
| 1 | Before sign up | Doherty | `if (isLoading) return null` shows a blank screen while loading (line 9, Code) | Render a skeleton of the form | 2 | 1 |
| 2 | All | Jakob, guard rail | The close button holds only an X icon with no accessible name, and is 24 px square in the top corner (Onboarding.tsx:13, Code) | Add `aria-label="Close"` and grow the hit area to 44 px with padding | 3 | 1 |
| 3 | All | Guard rail | The whole page bounces (`animate-bounce`) and nothing respects reduced motion (line 12, Code) | Remove the bounce; use `motion-safe:` for any motion kept | 2 | 1 |
| 4 | All | Goal-gradient | Three steps with no sign of where people are (line 8, Code) | Show "Step 2 of 3" with a labelled progress bar that counts finished steps only | 2 | 1 |
| 5 | Sign up | Miller | 10 fields with placeholder text as the only label and no grouping; labels vanish as people type (lines 20 to 29, Code) | Cut to what a first class needs (name, email, password) and ask the rest later; add visible labels and group under "About you" | 3 | 2 |
| 6 | Sign up | Hick, Von Restorff | "Create account" and "Continue with Google" are both filled buttons, in two different accent colours (lines 34 and 35, Code) | Keep "Create account" as the only filled button; make Google an outline button in the neutral style | 2 | 1 |
| 7 | Sign up | Fitts | Both buttons use `size="sm"` from the shared button component, 36 px tall on a phone (lines 34 and 35, Code) | Use the 44 px size (`size="lg"`) and set them full width, one above the other, on phones | 2 | 1 |
| 8 | Sign up | Aesthetic-usability | 4 one-off font sizes (27, 13, 15 and 17 px) and padding of 13 px, off the 4 px scale (lines 12 to 50, Code) | Map sizes to the type scale and padding to `p-4` | 1 | 1 |
| 9 | Pick your level | Fitts, Jakob | "Next" is a link styled as a button, 32 px tall, with no `href` (line 44, Code) | Use a real `<Button>` at 44 px | 2 | 1 |
| 10 | Pick your level | Doherty, guard rail | A spinner with no text or status announcement (line 43, Code) | Say what is happening ("Finding classes at your level") with `role="status"` | 1 | 1 |
| 11 | Pick your level | Aesthetic-usability | The step sits in a box with a 4 px indigo stripe down the left, a generic template look that adds no hierarchy (line 41, Code) | Replace with a full hairline border and a light background tint | 1 | 1 |
| 12 | Finish | Peak-end | Ends on "Complete!" and an OK button, with nothing about what the person now has (lines 50 and 51, Code) | Show two classes that match the level picked and a "Book my first class" button | 2 | 2 |

**Laws that passed:** none. This flow was written to fail, so every law has at least one row.

**Not checked:** real loading times and contrast, because there was no live preview. Contrast of `text-indigo-600` on white should be measured on screen.

**What this audit does not replace:** watching five people new to the studio try to sign up and book a class, and the sign up funnel numbers.

Nothing has changed yet. Pick fixes by number, for example "1, 2, 4" or "all severity 3", and I will make them one screen at a time, starting with the first screen a new user sees.

---

`examples/after/` shows the same flow with every fix applied. The scanner finds nothing in it:

```
$ python3 skills/ux-laws-audit/scripts/ux_scan.py examples/after
2 files read. 0 FAIL, 0 WARN, 0 INFO. These are leads: confirm each on the rendered screen.
```
