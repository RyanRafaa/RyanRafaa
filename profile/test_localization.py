import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import localize_profile as localization

ROOT = Path(__file__).resolve().parent


class LocalizationTests(unittest.TestCase):
    def test_each_english_card_has_a_translated_equivalent(self):
        for path in ROOT.glob("*.svg"):
            if path.name.endswith(".pt-BR.svg"):
                continue
            with self.subTest(card=path.name):
                en = ET.parse(path).getroot()
                pt = ET.parse(path.with_name(path.stem + ".pt-BR.svg")).getroot()
                self.assertEqual(en.get(localization.LANG), "en")
                self.assertEqual(pt.get(localization.LANG), "pt-BR")
                translated = localization.localize(en)
                tags = {"text", "tspan", "title", "desc"}
                def prose(root):
                    return [node.text for node in root.iter()
                            if node.tag.rsplit("}", 1)[-1] in tags]
                self.assertEqual(prose(translated), prose(pt))
                self.assertEqual(en.get("viewBox"), pt.get("viewBox"))
                def animation_count(root):
                    return sum(node.tag.rsplit("}", 1)[-1].startswith("animate") for node in root.iter())
                self.assertEqual(animation_count(en), animation_count(pt))

    def test_readme_assets_and_languages(self):
        for filename, portuguese in [("README.md", False), ("README.pt-BR.md", True)]:
            content = (ROOT.parent / filename).read_text(encoding="utf-8")
            self.assertNotRegex(content.lower(), r"instagram|steamcommunity")
            for src in re.findall(r'src="(profile/[^"]+)"', content):
                with self.subTest(readme=filename, image=src):
                    self.assertTrue((ROOT.parent / src).is_file())
                    self.assertEqual(src.endswith(".pt-BR.svg"), portuguese)

    def test_translated_maps_preserve_daily_counts(self):
        for filename in ["heatmap", "heatmap-3d"]:
            def counts(suffix):
                root = ET.parse(ROOT / f"{filename}{suffix}.svg").getroot()
                return {node.get("data-date"): (node.get("data-count"), node.get("data-level"))
                        for node in root.iter() if node.get("data-date")}
            self.assertEqual(counts(""), counts(".pt-BR"))


if __name__ == "__main__":
    unittest.main()
