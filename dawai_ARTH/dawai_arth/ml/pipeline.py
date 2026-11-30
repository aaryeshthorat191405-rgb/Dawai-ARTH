"""Python mirror of the app decision pipeline (MainActivity.handle): lexicon -> model -> (LLM for the rest)."""
from nb import Model
import sos

MODEL = Model("../app/src/main/assets/intent_model.json")
LLM_BELOW = 0.7        # model confidence under which the app asks the LLM (when online)


def decide(text, llm_enabled=False):
    """Returns (decision, source). decision: SOS_NOW | SOS_CONFIRM | <intent> | LLM"""
    lv = sos.level(text)
    if lv == 2:
        return "SOS_NOW", "lexicon"
    if lv == 1:
        return "SOS_CONFIRM", "lexicon"
    intent, p = MODEL.predict(text)
    if intent == "EMERGENCY":
        return "SOS_CONFIRM", "model"
    if intent == "UNKNOWN":
        return "LLM", "model"
    if llm_enabled and p < LLM_BELOW:
        return "LLM", "model-lowconf"
    return intent, "model"
