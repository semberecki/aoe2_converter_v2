import json
import tempfile
import unittest
from pathlib import Path

from mandala import modinfo


class PlainTest(unittest.TestCase):
    def test_pairs_become_typographic(self):
        self.assertEqual(modinfo.plain('the mod "Bold Fish Border" (72359)'),
                         "the mod “Bold Fish Border” (72359)")

    def test_several_pairs_and_a_lone_quote(self):
        self.assertEqual(modinfo.plain('"a" and "b", 5" long'),
                         "“a” and “b”, 5” long")

    def test_a_pair_does_not_reach_over_a_line_end(self):
        self.assertEqual(modinfo.plain('one "\ntwo"'), "one ”\ntwo”")

    def test_text_without_quotes_is_unchanged(self):
        self.assertEqual(modinfo.plain("No more plants v2 - from 2553"), "No more plants v2 - from 2553")


class WriteTest(unittest.TestCase):
    def test_written_file_has_no_escaped_quote_and_parses(self):
        info = {"Author": 'AoE Official\'s "[SunFestival] Relic Sun Marker"', "CacheStatus": 0,
                "Description": 'line one\n- "quoted" item', "Title": "[sempire] x v3"}
        with tempfile.TemporaryDirectory() as folder:
            for compact in (False, True):
                path = Path(folder) / "info.json"
                modinfo.write(path, info, compact=compact)
                text = path.read_text(encoding="utf-8")
                self.assertNotIn('\\"', text)
                read = json.loads(text)
                self.assertEqual(read["Title"], "[sempire] x v3")
                self.assertEqual(read["CacheStatus"], 0)
                self.assertIn("“[SunFestival] Relic Sun Marker”", read["Author"])
                # what the game does to it: texts written back without escaping stay JSON
                rewritten = "{" + ",".join(f'"{k}":' + (f'"{v}"' if isinstance(v, str) else str(v))
                                           for k, v in read.items()) + "}"
                json.loads(rewritten, strict=False)


if __name__ == "__main__":
    unittest.main()
