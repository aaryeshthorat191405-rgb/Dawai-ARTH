"""Python mirror of LlmParse.kt (+ the prompt contract used by eval_llm.py)."""
import json
INTENTS = {"EMERGENCY","MEDICINE_TAKEN","MEDICINE_NEXT","FIND_PHARMACY","FIND_CLINIC","CALL_NURSE","CALL_FAMILY","CHAT","UNKNOWN"}

def parse_reply(raw):
    t = raw.strip()
    if not t: return None
    s, e = t.find("{"), t.rfind("}")
    if s < 0 or e <= s: return ("CHAT", t[:300])
    try: o = json.loads(t[s:e+1])
    except ValueError: return ("CHAT", t[:300])
    intent = str(o.get("intent", "UNKNOWN")).strip().upper()
    if intent not in INTENTS: intent = "CHAT"
    return (intent, str(o.get("reply", "")).strip())

def parse_response(api_json):
    for b in json.loads(api_json).get("content", []):
        if b.get("type") == "text": return parse_reply(b.get("text", ""))
    return None
