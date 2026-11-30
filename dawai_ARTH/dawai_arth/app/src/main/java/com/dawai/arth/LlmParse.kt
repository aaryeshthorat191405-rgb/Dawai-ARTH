package com.dawai.arth

import org.json.JSONException
import org.json.JSONObject

/** Pure (Android-free) parsing of the LLM's answer, so it can be unit-tested on the JVM. Mirrored in ml/llm_parse.py. */
object LlmParse {
    val INTENTS = setOf("EMERGENCY", "MEDICINE_TAKEN", "MEDICINE_NEXT", "FIND_PHARMACY", "FIND_CLINIC",
        "CALL_NURSE", "CALL_FAMILY", "CHAT", "UNKNOWN")

    /** Extracts the first text block from a Messages API response and parses it. */
    fun parseResponse(apiJson: String): LlmResult? {
        val content = JSONObject(apiJson).optJSONArray("content") ?: return null
        for (i in 0 until content.length()) {
            val b = content.getJSONObject(i)
            if (b.optString("type") == "text") return parseReply(b.optString("text"))
        }
        return null
    }

    /**
     * Model text -> LlmResult. Tolerates code fences / extra prose around the JSON. Unknown intents become CHAT
     * (never an action). Plain text with no JSON is treated as a CHAT reply. Empty -> null.
     */
    fun parseReply(raw: String): LlmResult? {
        val t = raw.trim()
        if (t.isEmpty()) return null
        val s = t.indexOf('{'); val e = t.lastIndexOf('}')
        if (s < 0 || e <= s) return LlmResult("CHAT", t.take(300))
        val o = try { JSONObject(t.substring(s, e + 1)) } catch (ex: JSONException) { return LlmResult("CHAT", t.take(300)) }
        var intent = o.optString("intent", "UNKNOWN").trim().uppercase()
        if (intent !in INTENTS) intent = "CHAT"
        return LlmResult(intent, o.optString("reply", "").trim())
    }
}
