import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class UnemploymentUiSmoke(unittest.TestCase):
    def test_dashboard_and_month_comparison(self):
        app=AppTest.from_file(str(Path(__file__).with_name("app.py")),default_timeout=45).run()
        self.assertFalse(app.exception)
        metrics={m.label:m.value for m in app.metric}
        self.assertEqual(metrics["Region-month records"],"267")
        self.assertEqual(metrics["Matched regions"],"26")
        self.assertAlmostEqual(float(metrics["Change"].replace(" pp","")),11.635,delta=0.01)
        next(x for x in app.multiselect if x.label=="Regions").set_value(["Andhra Pradesh"]).run()
        self.assertFalse(app.exception)
        metrics={m.label:m.value for m in app.metric}
        self.assertEqual(metrics["Regions represented"],"1")

if __name__=="__main__":
    unittest.main()
