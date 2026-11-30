package com.dawai.arth

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class LlmParseTest {
    @Test fun parsesPlainJson() {
        val r = LlmParse.parseReply("""{"intent":"CALL_NURSE","reply":""}""")!!
        assertEquals("CALL_NURSE", r.intent); assertEquals("", r.reply)
    }

    @Test fun toleratesFencesAndProse() {
        val r = LlmParse.parseReply("Sure!\n```json\n{\"intent\": \"chat\", \"reply\": \"Rest and drink water.\"}\n```")!!
        assertEquals("CHAT", r.intent); assertEquals("Rest and drink water.", r.reply)
    }

    @Test fun unknownIntentBecomesChatNeverAnAction() {
        assertEquals("CHAT", LlmParse.parseReply("""{"intent":"DELETE_EVERYTHING","reply":"ok"}""")!!.intent)
    }

    @Test fun plainTextIsChat() {
        assertEquals("CHAT", LlmParse.parseReply("Please call your nurse.")!!.intent)
    }

    @Test fun emptyIsNull() { assertNull(LlmParse.parseReply("   ")) }

    @Test fun readsFirstTextBlock() {
        val api = """{"content":[{"type":"thinking","thinking":"x"},{"type":"text","text":"{\"intent\":\"MEDICINE_NEXT\",\"reply\":\"\"}"}]}"""
        assertEquals("MEDICINE_NEXT", LlmParse.parseResponse(api)!!.intent)
        assertNull(LlmParse.parseResponse("""{"content":[]}"""))
    }
}
