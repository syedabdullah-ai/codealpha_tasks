import unittest
from pathlib import Path
import pandas as pd

from analysis import clean_data, regional_summary, monthly_summary, matched_comparison


class UnemploymentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(Path(__file__).with_name("Unemployment_Rate_upto_11_2020.csv"))

    def test_original_observation_grain(self):
        data,quality=clean_data(self.raw)
        self.assertEqual(len(data),267)
        self.assertEqual(data["Region"].nunique(),27)
        self.assertEqual(quality["duplicates"],0)
        self.assertEqual(len(regional_summary(data)),27)
        self.assertLessEqual(monthly_summary(data)["Regions represented"].max(),27)

    def test_matched_march_april(self):
        data,_=clean_data(self.raw)
        result,pairs=matched_comparison(data,"2020-03-01","2020-04-01")
        self.assertEqual(result["matched_regions"],26)
        self.assertEqual(len(pairs),26)
        self.assertAlmostEqual(result["first"],10.601153846153846,places=7)
        self.assertAlmostEqual(result["second"],22.23615384615385,places=7)
        self.assertAlmostEqual(result["change"],11.635,places=7)

    def test_bad_dates_and_duplicates(self):
        duplicated=pd.concat([self.raw,self.raw.iloc[:1]],ignore_index=True)
        _,quality=clean_data(duplicated)
        self.assertEqual(quality["duplicates"],1)
        bad=self.raw.iloc[:2].copy()
        bad.iloc[1,1]="invalid date"
        result,quality=clean_data(bad)
        self.assertEqual(len(result),1)
        self.assertEqual(quality["excluded"],1)

    def test_ambiguous_region_month_keys_rejected(self):
        bad=self.raw.iloc[:2].copy()
        bad.iloc[1,1]=bad.iloc[0,1]
        with self.assertRaisesRegex(ValueError,"region and month"):
            clean_data(bad)

if __name__=="__main__":
    unittest.main()
