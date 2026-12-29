import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class IrisUiSmoke(unittest.TestCase):
    def test_predict_and_switch_sample(self):
        app=AppTest.from_file(str(Path(__file__).with_name("App.py")),default_timeout=45).run()
        self.assertFalse(app.exception)
        next(b for b in app.button if b.label=="Predict flower").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["prediction_result"][1][0],"Iris-setosa")
        next(s for s in app.selectbox if s.label=="Load an example").select("Iris-virginica example").run()
        self.assertFalse(app.exception)
        self.assertIsNone(app.session_state["prediction_result"])
        next(b for b in app.button if b.label=="Predict flower").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["prediction_result"][1][0],"Iris-virginica")

if __name__=="__main__":
    unittest.main()
