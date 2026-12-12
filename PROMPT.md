# UX Laws Audit prompt

Paste this into Lovable, Bolt, Cursor, v0, Claude or any AI builder that can see your app. It works without installing anything. Run it in a mode that cannot edit files, such as Lovable's Chat mode, Cursor's Ask mode or Bolt's discussion mode, so nothing changes before you pick fixes. For the full version with measured checks and a code scanner, install the skill in this repository.

```text
Act as a senior product designer. Audit this app against nine UX laws, using what each law really says, not the popular shorthand. Do not change anything yet.

First name the 2 or 3 main tasks this app exists for; the peak-end check is judged on those.

Then decide the platform for each screen: iOS, Android, mobile web or desktop web. Audit responsive web pages at a phone width (390 px) and a desktop width (1280 px). List the screens in the order a brand-new user meets them: landing, sign up, each onboarding step, first empty state, home, then each main task, then the rest.

Check each screen against:

1. Jakob's law: navigation, icons, forms and checkout work the way people know from other products on that platform. Bottom tab bars suit app-like mobile products with 3 to 5 top destinations; websites can keep a standard header menu.
2. Hick's law: big menus and option lists are sorted, grouped or searchable, with sensible defaults. Each region has one clear primary action; other actions are visibly quieter.
3. Fitts's law: tap targets meet the platform size (44 x 44 pt on iOS, 48 x 48 dp on Android, at least 24 x 24 CSS px on the web, with 44 x 44 CSS px as the target for primary controls), with space between them. Primary actions sit where the hand or pointer already is and are large enough.
4. Von Restorff effect: the one thing that should stand out does, through size, weight, position or colour together. Colour alone is not enough, and too many highlights cancel each other out.
5. Doherty threshold: every tap gets visible feedback within about 0.1 s. Waits of 1 to 10 s show a skeleton or a clear status; longer waits show progress and let people do something else. No blank screens while loading.
6. Miller's law: people never have to remember something from a previous screen. Long forms are cut to what is needed now and grouped under headings. Do not treat "7 plus or minus 2" or "5 fields" as a hard limit.
7. Goal-gradient effect: multi-step flows show where people are ("Step 2 of 4"). Count only real completed work as progress; never fake a head start.
8. Aesthetic-usability effect: spacing, type sizes and colours come from one consistent scale, and the design looks finished. Remember a good look can hide usability problems, so do not let polish excuse a broken flow.
9. Peak-end rule: find the best moment, the worst moment and the end of each main task. Fix the worst moment first (errors, waits, dead ends), and end on the outcome and the next step, not just "Success" and an OK button.

Also check: text contrast at least 4.5:1 (3:1 for large text and controls), visible focus states, real labels on form fields, and reduced motion respected. No fix may break these. Keep every fix inside the app's existing design system. Never suggest a card with a coloured stripe down one side.

Report as one table, in first-user screen order:
| # | Screen | Law | What's wrong (with evidence: a size, a count, a file and line, or a screenshot) | The fix | Severity 1 to 3 | Effort 1 to 3 |

Severity: 3 blocks or loses people, 2 slows or confuses, 1 polish. Effort: 1 a style or copy change, 2 a component or layout change on one screen, 3 a flow or navigation change across screens. Say whether each finding was measured on screen or inferred from code.

Under the table, list the laws that passed and anything you could not check. Then stop and wait. I will pick fixes by number. Make them one screen at a time, show me the before and after, re-check that screen, and wait for my OK before the next.
```

Why these rules read differently from the version going round: see `skills/ux-laws-audit/references/laws.md`, which cites the research for each law.
