package com.dawai.arth

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class SpeechFiltersTest {
    @Test fun dropsSilenceHallucinations() {
        assertNull(SpeechFilters.clean("Thank you."))
        assertNull(SpeechFilters.clean("Thanks for watching!"))
        assertNull(SpeechFilters.clean("Subtitles by the Amara.org community"))
        assertNull(SpeechFilters.clean("  ...  "))
        assertNull(SpeechFilters.clean(null))
    }

    @Test fun dropsPromptEchoAndLoops() {
        assertNull(SpeechFilters.clean(SpeechFilters.VOCAB_PROMPT))
        assertNull(SpeechFilters.clean("आप आप आप आप आप"))
    }

    @Test fun promptNeverContainsEmergencyWords() {
        val p = SpeechFilters.VOCAB_PROMPT.lowercase()
        listOf("help", "bachao", "madad", "ambulance", "emergency").forEach { assert(!p.contains(it)) }
    }

    @Test fun keepsRealCommands() {
        assertEquals("nurse ko phone lagao", SpeechFilters.clean(" nurse ko phone lagao "))
        assertEquals("nurse", SpeechFilters.clean("nurse"))                 // single vocab word is legitimate
        assertEquals("दवाई ले ली", SpeechFilters.clean("दवाई ले ली"))
    }
}
