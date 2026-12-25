import base64
import hashlib
import json
import re
import unittest

from scripts.build import ROOT, read_cards, render, comparison


class AtlasTests(unittest.TestCase):
    def test_unique_bilingual_index(self):
        cards = read_cards()
        self.assertEqual(len(cards), 73)
        self.assertEqual(len({r["id"] for r in cards}), len(cards))
        for card in cards:
            self.assertNotEqual(card["en"]["question"], card["zh"]["question"])
            self.assertTrue((ROOT / "interview" / card["path"]).is_file())
            self.assertTrue((ROOT / "interview/en" / card["path"]).is_file())

    def test_protocol_and_holdout(self):
        curve = comparison()
        self.assertIsNone(curve[0]["adaptive"])
        for result in curve:
            if result["margin"] is not None:
                self.assertLessEqual(result["calibration"]["mean"], result["k"])
        row = curve[6]
        self.assertEqual((row["fixed"]["hits"], row["margin"]), (958, 20))
        self.assertEqual(row["adaptive"], dict(mean=7.936, tail=15, hits=933, total=1000))

    def test_embedded_data_cannot_end_a_script(self):
        value = [dict(title="</script><p>@@CSS@@")]
        source = render(value, [])
        raw = re.search(r'id="data">(.*?)</script>', source).group(1)
        self.assertEqual(json.loads(raw)["cards"], value)

    def test_exact_script_and_style_hashes(self):
        source = render([], [])
        blocks = re.findall(r'<(script|style)>(.*?)</\1>', source, re.S)
        self.assertEqual(len(blocks), 3)
        for _, content in blocks:
            digest = base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
            self.assertIn("'sha256-" + digest + "'", source)


if __name__ == "__main__":
    unittest.main()
