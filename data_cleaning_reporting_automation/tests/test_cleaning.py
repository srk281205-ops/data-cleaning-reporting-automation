import unittest
import pandas as pd

from src.cleaning import CleaningConfig, clean_dataframe, profile_dataframe


class CleaningTests(unittest.TestCase):
    def test_removes_duplicates_and_fills_missing(self):
        df = pd.DataFrame({
            "name": ["A", "A", None],
            "amount": [10.0, 10.0, None],
        })
        cleaned, log = clean_dataframe(df, CleaningConfig())
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(log["duplicates_removed"], 1)
        self.assertEqual(int(cleaned.isna().sum().sum()), 0)

    def test_keep_missing(self):
        df = pd.DataFrame({"value": [1, None]})
        cleaned, _ = clean_dataframe(df, CleaningConfig(missing_strategy="Keep missing values"))
        self.assertEqual(int(cleaned.isna().sum().sum()), 1)

    def test_profile(self):
        profile = profile_dataframe(pd.DataFrame({"x": [1, None]}))
        self.assertEqual(int(profile.loc[0, "missing_count"]), 1)


if __name__ == "__main__":
    unittest.main()
