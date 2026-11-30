"""Score the cloud LLM layer (same prompt as LlmClient.kt) on the hand-written sets. NEEDS NETWORK + a key:
    export ANTHROPIC_API_KEY=sk-ant-...
    python3 eval_llm.py [--model claude-haiku-5-5] [--sets eval/fresh_set.jsonl eval/eval_set.jsonl]
Prints accuracy per set, emergency recall, non-emergency->EMERGENCY rate and every miss. Not run in the build sandbox (no network)."""
import json, os, re, sys, urllib.request
from llm_parse import parse_reply, parse_response

MODEL = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "claude-haiku-5-5"
SETS = sys.argv[sys.argv.index("--sets") + 1:] if "--sets" in sys.argv else ["eval/eval_set.jsonl", "eval/blind_set.jsonl", "eval/fresh_set.jsonl"]
KEY = os.environ.get("ANTHROPIC_API_KEY") or sys.exit("set ANTHROPIC_API_KEY")
LANGS = {"hi": "Hindi", "en": "English", "mr": "Marathi", "ta": "Tamil", "bn": "Bengali", "te": "Telugu", "gu": "Gujarati", "mix": "Hindi"}

# Extract the exact prompt from LlmClient.kt so the harness cannot drift from the app.
src = open("../app/src/main/java/com/dawai/arth/LlmClient.kt", encoding="utf-8").read()
PROMPT = re.search(r'fun system\(langName: String, medsSummary: String\) = """(.*?)""".trim\(\)', src, re.S).group(1).strip()

def ask(text, lang):
    sysmsg = PROMPT.replace("$langName", LANGS.get(lang, "English")).replace("$medsSummary", "Metformin 08:00; Amlodipine 13:00")
    body = json.dumps({"model": MODEL, "max_tokens": 160, "system": sysmsg, "messages": [{"role": "user", "content": text}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body,
        {"content-type": "application/json", "x-api-key": KEY, "anthropic-version": "2023-06-01"})
    return parse_response(urllib.request.urlopen(req, timeout=30).read().decode())

for fn in SETS:
    rs = [json.loads(l) for l in open(fn, encoding="utf-8")]
    ok = em = emn = fe = ne = 0; misses = []
    for r in rs:
        got = ask(r["text"], r["lang"]); intent = got[0] if got else "NONE"
        want = r["intent"]; good = intent == want or (want == "UNKNOWN" and intent in ("CHAT", "UNKNOWN"))
        ok += good
        if want == "EMERGENCY": emn += 1; em += intent == "EMERGENCY"
        else: ne += 1; fe += intent == "EMERGENCY"
        if not good: misses.append((want, intent, r["text"]))
    print(f"\n{fn}: {ok}/{len(rs)} = {ok/len(rs):.3f} | emergency recall {em}/{emn} | non-emergency -> EMERGENCY {fe}/{ne}")
    for w, g, t in misses: print(f"   miss want={w:14s} got={g:14s} {t!r}")
