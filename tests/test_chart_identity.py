"""Regression coverage for chart ID collisions and stable chart keys."""
import ast
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class ChartIdentityTests(unittest.TestCase):
    def test_all_chart_calls_have_explicit_unique_keys(self):
        tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
        keys = []
        direct_calls = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name) and node.func.id in {"render_chart", "render_deeper_chart"}:
                key = next(kw.value for kw in node.keywords if kw.arg == "key")
                self.assertIsInstance(key, ast.Constant)
                self.assertIsInstance(key.value, str)
                self.assertTrue(key.value)
                keys.append(key.value)
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "st" and node.func.attr == "plotly_chart":
                direct_calls.append(node)
                self.assertTrue(any(kw.arg == "key" for kw in node.keywords))
        self.assertEqual(len(keys), 12)
        self.assertEqual(len(set(keys)), len(keys))
        self.assertEqual(len(direct_calls), 2)

    def test_dashboard_chart_ids_survive_reruns_and_filters(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
        self.assertFalse(app.exception, [e.message for e in app.exception])
        charts = app.get("plotly_chart")
        self.assertEqual(len(charts), 12)
        original_ids = {chart.proto.id for chart in charts}
        self.assertEqual(len(original_ids), 12)
        self.assertTrue(all(not chart.proto.id.endswith("-None") for chart in charts))
        app.run()
        self.assertFalse(app.exception, [e.message for e in app.exception])
        self.assertEqual({chart.proto.id for chart in app.get("plotly_chart")}, original_ids)
        for widget in app.multiselect:
            widget.select(widget.options[0])
        app.run()
        self.assertFalse(app.exception, [e.message for e in app.exception])
        filtered_ids = [chart.proto.id for chart in app.get("plotly_chart")]
        self.assertEqual(len(filtered_ids), 12)
        self.assertEqual(len(set(filtered_ids)), len(filtered_ids))
        self.assertEqual({i.rsplit("-", 1)[-1] for i in filtered_ids},
                         {i.rsplit("-", 1)[-1] for i in original_ids})


if __name__ == "__main__":
    unittest.main()
