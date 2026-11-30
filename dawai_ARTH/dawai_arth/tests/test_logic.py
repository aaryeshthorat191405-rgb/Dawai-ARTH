"""Run:  cd ml && python3 -m unittest discover -s ../tests -v
Python mirrors of the Kotlin logic + regression gates on the hand-written evaluation sets."""
import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ml"))
os.chdir(os.path.join(os.path.dirname(__file__), "..", "ml"))
import sos, speech_filters as sf, llm_parse as lp
from pipeline import decide

def rows(fn): return [json.loads(l) for l in open(fn, encoding="utf-8")]

class SosTests(unittest.TestCase):
    def test_immediate(self):
        for t in ["mujhe bachao", "somebody help me please", "मुझे बचाओ", "108", "ambulance bulao"]:
            self.assertEqual(sos.level(t), 2, t)
    def test_boundaries(self):
        for t in ["helpful person", "call 1120 now", "sar mein dard hai", "the weather is nice"]:
            self.assertEqual(sos.level(t), 0, t)
    def test_confirm(self):
        for t in ["my chest pain is back", "saans nahi aa rahi", "मला श्वास घेता येत नाही", "நெஞ்சு வலிக்கிறது"]:
            self.assertEqual(sos.level(t), 1, t)
    def test_json_asset_in_sync(self):
        a = json.load(open("../app/src/main/assets/sos_lexicon.json", encoding="utf-8"))
        self.assertEqual(a["immediate"], sos.IMMEDIATE); self.assertEqual(a["confirm"], sos.CONFIRM)

class FilterTests(unittest.TestCase):
    def test_junk(self):
        for t in ["Thank you.", "Thanks for watching!", "Subtitles by the Amara.org community", "  ...  ", None, sf.VOCAB_PROMPT, "आप आप आप आप आप"]:
            self.assertIsNone(sf.clean(t), t)
    def test_keep(self):
        self.assertEqual(sf.clean(" nurse ko phone lagao "), "nurse ko phone lagao")
        self.assertEqual(sf.clean("nurse"), "nurse")
    def test_prompt_has_no_sos_words(self):
        self.assertEqual(sos.level(sf.VOCAB_PROMPT), 0)

class LlmParseTests(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(lp.parse_reply('{"intent":"CALL_NURSE","reply":""}'), ("CALL_NURSE", ""))
        self.assertEqual(lp.parse_reply('Sure\n```json\n{"intent":"chat","reply":"Rest."}\n```'), ("CHAT", "Rest."))
        self.assertEqual(lp.parse_reply('{"intent":"DELETE_ALL","reply":"x"}')[0], "CHAT")
        self.assertEqual(lp.parse_reply("Please call your nurse.")[0], "CHAT")
        self.assertIsNone(lp.parse_reply("  "))
        api = json.dumps({"content": [{"type": "thinking", "thinking": "x"}, {"type": "text", "text": '{"intent":"MEDICINE_NEXT","reply":""}'}]})
        self.assertEqual(lp.parse_response(api)[0], "MEDICINE_NEXT")

class RegressionGates(unittest.TestCase):
    """Fail if a retrain makes the shipped model worse than the numbers reported in eval_report.md."""
    def run_set(self, fn):
        rs = [r for r in rows(fn)]; ok = em = emn = fnow = ne = 0; core = 0
        for r in rs:
            d, _ = decide(r["text"])
            good = (d in ("SOS_NOW", "SOS_CONFIRM")) if r["intent"] == "EMERGENCY" else (d == "LLM" if r["intent"] == "UNKNOWN" else d == r["intent"])
            if r["group"] == "core": core += 1; ok += good
            if r["intent"] == "EMERGENCY": emn += 1; em += d in ("SOS_NOW", "SOS_CONFIRM")
            else: ne += 1; fnow += d == "SOS_NOW"
        return ok / core, em / emn, fnow
    def test_fresh(self):
        acc, rec, fnow = self.run_set("eval/fresh_set.jsonl")
        self.assertGreaterEqual(acc, 0.92); self.assertGreaterEqual(rec, 0.90); self.assertEqual(fnow, 0)
    def test_dev_and_blind(self):
        for fn in ("eval/eval_set.jsonl", "eval/blind_set.jsonl"):
            acc, rec, fnow = self.run_set(fn)
            self.assertGreaterEqual(acc, 0.93, fn); self.assertEqual(rec, 1.0, fn); self.assertEqual(fnow, 0, fn)

if __name__ == "__main__":
    unittest.main()
