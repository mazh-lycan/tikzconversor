import unittest

from tikz2jpeg.converter import _build_latex_document


class BuildLatexDocumentTests(unittest.TestCase):
    def test_wraps_raw_tikz_in_tikzpicture(self):
        doc = _build_latex_document(r"\node {hello};", "")
        self.assertIn(r"\begin{tikzpicture}", doc)
        self.assertIn(r"\node {hello};", doc)
        self.assertIn(r"\end{tikzpicture}", doc)

    def test_preserves_existing_tikzpicture(self):
        source = r"\begin{tikzpicture}\draw (0,0)--(1,1);\end{tikzpicture}"
        doc = _build_latex_document(source, "")
        self.assertEqual(doc.count(r"\begin{tikzpicture}"), 1)
        self.assertIn(r"\draw (0,0)--(1,1);", doc)


if __name__ == "__main__":
    unittest.main()
