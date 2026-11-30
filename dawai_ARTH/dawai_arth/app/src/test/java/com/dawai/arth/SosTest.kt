package com.dawai.arth

import org.junit.Assert.assertEquals
import org.junit.Test

class SosTest {
    private val lex = Sos.parse(
        """{"immediate":["help","ambulance","108","112","bachao","madad","बचाओ"],
            "confirm":["chest pain","saans nahi","fell down","सीने में","श्वास","நெஞ்சு"]}"""
    )

    private fun lv(t: String) = Sos.level(t, lex)

    @Test fun explicitHelpIsImmediate() {
        assertEquals(Sos.IMMEDIATE, lv("mujhe bachao"))
        assertEquals(Sos.IMMEDIATE, lv("somebody help me please"))
        assertEquals(Sos.IMMEDIATE, lv("मुझे बचाओ"))
        assertEquals(Sos.IMMEDIATE, lv("108"))
    }

    @Test fun wordBoundariesAvoidFalseAlarms() {
        assertEquals(Sos.NONE, lv("helpful person"))      // 'help' must not match inside 'helpful'
        assertEquals(Sos.NONE, lv("call 1120 now"))       // '112' must not match inside '1120'
        assertEquals(Sos.NONE, lv("sar mein dard hai"))
    }

    @Test fun symptomsNeedConfirmation() {
        assertEquals(Sos.CONFIRM, lv("my chest pain is back"))
        assertEquals(Sos.CONFIRM, lv("saans nahi aa rahi"))
        assertEquals(Sos.CONFIRM, lv("मला श्वास घेता येत नाही"))
        assertEquals(Sos.CONFIRM, lv("நெஞ்சு வலிக்கிறது"))
    }
}
