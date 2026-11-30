"""Python mirror of SpeechFilters.kt."""
import re
VOCAB_PROMPT = "dawai, goli, nurse, pharmacy, medicine, tablet, metformin, amlodipine, atorvastatin"
VOCAB = {w.strip() for w in VOCAB_PROMPT.split(",")}
EXACT_JUNK = {"thank you", "thanks", "you", "bye", "okay", "ok", "hmm", "uh", "um"}
CONTAINS_JUNK = ["thanks for watching", "thank you for watching", "subtitles by", "amara.org", "subscribe", "transcribed by", "www.", "http"]
SPLIT = re.compile(r"[\s\.,!?;:।\"'()\-]+")

def normalize(s): return " ".join(t for t in SPLIT.split(s.lower()) if t)

def clean(raw):
    t = (raw or "").strip()
    if not t: return None
    n = normalize(t)
    if not n or n in EXACT_JUNK or any(j in n for j in CONTAINS_JUNK): return None
    toks = n.split(" ")
    if len(toks) >= 3 and all(x in VOCAB for x in toks): return None
    if len(toks) >= 4 and len(set(toks)) / len(toks) <= 0.25: return None
    return t
