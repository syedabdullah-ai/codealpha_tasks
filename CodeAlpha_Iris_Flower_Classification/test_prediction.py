import unittest
from pathlib import Path

from prediction import load_models, predict, SAMPLES


class PredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models=load_models(Path(__file__).resolve().parent)

    def test_original_artifacts_on_three_examples(self):
        for example,values in SAMPLES.items():
            with self.subTest(example=example):
                label,probs=predict(self.models,values)
                self.assertEqual(label,example.removesuffix(" example"))
                self.assertAlmostEqual(sum(probs.values()),1.0,places=6)
                self.assertEqual(label,max(probs,key=probs.get))

    def test_reject_invalid_measurements(self):
        for bad in ([0,3,2,1],[float("nan"),3,2,1],[5,3,2]):
            with self.assertRaises(ValueError):
                predict(self.models,bad)


if __name__=="__main__":
    unittest.main()
