"""Contrast regression checks for Taniti coral palette (TAN-1.1)."""

import re
import unittest
from pathlib import Path

STYLES = Path(__file__).resolve().parents[1] / "styles.css"


def relative_luminance(hex_color: str) -> float:
    raw = hex_color.lstrip("#")
    channels = []
    for offset in (0, 2, 4):
        srgb = int(raw[offset : offset + 2], 16) / 255.0
        channels.append(srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


class CoralContrastTests(unittest.TestCase):
    def test_TAN_1_1_coral_and_hover_meet_wcag_aa_against_white_and_sand(self):
        css = STYLES.read_text(encoding="utf-8")
        tokens = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})\b", css))
        for fg_name in ("coral", "coral-hover"):
            fg = tokens[fg_name]
            for bg_name, bg in (("white", "#ffffff"), ("sand", tokens["sand"])):
                ratio = contrast_ratio(fg, bg)
                self.assertGreaterEqual(
                    ratio,
                    4.5,
                    f"--{fg_name} ({fg}) vs {bg_name} ({bg}) ratio {ratio:.2f} < 4.5",
                )

    def test_TAN_1_1_previous_coral_fails_threshold_check(self):
        self.assertLess(contrast_ratio("#c45c3a", "#ffffff"), 4.5)
        self.assertLess(contrast_ratio("#c45c3a", "#f3ebe0"), 4.5)


if __name__ == "__main__":
    unittest.main()
