import runpy
import unittest
from pathlib import Path

checker = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/eval_overlap/check_text.py'))
long_enough = checker['long_enough']
norm = checker['norm']


class ShortReferenceTests(unittest.TestCase):
    def test_short_references(self):
        self.assertTrue(long_enough('أَهْلًا'))
        self.assertTrue(long_enough('hi'))
        self.assertFalse(long_enough('ـ َ…'))
        self.assertFalse(long_enough('短句'))
        self.assertTrue(long_enough('这是八个汉字示例'))

    def test_arabic_equivalents(self):
        self.assertEqual(norm('إلَـى المَدْرَسَة ١۲'), norm('الي المدرسه 12'))
        self.assertEqual(norm('ٱ آ أ إ ی ک'), norm('ا ا ا ا ي ك'))
        self.assertNotEqual(norm('بيت'), norm('بنت'))
