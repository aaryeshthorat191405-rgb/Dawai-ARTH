package com.dawai.arth

import android.graphics.Color
import android.os.Bundle
import android.text.InputType
import android.view.ViewGroup
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

/** One-time setup done by a family member (or hospital assistant at discharge). Language is set once here. */
class SetupActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val codes = Strings.languages.keys.toList()
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(32, 32, 32, 32) }

        fun label(t: String) = TextView(this).apply { text = t; textSize = 18f; setTextColor(Color.DKGRAY); setPadding(0, 24, 0, 4) }
        fun edit(hint: String, value: String, type: Int = InputType.TYPE_CLASS_TEXT, lines: Int = 1) = EditText(this).apply {
            this.hint = hint; setText(value); textSize = 20f; inputType = type
            if (lines > 1) { minLines = lines; inputType = type or InputType.TYPE_TEXT_FLAG_MULTI_LINE }
        }

        col.addView(TextView(this).apply { text = "Family / caregiver setup"; textSize = 28f; setTextColor(Color.BLACK) })

        col.addView(label("Language / भाषा"))
        val spin = Spinner(this)
        spin.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, Strings.languages.values.toList())
        spin.setSelection(codes.indexOf(Store.lang(this)).coerceAtLeast(0))
        col.addView(spin)

        col.addView(label("Elder's name"))
        val name = edit("e.g. Sharda ji", Store.userName(this)); col.addView(name)
        col.addView(label("Family phone (gets SOS SMS with location)"))
        val fam = edit("+91…", Store.familyPhone(this), InputType.TYPE_CLASS_PHONE); col.addView(fam)
        col.addView(label("Nurse / clinic phone"))
        val nurse = edit("+91…", Store.nursePhone(this), InputType.TYPE_CLASS_PHONE); col.addView(nurse)
        col.addView(label("Medicines — one per line:  Name,HH:mm  (24-hour)"))
        val meds = edit("Metformin,08:00", Store.medsText(this), lines = 5); col.addView(meds)

        col.addView(Button(this).apply {
            text = "SAVE"; textSize = 22f
            setOnClickListener {
                Store.save(this@SetupActivity, codes[spin.selectedItemPosition], name.text.toString().trim(),
                    fam.text.toString().trim(), nurse.text.toString().trim(), meds.text.toString().trim())
                Reminders.scheduleAll(this@SetupActivity)
                finish()
            }
        }, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = 32 })

        setContentView(ScrollView(this).apply { addView(col) })
    }
}
