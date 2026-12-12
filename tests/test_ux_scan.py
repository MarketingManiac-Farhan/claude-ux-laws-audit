import contextlib
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "skills", "ux-laws-audit", "scripts"))
import ux_scan  # noqa: E402


def rules(findings):
    return {f.rule for f in findings}


class Examples(unittest.TestCase):
    def test_before_flags_known_problems(self):
        f, n = ux_scan.scan([os.path.join(ROOT, "examples", "before")])
        self.assertEqual(n, 2)
        for r in ("icon-button-no-name", "steps-no-progress", "blank-while-loading", "tap-target",
                  "long-form", "placeholder-label", "equal-primaries", "accent-families",
                  "side-stripe", "loader-no-status", "no-reduced-motion", "spacing-scale", "bare-ending"):
            self.assertIn(r, rules(f), r)

    def test_after_is_clean(self):
        f, _ = ux_scan.scan([os.path.join(ROOT, "examples", "after")])
        self.assertEqual([x.as_dict() for x in f], [])

    def test_buttons_in_different_steps_are_not_competing(self):
        f, _ = ux_scan.scan([os.path.join(ROOT, "examples", "before")])
        lines = sorted(x.line for x in f if x.rule == "equal-primaries")
        self.assertEqual(lines, [34])


class PlainHtml(unittest.TestCase):
    def setUp(self):
        self.f, _ = ux_scan.scan([os.path.join(HERE, "fixtures", "page.html")])

    def test_css_button_under_floor_fails(self):
        self.assertTrue(any(x.rule == "tap-target-floor" and x.sev == "FAIL" for x in self.f))

    def test_css_side_stripe(self):
        self.assertIn("side-stripe", rules(self.f))

    def test_labelled_input_passes_placeholder_only_flags(self):
        msgs = [x.msg for x in self.f if x.rule == "placeholder-label"]
        self.assertEqual(len(msgs), 1)
        self.assertIn("Phone", msgs[0])

    def test_spinner_without_status(self):
        self.assertIn("loader-no-status", rules(self.f))

    def test_off_scale_spacing(self):
        self.assertIn("spacing-scale", rules(self.f))


class Cli(unittest.TestCase):
    def test_exit_codes(self):
        def run(*args):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return ux_scan.main(list(args))
        self.assertEqual(run(os.path.join(ROOT, "examples", "after")), 0)
        self.assertEqual(run(os.path.join(ROOT, "examples", "before"), "--json"), 2)
        self.assertEqual(run(os.path.join(ROOT, "examples", "after"), "--strict"), 0)
        self.assertEqual(run(os.path.join(ROOT, "no-such-folder")), 1)
        self.assertEqual(run("--help"), 0)
        self.assertEqual(run(os.path.join(ROOT, "examples", "after"), "--jsonx"), 1)

    def test_edge_cases_stay_quiet(self):
        # ternary buttons, min-h over h, phone-width class over md:, non-icon component inside a button
        f, _ = ux_scan.scan([os.path.join(HERE, "fixtures", "edge_cases.tsx")])
        self.assertEqual([x.as_dict() for x in f], [])

    def test_shadcn_size_reported_once(self):
        f, _ = ux_scan.scan([os.path.join(ROOT, "examples", "before")])
        shared = [x for x in f if x.rule == "tap-target" and "button component" in x.msg]
        self.assertEqual(len(shared), 1)
        self.assertIn("3 uses", shared[0].msg)


if __name__ == "__main__":
    unittest.main()
