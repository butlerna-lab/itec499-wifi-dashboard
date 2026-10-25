import tempfile
import unittest
from pathlib import Path
import pandas as pd
from utils.clean_survey import clean_survey

ROOT = Path(__file__).resolve().parents[1]


class CleaningTests(unittest.TestCase):
    def test_quality_rules_and_preservation(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            rows = pd.read_csv(ROOT / "wifi_survey_synthetic.csv", keep_default_na=False).head(7).astype(str)
            rows["response_id"] = ["1", "01", "", "4", "5", "6", "9007199254740993"]
            rows.loc[3, "speed_rating"] = ""
            rows.loc[4, "speed_rating"] = "6"
            rows.loc[5, "speed_rating"] = "2.5"
            rows.loc[6, "reliability_rating"] = "bad"
            rows.loc[3, "location"] = "  trinity   CENTER "
            rows.loc[4, "device_type"] = "Unknown device"
            rows.loc[3, "issue_type"] = "None"
            source = folder / "source.csv"
            rows.to_csv(source, index=False)
            before = source.read_bytes()
            cleaned, report = clean_survey(source, folder / "clean.csv", folder / "report.json")
            self.assertEqual(len(cleaned), 4)
            self.assertEqual(report["excluded_rows"], 3)
            self.assertTrue(cleaned["speed_rating"].iloc[:3].isna().all())
            self.assertTrue(pd.isna(cleaned.iloc[3]["reliability_rating"]))
            self.assertEqual(cleaned.iloc[0]["location"], "Trinity Center")
            self.assertEqual(cleaned.iloc[0]["issue_type"], "None")
            self.assertTrue(pd.isna(cleaned.iloc[1]["device_type"]))
            self.assertEqual(cleaned.iloc[3]["response_id"], "9007199254740993")
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(report["missing_before"]["speed_rating"], 1)
            self.assertEqual(len(report["invalid_ratings"]["speed_rating"]), 2)
            with self.assertRaises(FileExistsError):
                clean_survey(source, folder / "clean.csv", folder / "report.json")
            with self.assertRaises(ValueError):
                clean_survey(source, source, folder / "other.json")

    def test_schema_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            source = folder / "source.csv"
            source.write_text("response_id\n1\n")
            with self.assertRaises(ValueError):
                clean_survey(source, folder / "clean.csv", folder / "report.json")
            self.assertFalse((folder / "clean.csv").exists())


if __name__ == "__main__":
    unittest.main()
