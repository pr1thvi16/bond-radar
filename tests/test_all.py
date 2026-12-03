import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from analyzer import analyze, chunks

LETTER = (ROOT / "samples" / "offer.txt").read_text()


def reply(*items):
    return lambda _: "Here you go:\n" + json.dumps({"findings": list(items)})


def offline(_):
    raise ConnectionError


class T(unittest.TestCase):
    def test_invented_quote_is_removed(self):
        r = analyze(LETTER, reply({"category": "bond", "quote": "You must pay INR 900000 on exit."}))
        self.assertEqual(r["dropped"], 1)
        self.assertNotIn("900000", json.dumps(r["findings"]))

    def test_real_quote_is_kept_without_duplicate(self):
        r = analyze(LETTER, reply({"category": "notice", "quote": "Your notice period is 90 days.", "explanation": "Long."}))
        notice = [f for f in r["findings"] if f["category"] == "notice"]
        self.assertEqual([f["source"] for f in notice], ["model"])

    def test_works_without_model(self):
        r = analyze(LETTER, offline)
        self.assertEqual(r["mode"], "keyword only")
        self.assertEqual({f["category"] for f in r["findings"]},
                         {"bond", "notice", "non_compete", "documents", "pay", "ip", "termination", "location"})

    def test_bad_model_output(self):
        self.assertEqual(analyze(LETTER, lambda _: "not json")["mode"], "keyword only")

    def test_ordinary_sentence_not_flagged(self):
        self.assertEqual(analyze("You are entitled to company holidays.", offline)["findings"], [])

    def test_long_letter_is_not_cut(self):
        long = "This is an ordinary sentence. " * 500
        self.assertEqual(sum(p.count("ordinary") for p in chunks(long)), 500)


if __name__ == "__main__":
    unittest.main()
