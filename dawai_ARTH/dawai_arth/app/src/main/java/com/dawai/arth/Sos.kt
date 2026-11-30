package com.dawai.arth

import android.content.Context
import org.json.JSONObject

class SosLexicon(val immediate: List<String>, val confirm: List<String>)

/**
 * Emergency detection, tiered. Lexicon lives in assets/sos_lexicon.json (written by ml/sos.py; the Python
 * mirror ml/sos.py::level() MUST behave identically).
 *
 *  IMMEDIATE : explicit calls for help / ambulance      -> start SOS now
 *  CONFIRM   : symptom words (breathing, chest, fall...) -> ask "Do you need an ambulance?" first
 *
 * Matching: ASCII entry -> whole-token match (token == entry, or token startsWith entry when entry.length >= 5);
 *           an ASCII entry with a space matches as a whole-word phrase.
 *           non-ASCII entry -> substring of the lower-cased text (Indic words carry suffixes).
 */
object Sos {
    const val NONE = 0
    const val CONFIRM = 1
    const val IMMEDIATE = 2

    private val splitter = Regex("[\\s.,!?;:।\"'()\\-]+")

    fun load(ctx: Context): SosLexicon {
        val txt = ctx.assets.open("sos_lexicon.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
        return parse(txt)
    }

    fun parse(json: String): SosLexicon {
        val o = JSONObject(json)
        fun list(k: String) = o.getJSONArray(k).let { a -> List(a.length()) { a.getString(it) } }
        return SosLexicon(list("immediate"), list("confirm"))
    }

    fun level(text: String, lex: SosLexicon): Int = when {
        hit(text, lex.immediate) -> IMMEDIATE
        hit(text, lex.confirm) -> CONFIRM
        else -> NONE
    }

    fun tokens(text: String): List<String> = text.lowercase().split(splitter).filter { it.isNotEmpty() }

    private fun hit(text: String, entries: List<String>): Boolean {
        val low = text.lowercase()
        val toks = tokens(text)
        val joined = " " + toks.joinToString(" ") + " "
        for (e in entries) {
            if (e.all { it.code < 128 }) {
                if (e.contains(' ')) {
                    if (joined.contains(" $e ")) return true
                } else if (toks.any { it == e || (e.length >= 5 && it.startsWith(e)) }) return true
            } else if (low.contains(e)) return true
        }
        return false
    }
}
