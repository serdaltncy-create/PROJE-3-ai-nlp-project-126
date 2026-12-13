import unittest

from nlp_core import analyze_batch, analyze_text, detect_language, extract_keywords


class NlpCoreTests(unittest.TestCase):
    def test_turkish_sentiment(self):
        result = analyze_text("Bu harika ve kaliteli bir uygulama.")
        self.assertEqual(result["language"], "Türkçe")
        self.assertEqual(result["sentiment"]["label"], "Pozitif")

    def test_english_sentiment(self):
        result = analyze_text("This is a terrible and awful experience.")
        self.assertEqual(result["language"], "İngilizce")
        self.assertEqual(result["sentiment"]["label"], "Negatif")

    def test_empty_text_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_text("   ")

    def test_keywords_exclude_stopwords(self):
        keywords = extract_keywords("Bu bu bu proje iyi bir proje")
        words = [word for word, _ in keywords]
        self.assertNotIn("bu", words)
        self.assertIn("proje", words)

    def test_language_detection(self):
        self.assertEqual(detect_language("Bu işlem için teşekkür ederim"), "Türkçe")

    def test_batch_skips_empty_text(self):
        results = analyze_batch(["Merhaba", "", "  ", "Good product"])
        self.assertEqual(len(results), 2)


if __name__ == "__main__":
    unittest.main()
