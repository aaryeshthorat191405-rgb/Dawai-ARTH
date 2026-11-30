package com.dawai.arth

import android.content.Context
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.os.Handler
import android.os.Looper

/** Text-to-speech wrapper. Speaks slowly (elderly-friendly) and calls onDone when finished. */
class Speaker(context: Context) {
    private var ready = false
    private val main = Handler(Looper.getMainLooper())
    private var pending: Triple<String, String, (() -> Unit)?>? = null
    private val callbacks = HashMap<String, () -> Unit>()

    private val tts: TextToSpeech = TextToSpeech(context.applicationContext) { status ->
        ready = status == TextToSpeech.SUCCESS
        pending?.let { (t, l, cb) -> speak(t, l, cb) }
        pending = null
    }

    init {
        tts.setSpeechRate(0.85f)
        tts.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String?) {}
            override fun onError(id: String?) { finish(id) }
            override fun onDone(id: String?) { finish(id) }
            private fun finish(id: String?) {
                val cb = callbacks.remove(id) ?: return
                main.post { cb() }
            }
        })
    }

    fun speak(text: String, lang: String, onDone: (() -> Unit)? = null) {
        if (!ready) { pending = Triple(text, lang, onDone); return }
        val res = tts.setLanguage(Strings.locale(lang))
        if (res == TextToSpeech.LANG_MISSING_DATA || res == TextToSpeech.LANG_NOT_SUPPORTED) {
            tts.setLanguage(Strings.locale("en"))
        }
        val id = System.nanoTime().toString()
        if (onDone != null) callbacks[id] = onDone
        tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, id)
    }

    fun stop() = tts.stop()
    fun shutdown() { tts.stop(); tts.shutdown() }
}
