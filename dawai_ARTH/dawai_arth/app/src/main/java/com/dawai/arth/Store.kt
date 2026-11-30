package com.dawai.arth

import android.content.Context
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

data class Med(val name: String, val hour: Int, val minute: Int) {
    val timeText get() = "%02d:%02d".format(hour, minute)
}

/** Tiny SharedPreferences store: language, phone numbers, medicine list, taken log. */
object Store {
    private fun sp(c: Context) = c.getSharedPreferences("arth", Context.MODE_PRIVATE)
    private fun today() = SimpleDateFormat("yyyyMMdd", Locale.US).format(Date())

    fun configured(c: Context) = sp(c).contains("lang")
    fun lang(c: Context) = sp(c).getString("lang", "hi")!!
    fun familyPhone(c: Context) = sp(c).getString("family", "")!!
    fun nursePhone(c: Context) = sp(c).getString("nurse", "")!!
    fun userName(c: Context) = sp(c).getString("name", "")!!

    fun save(c: Context, lang: String, name: String, family: String, nurse: String, medsText: String) {
        sp(c).edit().putString("lang", lang).putString("name", name)
            .putString("family", family).putString("nurse", nurse)
            .putString("meds", medsText).apply()
    }

    /** One medicine per line:  Name,HH:mm */
    fun medsText(c: Context) = sp(c).getString("meds", "Metformin,08:00\nAmlodipine,13:00\nAtorvastatin,21:00")!!

    fun meds(c: Context): List<Med> = medsText(c).lines().mapNotNull { line ->
        val p = line.split(",")
        if (p.size < 2) return@mapNotNull null
        val t = p[1].trim().split(":")
        val h = t.getOrNull(0)?.toIntOrNull() ?: return@mapNotNull null
        val m = t.getOrNull(1)?.toIntOrNull() ?: 0
        Med(p[0].trim(), h.coerceIn(0, 23), m.coerceIn(0, 59))
    }.sortedWith(compareBy({ it.hour }, { it.minute }))

    fun markTaken(c: Context, med: Med) = sp(c).edit().putBoolean("t_${med.name}_${today()}", true).apply()
    fun isTaken(c: Context, med: Med) = sp(c).getBoolean("t_${med.name}_${today()}", false)

    /** Medicine whose time has passed (or is within 60 min) and is not yet taken: the one to confirm. */
    fun dueNow(c: Context, nowMin: Int): Med? =
        meds(c).filter { !isTaken(c, it) && it.hour * 60 + it.minute <= nowMin + 60 }
            .maxByOrNull { it.hour * 60 + it.minute }

    fun nextUpcoming(c: Context, nowMin: Int): Med? =
        meds(c).firstOrNull { !isTaken(c, it) && it.hour * 60 + it.minute >= nowMin }
            ?: meds(c).firstOrNull { !isTaken(c, it) }
}
