import unittest
from bot import ABOUT, DESCRIPTION, KEYBOARD, TERMS, QUESTIONS, lookup_term, calculate_value

class BotTests(unittest.TestCase):
    def test_profile(self):
        self.assertLessEqual(len(ABOUT), 120)
        self.assertLessEqual(len(DESCRIPTION), 512)

    def test_three_buttons(self):
        self.assertEqual(sum(map(len, KEYBOARD.keyboard)), 3)

    def test_glossary(self):
        self.assertIn("Bitcoin", lookup_term(" BTC "))
        self.assertIsNone(lookup_term("not a term"))
        self.assertGreaterEqual(len(TERMS), 10)

    def test_calculator(self):
        for entry, expected in [("0.25 40000", "10000"), ("1.23 0.4", "0.492"), ("0 100", "0"), ("1 0.000000000001", "0.000000000001")]:
            with self.subTest(entry=entry):
                self.assertEqual(calculate_value(entry), expected)

    def test_bad_inputs(self):
        for entry in ["", "1", "-1 2", "NaN 2", "Infinity 2", "1 2 3", "1e999999 2", "0e999999 2", "1 0.0000000000001", "10000000000000000000 2"]:
            with self.subTest(entry=entry):
                with self.assertRaises(ValueError):
                    calculate_value(entry)

    def test_quiz(self):
        self.assertEqual(len(QUESTIONS), 5)
        for prompt, choices, answer, explanation in QUESTIONS:
            self.assertEqual(len(choices), 3)
            self.assertIn(answer, "ABC")
            self.assertTrue(prompt and explanation)

if __name__ == "__main__":
    unittest.main()
