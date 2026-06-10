import unittest
from pathlib import Path


WEB_DIR = Path("src") / "time_tracker" / "gui" / "web"


class GuiAssetTest(unittest.TestCase):
    def test_gui_contains_store_ready_controls_and_states(self):
        html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
        css = (WEB_DIR / "style.css").read_text(encoding="utf-8")

        self.assertIn('id="btnRefresh"', html)
        self.assertIn('id="appCount"', html)
        self.assertIn('aria-live="polite"', html)
        self.assertIn(".empty-state", css)
        self.assertIn(".error-state", css)
        self.assertIn(":focus-visible", css)
        self.assertIn(".chart-duration", css)
        self.assertIn("white-space: nowrap", css)
        self.assertIn("@media (max-width: 720px)", css)

    def test_gui_uses_local_date_and_bridge_ready_flow(self):
        js = (WEB_DIR / "app.js").read_text(encoding="utf-8")

        self.assertIn("formatLocalDate(new Date())", js)
        self.assertNotIn("toISOString()", js)
        self.assertIn("window.addEventListener('pywebviewready'", js)
        self.assertIn("renderErrorState", js)
        self.assertIn("setInterval(refreshStatus, 15000)", js)


if __name__ == "__main__":
    unittest.main()
