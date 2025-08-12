import unittest
from summarize import summarize_text, generate_quiz

class TestSummarize(unittest.TestCase):

    def setUp(self):
        self.sample_text = (
            "Artificial Intelligence is the simulation of human intelligence processes "
            "by machines, especially computer systems. These processes include learning, "
            "reasoning, and self-correction."
        )

    def test_summarize_text(self):
        summary = summarize_text(self.sample_text)
        self.assertIsInstance(summary, str)
        self.assertLess(len(summary), len(self.sample_text))

    def test_generate_quiz(self):
        quiz = generate_quiz(self.sample_text)
        self.assertIsInstance(quiz, list)
        self.assertGreater(len(quiz), 0)
        for question in quiz:
            self.assertIn('question', question)
            self.assertIn('options', question)
            self.assertGreater(len(question['options']), 1)

if __name__ == '__main__':
    unittest.main()