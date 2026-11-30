package com.dawai.arth

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioFormat
import android.media.AudioRecord
import android.media.MediaRecorder
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.util.Base64
import android.util.Log
import androidx.core.content.ContextCompat
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread
import kotlin.math.abs
import kotlin.math.sqrt

private const val TAG = "ArthVoice"

enum class VoiceFail { NO_PERMISSION, NO_SPEECH, NETWORK, AUTH, UNAVAILABLE }

/** Result of one listen(). Failures carry a reason so the UI can say the RIGHT thing (not always "I did not understand"). */
sealed class VoiceResult {
    data class Text(val text: String, val source: String) : VoiceResult()
    data class Fail(val reason: VoiceFail, val detail: String = "") : VoiceResult()
}

/** Speech-to-text. The callback is always invoked on the main thread, exactly once per listen() (unless cancelled). */
interface VoiceEngine {
    fun listen(lang: String, onResult: (VoiceResult) -> Unit)
    fun cancel()
}

/** A cloud speech-to-text service that takes a 16 kHz mono WAV. */
interface Transcriber {
    val name: String
    fun transcribe(wav: ByteArray, lang: String): VoiceResult
}

// ---------------------------------------------------------------------------------------------------------------
// Recording
// ---------------------------------------------------------------------------------------------------------------

class Capture(val pcm: ByteArray?, val fail: VoiceFail?)

/**
 * Records one utterance (16 kHz, mono, 16-bit) with
 *  - an ADAPTIVE speech threshold (v0.1 used a fixed RMS of 900, which quiet or elderly voices never reach, so the
 *    app silently "heard nothing"),
 *  - 1.5 s of trailing silence before it stops (elders pause mid-sentence),
 *  - peak normalisation (up to 6x) so soft voices are not lost on the cloud side.
 */
object AudioCapture {
    private const val RATE = 16000
    private const val FRAME_MS = 100
    private const val MAX_MS = 12_000
    private const val NEVER_SPOKE_MS = 7_000
    private const val END_SILENCE_MS = 1_500

    @SuppressLint("MissingPermission")
    fun record(isCancelled: () -> Boolean): Capture {
        val minBuf = AudioRecord.getMinBufferSize(RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT)
        if (minBuf <= 0) return Capture(null, VoiceFail.UNAVAILABLE)
        fun open(src: Int) = AudioRecord(src, RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, minBuf * 4)
        var rec = open(MediaRecorder.AudioSource.VOICE_RECOGNITION)
        if (rec.state != AudioRecord.STATE_INITIALIZED) {          // some phones refuse VOICE_RECOGNITION
            rec.release()
            rec = open(MediaRecorder.AudioSource.MIC)
        }
        if (rec.state != AudioRecord.STATE_INITIALIZED) { rec.release(); return Capture(null, VoiceFail.UNAVAILABLE) }

        val frame = ShortArray(RATE * FRAME_MS / 1000)
        val raw = ByteArrayOutputStream()
        var floor = 0.0
        var calib = 0
        var started = false
        var silentMs = 0
        var totalMs = 0
        var readError = false
        rec.startRecording()
        try {
            while (!isCancelled() && totalMs < MAX_MS) {
                val n = rec.read(frame, 0, frame.size)
                if (n <= 0) { readError = true; break }
                val level = rms(frame, n)
                val bb = ByteBuffer.allocate(n * 2).order(ByteOrder.LITTLE_ENDIAN)
                for (i in 0 until n) bb.putShort(frame[i])
                raw.write(bb.array())
                totalMs += FRAME_MS

                if (calib < 3) {                       // first 300 ms = background noise estimate
                    floor = if (calib == 0) level else minOf(floor, level)
                    calib++
                }
                val threshold = (floor * 2.5 + 150.0).coerceIn(300.0, 1500.0)
                if (level > threshold) { started = true; silentMs = 0 } else if (started) silentMs += FRAME_MS
                if (started && silentMs >= END_SILENCE_MS) break
                if (!started && totalMs >= NEVER_SPOKE_MS) break
            }
        } finally {
            runCatching { rec.stop() }
            rec.release()
        }
        if (!started) return Capture(null, if (readError) VoiceFail.UNAVAILABLE else VoiceFail.NO_SPEECH)
        return Capture(normalise(raw.toByteArray()), null)
    }

    private fun rms(buf: ShortArray, n: Int): Double {
        var sum = 0.0
        for (i in 0 until n) sum += buf[i] * buf[i].toDouble()
        return sqrt(sum / n)
    }

    /** Scales soft recordings up (never loud ones down), clipping safely. */
    private fun normalise(pcm: ByteArray): ByteArray {
        val bb = ByteBuffer.wrap(pcm).order(ByteOrder.LITTLE_ENDIAN)
        val count = pcm.size / 2
        var peak = 1
        for (i in 0 until count) peak = maxOf(peak, abs(bb.getShort(i * 2).toInt()))
        if (peak >= 12_000) return pcm
        val gain = minOf(6.0, 24_000.0 / peak)
        val out = ByteBuffer.allocate(pcm.size).order(ByteOrder.LITTLE_ENDIAN)
        for (i in 0 until count) {
            val v = (bb.getShort(i * 2) * gain).toInt().coerceIn(-32768, 32767)
            out.putShort(v.toShort())
        }
        return out.array()
    }

    fun wav(pcm: ByteArray): ByteArray {
        val h = ByteBuffer.allocate(44).order(ByteOrder.LITTLE_ENDIAN)
        h.put("RIFF".toByteArray()).putInt(36 + pcm.size).put("WAVE".toByteArray())
        h.put("fmt ".toByteArray()).putInt(16).putShort(1).putShort(1).putInt(RATE).putInt(RATE * 2).putShort(2).putShort(16)
        h.put("data".toByteArray()).putInt(pcm.size)
        return h.array() + pcm
    }
}

// ---------------------------------------------------------------------------------------------------------------
// Cloud transcribers
// ---------------------------------------------------------------------------------------------------------------

private fun httpFail(code: Int, body: String?, who: String): VoiceResult.Fail {
    Log.w(TAG, "$who HTTP $code ${body?.take(200)}")
    val reason = if (code == 401 || code == 403 || code == 429) VoiceFail.AUTH else VoiceFail.UNAVAILABLE
    return VoiceResult.Fail(reason, "$who HTTP $code")   // 401/403 = bad key, 429 = out of quota/rate limit
}

private fun readBody(conn: HttpURLConnection, ok: Boolean): String? = try {
    (if (ok) conn.inputStream else conn.errorStream)?.bufferedReader(Charsets.UTF_8)?.readText()
} catch (e: IOException) { null }

/** OpenAI Whisper (/v1/audio/transcriptions). */
class WhisperTranscriber(private val apiKey: String) : Transcriber {
    override val name = "whisper"

    override fun transcribe(wav: ByteArray, lang: String): VoiceResult {
        return try {
            val boundary = "----arth" + System.currentTimeMillis()
            val conn = URL("https://api.openai.com/v1/audio/transcriptions").openConnection() as HttpURLConnection
            conn.requestMethod = "POST"; conn.doOutput = true
            conn.connectTimeout = 8000; conn.readTimeout = 20000
            conn.setRequestProperty("Authorization", "Bearer $apiKey")
            conn.setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
            conn.outputStream.use { o ->
                fun field(n: String, v: String) =
                    o.write("--$boundary\r\nContent-Disposition: form-data; name=\"$n\"\r\n\r\n$v\r\n".toByteArray())
                field("model", "whisper-1"); field("language", lang)
                field("response_format", "text"); field("temperature", "0")
                field("prompt", SpeechFilters.VOCAB_PROMPT)
                o.write("--$boundary\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.wav\"\r\nContent-Type: audio/wav\r\n\r\n".toByteArray())
                o.write(wav); o.write("\r\n--$boundary--\r\n".toByteArray())
            }
            val code = conn.responseCode
            val body = readBody(conn, code == 200)
            if (code != 200) return httpFail(code, body, "whisper")
            SpeechFilters.clean(body)?.let { VoiceResult.Text(it, name) } ?: VoiceResult.Fail(VoiceFail.NO_SPEECH, "whisper: empty/filtered")
        } catch (e: IOException) {
            Log.w(TAG, "whisper network error: ${e.javaClass.simpleName}")
            VoiceResult.Fail(VoiceFail.NETWORK, "whisper network error")
        }
    }
}

/**
 * Wispr Flow Voice Interface API, REST variant (https://api-docs.wisprflow.ai , POST /api/v1/dash/api).
 * Body: {"audio": <base64 16 kHz wav>, "language": ["hi"], "context": {...}}  ->  {"text": "...", "detected_language": ...}
 * Wispr's API is access-controlled (apply via enterprise@wisprflow.ai); without a key this transcriber is never created.
 * [dictionary] supplies the person's medicine names so Flow spells them correctly.
 */
class WisprTranscriber(private val apiKey: String, private val dictionary: () -> List<String>) : Transcriber {
    override val name = "wispr"

    override fun transcribe(wav: ByteArray, lang: String): VoiceResult {
        return try {
            val ctx = JSONObject()
                .put("app", JSONObject().put("type", "other"))
                .put("dictionary_context", JSONArray(dictionary()))
            val body = JSONObject()
                .put("audio", Base64.encodeToString(wav, Base64.NO_WRAP))
                .put("language", JSONArray().put(lang))
                .put("context", ctx)
            val conn = URL("https://platform-api.wisprflow.ai/api/v1/dash/api").openConnection() as HttpURLConnection
            conn.requestMethod = "POST"; conn.doOutput = true
            conn.connectTimeout = 8000; conn.readTimeout = 20000
            conn.setRequestProperty("Authorization", "Bearer $apiKey")
            conn.setRequestProperty("Content-Type", "application/json")
            conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            val code = conn.responseCode
            val resp = readBody(conn, code == 200)
            if (code != 200) return httpFail(code, resp, "wispr")
            val text = JSONObject(resp ?: "{}").optString("text", "")
            SpeechFilters.clean(text)?.let { VoiceResult.Text(it, name) } ?: VoiceResult.Fail(VoiceFail.NO_SPEECH, "wispr: empty/filtered")
        } catch (e: IOException) {
            Log.w(TAG, "wispr network error: ${e.javaClass.simpleName}")
            VoiceResult.Fail(VoiceFail.NETWORK, "wispr network error")
        } catch (e: org.json.JSONException) {
            Log.w(TAG, "wispr bad JSON")
            VoiceResult.Fail(VoiceFail.UNAVAILABLE, "wispr bad response")
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------
// On-device recogniser (fallback)
// ---------------------------------------------------------------------------------------------------------------

/** Android's built-in recogniser. Used when no cloud key is set OR every cloud transcriber failed. Must run on the main thread. */
class SystemEngine(private val ctx: Context) : VoiceEngine {
    private val main = Handler(Looper.getMainLooper())
    private var rec: SpeechRecognizer? = null
    private var gen = 0

    override fun listen(lang: String, onResult: (VoiceResult) -> Unit) {
        cancel()
        if (!SpeechRecognizer.isRecognitionAvailable(ctx)) {
            onResult(VoiceResult.Fail(VoiceFail.UNAVAILABLE, "no speech recogniser installed (install/enable the Google app)"))
            return
        }
        start(lang, onResult, retriesLeft = 1)
    }

    private fun start(lang: String, onResult: (VoiceResult) -> Unit, retriesLeft: Int) {
        val my = ++gen
        var done = false
        var partial: String? = null
        fun finish(r: VoiceResult) {
            if (done || my != gen) return
            done = true
            rec?.destroy(); rec = null
            onResult(r)
        }
        val recognizer = SpeechRecognizer.createSpeechRecognizer(ctx)
        rec = recognizer
        recognizer.setRecognitionListener(object : RecognitionListener {
            override fun onResults(b: Bundle?) {
                val t = b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull() ?: partial
                val c = SpeechFilters.clean(t)
                finish(if (c != null) VoiceResult.Text(c, "system") else VoiceResult.Fail(VoiceFail.NO_SPEECH, "system: empty"))
            }
            override fun onPartialResults(b: Bundle?) {
                b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()?.let { partial = it }
            }
            override fun onError(e: Int) {
                Log.w(TAG, "system recogniser error $e")
                val c = SpeechFilters.clean(partial)
                when {
                    c != null && (e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT) ->
                        finish(VoiceResult.Text(c, "system"))
                    e == SpeechRecognizer.ERROR_RECOGNIZER_BUSY && retriesLeft > 0 && my == gen -> {
                        rec?.destroy(); rec = null
                        main.postDelayed({ if (my == gen) start(lang, onResult, retriesLeft - 1) }, 600)
                    }
                    e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT ->
                        finish(VoiceResult.Fail(VoiceFail.NO_SPEECH, "system error $e"))
                    e == SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS ->
                        finish(VoiceResult.Fail(VoiceFail.NO_PERMISSION, "system error $e"))
                    e == SpeechRecognizer.ERROR_NETWORK || e == SpeechRecognizer.ERROR_NETWORK_TIMEOUT || e == SpeechRecognizer.ERROR_SERVER ->
                        finish(VoiceResult.Fail(VoiceFail.NETWORK, "system error $e"))
                    else -> finish(VoiceResult.Fail(VoiceFail.UNAVAILABLE, "system error $e"))
                }
            }
            override fun onReadyForSpeech(p: Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(v: Float) {}
            override fun onBufferReceived(b: ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onEvent(t: Int, b: Bundle?) {}
        })
        val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, Strings.locale(lang).toLanguageTag())
            .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)
            .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1800L)
            .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, 1800L)
            .putExtra(RecognizerIntent.EXTRA_CALLING_PACKAGE, ctx.packageName)
        recognizer.startListening(i)
        // Safety net: some devices never call back. Do not leave the mic button dead.
        main.postDelayed({ finish(VoiceResult.Fail(VoiceFail.NO_SPEECH, "system: timeout")) }, 15_000)
    }

    override fun cancel() { gen++; rec?.destroy(); rec = null }
}

// ---------------------------------------------------------------------------------------------------------------
// Orchestrator
// ---------------------------------------------------------------------------------------------------------------

/**
 * Record once, then try each configured cloud transcriber in order (Wispr Flow -> Whisper). If they all fail for a
 * connectivity/key/quota reason, fall back to the on-device recogniser (the person has to speak once more).
 * With no cloud keys at all it goes straight to the on-device recogniser. v0.1 had NO fallback: a bad OpenAI key,
 * no quota or no data connection made every command end in "Sorry, I did not understand".
 */
class SmartVoiceEngine(private val ctx: Context, private val transcribers: List<Transcriber>) : VoiceEngine {
    private val main = Handler(Looper.getMainLooper())
    private val system = SystemEngine(ctx)
    private val gen = AtomicInteger()

    override fun listen(lang: String, onResult: (VoiceResult) -> Unit) {
        val my = gen.incrementAndGet()
        if (ContextCompat.checkSelfPermission(ctx, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            main.post { if (my == gen.get()) onResult(VoiceResult.Fail(VoiceFail.NO_PERMISSION, "RECORD_AUDIO not granted")) }
            return
        }
        if (transcribers.isEmpty()) { system.listen(lang) { if (my == gen.get()) onResult(it) }; return }

        thread(name = "arth-listen") {
            val cap = AudioCapture.record { my != gen.get() }
            if (my != gen.get()) return@thread
            val pcm = cap.pcm
            if (pcm == null) {
                main.post { if (my == gen.get()) onResult(VoiceResult.Fail(cap.fail ?: VoiceFail.NO_SPEECH, "no speech captured")) }
                return@thread
            }
            val wav = AudioCapture.wav(pcm)
            val failures = ArrayList<VoiceResult.Fail>()
            for (t in transcribers) {
                if (my != gen.get()) return@thread
                when (val r = t.transcribe(wav, lang)) {
                    is VoiceResult.Text -> { main.post { if (my == gen.get()) onResult(r) }; return@thread }
                    is VoiceResult.Fail -> failures += r
                }
            }
            val technical = failures.firstOrNull { it.reason != VoiceFail.NO_SPEECH }
            main.post {
                if (my != gen.get()) return@post
                if (technical == null) onResult(failures.firstOrNull() ?: VoiceResult.Fail(VoiceFail.NO_SPEECH))
                else system.listen(lang) { r ->            // cloud is down -> on-device recogniser; keep the cloud reason for diagnostics
                    if (my != gen.get()) return@listen
                    onResult(if (r is VoiceResult.Fail) VoiceResult.Fail(r.reason, "${technical.detail}; ${r.detail}") else r)
                }
            }
        }
    }

    override fun cancel() { gen.incrementAndGet(); system.cancel() }
}

object VoiceEngines {
    /** Order of preference: Wispr Flow (if key) -> Whisper (if key) -> on-device recogniser. */
    fun create(ctx: Context): VoiceEngine {
        val list = ArrayList<Transcriber>()
        if (BuildConfig.WISPR_FLOW_API_KEY.isNotBlank())
            list += WisprTranscriber(BuildConfig.WISPR_FLOW_API_KEY) { Store.meds(ctx).map { it.name } + listOf("Dawai ARTH") }
        if (BuildConfig.OPENAI_API_KEY.isNotBlank()) list += WhisperTranscriber(BuildConfig.OPENAI_API_KEY)
        return SmartVoiceEngine(ctx, list)
    }
}
