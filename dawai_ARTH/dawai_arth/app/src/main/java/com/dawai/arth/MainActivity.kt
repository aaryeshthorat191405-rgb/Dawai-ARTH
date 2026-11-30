package com.dawai.arth

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.location.LocationManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.ScrollView
import android.telephony.SmsManager
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import java.util.Calendar

/** Elderly-first screen: one giant mic button, one red SOS button, big text, everything spoken aloud. */
class MainActivity : AppCompatActivity() {
    private companion object { const val REQ_MIC_TAP = 8 }

    private lateinit var classifier: IntentClassifier
    private lateinit var speaker: Speaker
    private lateinit var engine: VoiceEngine
    private lateinit var status: TextView
    private lateinit var heard: TextView
    private lateinit var mic: Button
    private lateinit var diag: TextView
    private lateinit var typed: EditText
    private lateinit var sosLex: SosLexicon
    private val main = Handler(Looper.getMainLooper())
    private var pendingMed: Med? = null
    private var busy = false
    private var awaitingSosConfirm = false
    private var retriesLeft = 0

    private val lang get() = Store.lang(this)
    private val yes = listOf("yes", "haan", "han", "ha", "ho", "हाँ", "हां", "हो", "ஆமாம்", "হ্যাঁ", "అవును", "હા", "okay", "ok")
    private val no = listOf("no", "nahi", "nahin", "nai", "na", "mat", "nako", "illai", "vendam", "vaddu", "kadu",
        "नहीं", "नही", "ना", "नाही", "नको", "இல்லை", "வேண்டாம்", "না", "নাহ", "కాదు", "వద్దు", "ના", "નથી")

    /** v2: confidence below which (and when online) the LLM gets the final say instead of the offline model. */
    private val llmBelow = 0.7

    /** If true, silence / an unclear answer to "Do you need an ambulance?" starts the SOS (fail-safe for people who collapsed). */
    private val sosOnSilence = true

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        classifier = IntentClassifier(this)
        sosLex = Sos.load(this)
        speaker = Speaker(this)
        engine = VoiceEngines.create(this)
        buildUi()
        Reminders.ensureChannel(this)
        Reminders.scheduleAll(this)
        askPermissions()
        if (!Store.configured(this)) startActivity(Intent(this, SetupActivity::class.java))
        handleIntent(intent)
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        handleIntent(intent)
    }

    override fun onResume() {
        super.onResume()
        refreshLabels()
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null); engine.cancel(); speaker.shutdown(); super.onDestroy()
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        // Mic tapped for the first time -> permission dialog -> start listening right after the person allows it.
        if (requestCode == REQ_MIC_TAP && ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) listen()
    }

    private fun handleIntent(i: Intent?) {
        val name = i?.getStringExtra(Reminders.EXTRA_MED) ?: return
        pendingMed = Store.meds(this).firstOrNull { it.name == name }
        retriesLeft = 1
        say(Strings.t(lang, "remind", name)) { listenSoon() }
    }

    // ---------- UI ----------
    @SuppressLint("SetTextI18n")
    private fun buildUi() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER_HORIZONTAL
            setPadding(32, 48, 32, 32)
        }
        val scroll = ScrollView(this).apply {
            isFillViewport = true; setBackgroundColor(Color.parseColor("#FFF8E7")); addView(root)
        }
        root.addView(TextView(this).apply {
            text = "Dawai ARTH"; textSize = 34f; setTypeface(null, Typeface.BOLD)
            setTextColor(Color.parseColor("#1B5E20")); gravity = Gravity.CENTER
        })
        status = TextView(this).apply {
            textSize = 26f; setTextColor(Color.BLACK); gravity = Gravity.CENTER; setPadding(0, 24, 0, 8)
        }
        heard = TextView(this).apply {
            textSize = 22f; setTextColor(Color.DKGRAY); gravity = Gravity.CENTER; minHeight = 140
        }
        diag = TextView(this).apply { textSize = 14f; setTextColor(Color.GRAY); gravity = Gravity.CENTER }
        typed = EditText(this).apply {
            textSize = 20f; inputType = InputType.TYPE_CLASS_TEXT; imeOptions = EditorInfo.IME_ACTION_SEND
            maxLines = 2; tag = "typed"
            setOnEditorActionListener { _, action, _ -> if (action == EditorInfo.IME_ACTION_SEND) { submitTyped(); true } else false }
        }
        val sendBtn = Button(this).apply { text = "➤"; textSize = 22f; contentDescription = "Send"; setOnClickListener { submitTyped() } }
        val typedRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            addView(typed, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            addView(sendBtn, LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, LinearLayout.LayoutParams.WRAP_CONTENT))
        }
        mic = Button(this).apply {
            textSize = 28f; setTextColor(Color.WHITE); setTypeface(null, Typeface.BOLD)
            background = GradientDrawable().apply { shape = GradientDrawable.OVAL; setColor(Color.parseColor("#2E7D32")) }
            setOnClickListener { listen() }
            contentDescription = "Speak"
        }
        val sos = Button(this).apply {
            textSize = 30f; setTextColor(Color.WHITE); setTypeface(null, Typeface.BOLD)
            background = GradientDrawable().apply { cornerRadius = 40f; setColor(Color.parseColor("#C62828")) }
            setOnClickListener { emergency() }
            tag = "sos"
        }
        val setup = Button(this).apply {
            textSize = 18f; setOnClickListener { startActivity(Intent(this@MainActivity, SetupActivity::class.java)) }
            tag = "setup"
        }
        root.addView(status); root.addView(heard); root.addView(diag)
        root.addView(mic, LinearLayout.LayoutParams(520, 520).apply { topMargin = 16; bottomMargin = 32; gravity = Gravity.CENTER_HORIZONTAL })
        root.addView(sos, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 170))
        root.addView(typedRow, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT).apply { topMargin = 24 })
        root.addView(setup, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT).apply { topMargin = 32 })
        setContentView(scroll)
        refreshLabels()
    }

    private fun refreshLabels() {
        mic.text = "🎤\n" + Strings.t(lang, "mic")
        status.text = Strings.t(lang, "hello", Store.userName(this))
        (window.decorView.findViewWithTag<Button>("sos")).text = "🚨 " + Strings.t(lang, "sos_btn")
        (window.decorView.findViewWithTag<Button>("setup")).text = Strings.t(lang, "setup")
        typed.hint = Strings.t(lang, "type_box")
    }

    // ---------- Voice loop ----------
    private fun say(text: String, after: (() -> Unit)? = null) {
        status.text = text
        speaker.speak(text, lang, after)
    }

    /** Short pause after the app finishes speaking so the mic does not record the tail of its own voice. */
    private fun listenSoon() { main.postDelayed({ listen() }, 450) }

    private fun listen() {
        if (busy) return
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            askPermissions(REQ_MIC_TAP); return
        }
        busy = true
        speaker.stop()
        status.text = Strings.t(lang, "listening"); heard.text = ""; diag.text = ""
        mic.alpha = 0.6f
        engine.listen(lang) { r ->
            busy = false; mic.alpha = 1f
            when (r) {
                is VoiceResult.Text -> { heard.text = "“${r.text}”"; diag.text = "via ${r.source}"; handle(r.text) }
                is VoiceResult.Fail -> onVoiceFail(r)
            }
        }
    }

    /** Tell the person (and, in small English text, the family member debugging) what actually went wrong. */
    private fun onVoiceFail(f: VoiceResult.Fail) {
        diag.text = "voice: ${f.reason}${if (f.detail.isNotBlank()) " – " + f.detail else ""}"
        if (awaitingSosConfirm) {                       // no answer to "Do you need an ambulance?"
            awaitingSosConfirm = false
            if (sosOnSilence) emergency() else say(Strings.t(lang, "ok_cancel"))
            return
        }
        when (f.reason) {
            VoiceFail.NO_PERMISSION -> askPermissions(REQ_MIC_TAP)
            VoiceFail.NO_SPEECH -> {
                if (pendingMed != null && retriesLeft > 0) { retriesLeft--; say(Strings.t(lang, "didnt_hear")) { listenSoon() } }
                else say(Strings.t(lang, "didnt_hear"))
            }
            else -> say(Strings.t(lang, "voice_down"))   // network / key / no recogniser -> point to the typing box
        }
    }

    /** Text typed in the box, or dictated into it with any keyboard's voice button (Wispr Flow keyboard, Gboard...). */
    private fun submitTyped() {
        val text = typed.text.toString().trim()
        if (text.isEmpty()) return
        typed.setText("")
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(typed.windowToken, 0)
        speaker.stop(); engine.cancel(); busy = false; mic.alpha = 1f
        heard.text = "“$text”"; diag.text = "via keyboard"
        handle(text)
    }

    // ---------- Decision pipeline (mirrored in ml/pipeline.py) ----------
    private fun handle(text: String) {
        if (awaitingSosConfirm) { awaitingSosConfirm = false; resolveSosConfirm(text); return }
        when (Sos.level(text, sosLex)) {
            Sos.IMMEDIATE -> { emergency(); return }     // explicit "help / ambulance": never waits for a model
            Sos.CONFIRM -> { confirmSos(); return }       // symptom words: ask first
        }
        val toks = Sos.tokens(text)
        if (pendingMed != null && yes.any { it in toks }) { act("MEDICINE_TAKEN"); return }
        val pred = classifier.predictWithScore(text)
        when {
            pred.intent == "EMERGENCY" -> confirmSos()
            pred.intent == "UNKNOWN" || (pred.confidence < llmBelow && LlmClient.enabled) -> askLlm(text, pred.intent)
            else -> act(pred.intent)
        }
    }

    private fun askLlm(text: String, fallbackIntent: String) {
        if (!LlmClient.enabled) { act(fallbackIntent); return }
        status.text = Strings.t(lang, "listening")
        val meds = Store.meds(this).joinToString("; ") { "${it.name} ${it.timeText}" + if (Store.isTaken(this, it)) " (taken)" else "" }
        LlmClient.ask(text, lang, meds.ifBlank { "none saved" }) { r ->
            when {
                r == null -> act(fallbackIntent)                         // offline / error: best offline guess, or "unknown"
                r.intent == "EMERGENCY" -> confirmSos()                  // LLM never triggers 112 on its own
                r.intent == "CHAT" || r.intent == "UNKNOWN" -> say(r.reply.ifBlank { Strings.t(lang, "unknown") })
                else -> act(r.intent)
            }
        }
    }

    /** "Do you need an ambulance?"  yes / unclear / silence -> SOS (fail-safe).  Only a clear "no" cancels. */
    private fun confirmSos() {
        awaitingSosConfirm = true
        say(Strings.t(lang, "confirm_sos")) { listenSoon() }
    }

    private fun resolveSosConfirm(answer: String) {
        val toks = Sos.tokens(answer)
        val symptomRepeated = Sos.level(answer, sosLex) != Sos.NONE      // "saans nahi aa rahi" contains "nahi" but is a YES
        val clearNo = !symptomRepeated && no.any { it in toks } && yes.none { it in toks }
        if (clearNo) say(Strings.t(lang, "ok_cancel")) else emergency()
    }

    private fun act(intent: String) {
        val now = Calendar.getInstance().let { it.get(Calendar.HOUR_OF_DAY) * 60 + it.get(Calendar.MINUTE) }
        when (intent) {
            "EMERGENCY" -> emergency()
            "MEDICINE_TAKEN" -> {
                val med = pendingMed ?: Store.dueNow(this, now)
                if (med == null) say(Strings.t(lang, "nothing"))
                else { Store.markTaken(this, med); pendingMed = null; say(Strings.t(lang, "taken", med.name)) }
            }
            "MEDICINE_NEXT" -> {
                val med = Store.nextUpcoming(this, now)
                if (med == null) say(Strings.t(lang, if (Store.meds(this).isEmpty()) "none" else "nothing"))
                else say(Strings.t(lang, "next", med.name, med.timeText))
            }
            "FIND_PHARMACY" -> say(Strings.t(lang, "pharm")) { openMaps("pharmacy near me") }
            "FIND_CLINIC" -> say(Strings.t(lang, "clinic")) { openMaps("clinic hospital near me") }
            "CALL_NURSE" -> callContact(Store.nursePhone(this), "nurse")
            "CALL_FAMILY" -> callContact(Store.familyPhone(this), "family")
            else -> say(Strings.t(lang, "unknown")) { }
        }
    }

    // ---------- Actions ----------
    private fun openMaps(query: String) {
        val uri = Uri.parse("geo:0,0?q=" + Uri.encode(query))
        startActivity(Intent(Intent.ACTION_VIEW, uri).setPackage("com.google.android.apps.maps").also {
            if (it.resolveActivity(packageManager) == null) it.setPackage(null)
        })
    }

    private fun callContact(number: String, key: String) {
        if (number.isBlank()) { say(Strings.t(lang, "nonum")); return }
        say(Strings.t(lang, key)) { dial(number) }
    }

    private fun dial(number: String) {
        val uri = Uri.parse("tel:$number")
        val canCall = ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED
        startActivity(Intent(if (canCall) Intent.ACTION_CALL else Intent.ACTION_DIAL, uri))
    }

    @SuppressLint("MissingPermission")
    private fun emergency() {
        speaker.stop(); engine.cancel(); busy = false; awaitingSosConfirm = false
        status.text = Strings.t(lang, "sos")
        // 1) alert family with live location by SMS
        val family = Store.familyPhone(this)
        if (family.isNotBlank() && ContextCompat.checkSelfPermission(this, Manifest.permission.SEND_SMS) == PackageManager.PERMISSION_GRANTED) {
            var link = ""
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED) {
                val lm = getSystemService(Context.LOCATION_SERVICE) as LocationManager
                val loc = listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER)
                    .mapNotNull { runCatching { lm.getLastKnownLocation(it) }.getOrNull() }
                    .maxByOrNull { it.time }
                if (loc != null) link = " https://maps.google.com/?q=${loc.latitude},${loc.longitude}"
            }
            val msg = "EMERGENCY! ${Store.userName(this).ifBlank { "Your family member" }} needs help. Called 112.$link"
            runCatching {
                val sms = if (Build.VERSION.SDK_INT >= 31) getSystemService(SmsManager::class.java) else @Suppress("DEPRECATION") SmsManager.getDefault()
                sms.sendMultipartTextMessage(family, null, sms.divideMessage(msg), null, null)
            }
        }
        // 2) speak reassurance, then call 112 (national emergency number; routes to ambulance too)
        speaker.speak(Strings.t(lang, "sos"), lang) { }
        dial("112")
    }

    private fun askPermissions(code: Int = 7) {
        val perms = mutableListOf(
            Manifest.permission.RECORD_AUDIO, Manifest.permission.CALL_PHONE,
            Manifest.permission.SEND_SMS, Manifest.permission.ACCESS_FINE_LOCATION
        )
        if (Build.VERSION.SDK_INT >= 33) perms += Manifest.permission.POST_NOTIFICATIONS
        val missing = perms.filter { ContextCompat.checkSelfPermission(this, it) != PackageManager.PERMISSION_GRANTED }
        if (missing.isNotEmpty()) ActivityCompat.requestPermissions(this, missing.toTypedArray(), code)
    }
}
