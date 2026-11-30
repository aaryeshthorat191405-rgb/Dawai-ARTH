package com.dawai.arth

/**
 * Cleans speech-to-text output. Whisper-style models invent text on silence/noise ("Thank you.",
 * "Subtitles by...") or echo the vocabulary prompt back; acting on that would trigger random commands.
 * Pure Kotlin (no Android deps) so it is unit-testable; ml/speech_filters.py mirrors it.
 */
object SpeechFilters {
    /** Neutral vocabulary hint for the recogniser. Must NOT contain emergency words (echo would trigger SOS). */
    const val VOCAB_PROMPT = "dawai, goli, nurse, pharmacy, medicine, tablet, metformin, amlodipine, atorvastatin"

    private val VOCAB = VOCAB_PROMPT.split(",").map { it.trim() }.toSet()
    private val EXACT_JUNK = setOf("thank you", "thanks", "you", "bye", "okay", "ok", "hmm", "uh", "um")
    private val CONTAINS_JUNK = listOf("thanks for watching", "thank you for watching", "subtitles by", "amara.org",
        "subscribe", "transcribed by", "www.", "http")
    private val splitter = Regex("[\\s.,!?;:।\"'()\\-]+")

    fun normalize(s: String) = s.lowercase().split(splitter).filter { it.isNotEmpty() }.joinToString(" ")

    /** Returns usable text, or null when the transcript is empty / hallucinated / a prompt echo. */
    fun clean(raw: String?): String? {
        val t = raw?.trim().orEmpty()
        if (t.isEmpty()) return null
        val norm = normalize(t)
        if (norm.isEmpty()) return null                         // punctuation only
        if (norm in EXACT_JUNK) return null
        if (CONTAINS_JUNK.any { norm.contains(it) }) return null
        val toks = norm.split(" ")
        if (toks.size >= 3 && toks.all { it in VOCAB }) return null          // prompt echo
        if (toks.size >= 4 && toks.toSet().size.toDouble() / toks.size <= 0.25) return null   // "आप आप आप आप"
        return t
    }
}
