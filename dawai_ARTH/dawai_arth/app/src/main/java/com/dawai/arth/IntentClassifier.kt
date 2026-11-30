package com.dawai.arth

import android.content.Context
import org.json.JSONObject
import kotlin.math.exp

/**
 * On-device intent classifier. Loads assets/intent_model.json produced by ml/train_intent.py.
 * Feature extraction MUST stay identical to the Python version.
 */
class IntentClassifier(context: Context) {
    private val classes: List<String>
    private val logPrior: DoubleArray
    private val temp: Double
    private val table = HashMap<String, DoubleArray>()

    init {
        val txt = context.assets.open("intent_model.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
        val o = JSONObject(txt)
        classes = o.getJSONArray("classes").let { a -> List(a.length()) { a.getString(it) } }
        logPrior = o.getJSONArray("logPrior").let { a -> DoubleArray(a.length()) { a.getDouble(it) } }
        temp = o.optDouble("temp", 1.0)   // likelihood temperature (calibration), see ml/train_intent.py
        val f = o.getJSONObject("features")
        for (k in f.keys()) {
            val a = f.getJSONArray(k)
            table[k] = DoubleArray(a.length()) { a.getDouble(it) }
        }
    }

    private val splitter = Regex("[\\s.,!?;:।\"'()\\-]+")

    private fun feats(text: String): List<String> {
        val out = ArrayList<String>()
        for (w in text.lowercase().split(splitter)) {
            if (w.isEmpty()) continue
            out.add("w:$w")
            val p = "^$w$"
            for (i in 0 until p.length - 2) out.add("c:" + p.substring(i, i + 3))
        }
        return out
    }

    data class Prediction(val intent: String, val confidence: Double)

    fun predict(text: String): String = predictWithScore(text).intent

    /** UNKNOWN is returned when no feature is known or the best class has < 0.5 probability. */
    fun predictWithScore(text: String): Prediction {
        val acc = DoubleArray(logPrior.size)
        var n = 0
        for (f in feats(text)) {
            val row = table[f] ?: continue
            n++
            for (k in acc.indices) acc[k] += row[k]
        }
        if (n == 0) return Prediction("UNKNOWN", 0.0)
        val s = DoubleArray(acc.size) { logPrior[it] + acc[it] / temp }
        val m = s.max()
        val e = s.map { exp(it - m) }
        val sum = e.sum()
        val best = e.indices.maxByOrNull { e[it] }!!
        val p = e[best] / sum
        return if (p >= 0.5) Prediction(classes[best], p) else Prediction("UNKNOWN", p)
    }
}
