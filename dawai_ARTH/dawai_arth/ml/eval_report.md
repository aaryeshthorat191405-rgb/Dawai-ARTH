# Evaluation report (Dawai ARTH v0.2)

All numbers produced by `ml/evaluate.py` / `ml/evaluate_pipeline.py` on hand-written utterances that are NOT generated from the
training templates (7 languages, native script + romanized, code-mixed). Reproduce: `cd ml && python3 evaluate_pipeline.py`.

## What was wrong with the old numbers
v0.1 reported ~99% held-out accuracy. That split put noisy copies of the same phrase on both sides (leak). On independent phrasing the
shipped v0.1 model scored **86.4%** (dev set), **35.7%** on sentences that should NOT trigger an action, and 3 of 123 non-emergencies
(e.g. "my leg hurts" in Marathi, "i am not feeling well") were classified EMERGENCY, i.e. would have auto-dialled 112.
On the blind set (before any fixes) v0.1-style training scored 86.4% with 5/76 false EMERGENCY and 5/15 emergencies missed by the model.

## Honest validation of v0.2
Grouped validation (split by base phrase, unseen wording): **76.1%** model-only. This is the realistic floor for the offline model
alone; the lexicon + confirm step + LLM hand-off exist because of it.

| set | status | core acc | no-act acc | emergency recall | non-emergency auto-dial 112 | asked to confirm |
|---|---|---|---|---|---|---|
| dev (146) | seen, weaknesses found here | 94.7% | 78.6% | 23/23 | 0/123 | 1 |
| blind (91) | tuned on after 1st look -> no longer blind | 97.5% | 80.0% | 15/15 | 0/76 | 2 |
| **fresh (75)** | written after fixes, never tuned on | **94.7%** | n/a | 11/12 | **0/63** | 0 |

Use the **fresh** row as the generalisation estimate. Sets are small (tens of utterances): treat +/-5 points as noise.

## Known remaining weaknesses
* Fresh miss: "i slipped and hit my head" -> model/lexicon do not flag it; online the LLM prompt should (not measured, see below).
* "what time is it" / "tell me the time" are read as MEDICINE_NEXT (word "time"). Statements such as "i walked to the pharmacy yesterday" still map to FIND_PHARMACY.
* `help` / `madad` etc. are whole-word triggers: "help yourself to tea" starts SOS; negations ("I don't need an ambulance") are not understood.
* Tamil is the weakest language in grouped validation (47%); collect real recordings before trusting it.

## NOT measured here (no network / GPU / Android SDK in the build sandbox)
* The cloud LLM (Claude Haiku) layer: run `python3 ml/eval_llm.py` with your key. It uses the exact prompt from `LlmClient.kt`.
* Wispr Flow and Whisper accuracy, and real-device behaviour of the Kotlin code (it has not been compiled; see README).
* `finetune_llm_lora.py` was only syntax-checked.
