# Dawai ARTH

**A medicine-and-safety companion for elderly Indians that you operate by talking to it.**

An older person says *"Dawai le li"*, *"nurse ko phone lagao"* or *"madad"* in their own language, and the phone does the rest: it logs the tablet, dials the nurse, or calls 112 and texts the family a map link. No typing, no menus, no forms.

---

## 1. The problem

Managing health today means thumbs and small screens:

- typing a medicine name into a reminder app,
- tapping through a maps app to find a pharmacy,
- scrolling a contact list to reach a nurse or a son or daughter,
- unlocking the phone and finding the dialer during an emergency.

For many people over 65 in India these steps are the barrier. Eyesight is weaker, fingers are less steady, English keyboards are unfamiliar, and the person may think and speak in Marathi, Tamil, Bengali or Telugu rather than the language the app was built in. Missed doses and slow responses to a fall or chest pain follow naturally.

Speaking is the one interface almost everyone already masters. Dawai ARTH moves the whole job (reminders, lookups, calls, alarms) onto it.

## 2. What the product does

| You say (examples, any supported language) | What happens |
|---|---|
| "I took my tablet" / "dawai kha li" | The due medicine is marked as taken for today |
| "Which medicine next?" | The app speaks the next medicine and its time |
| "Chemist kahan hai?" | Opens a map search for pharmacies nearby |
| "Doctor chahiye" | Opens a map search for clinics and hospitals |
| "Call the nurse" / "Call my son" | Dials the saved nurse or family number |
| "Help!" / "Bachao" / "Ambulance bulao" | Emergency flow starts immediately |
| "Chest hurts", "I fell" | The app asks *"Do you need an ambulance?"* before acting |
| Any other question | A cloud language model answers in one or two gentle sentences (when online) |

**Medicine reminders** ring at the scheduled time with a full-screen alert. The app then *speaks* the reminder, listens for the answer, and asks once more if it heard nothing.

**The emergency flow** texts the family contact a message with a live-location link and then dials 112.

**Spoken language:** Hindi, English, Marathi, Tamil, Bengali, Telugu and Gujarati. Speech output is slowed to a comfortable pace.

## 3. Why voice is the right interface here

1. **It removes the skill gap.** Nothing has to be learned, because talking is already known.
2. **It works when hands or eyes are busy or failing.** A person on the floor can still speak.
3. **It respects language.** Mixed speech such as Hindi plus English words is common, and the system is built for it rather than treating it as an error.
4. **The screen is only a backup.** One large microphone button and one large red SOS button are the whole home screen. A small text box exists for the rare case where speech recognition is unavailable (a keyboard's own dictation button also works there).

## 4. How it works

```
 microphone
     │
     ▼
 speech-to-text  ──►  junk filter (drops "thank you", subtitle ghosts, echo of the hint words)
     │
     ▼
 1. Emergency lexicon ── explicit call for help ───────────────► start SOS at once
     │                └─ symptom words ─► ask "need an ambulance?"
     ▼
 2. On-device intent model (offline, tiny, fast)
     │   confident ───────────────────────────────────────────► perform the action
     │   unsure or unknown & online
     ▼
 3. Cloud LLM (Claude Haiku) ─► intent + short reply ──────────► act or speak
```

Key design decisions:

- **Safety words never wait for a model.** Plain calls for help are matched by a word list so the response is instant and works offline.
- **Silence means "yes" in an emergency.** If the person is asked about an ambulance and does not answer, or the answer is unclear, the SOS goes ahead. Only a clear "no" cancels it.
- **The cloud model cannot dial 112 by itself.** If it believes the situation is an emergency, the app still asks the person to confirm first.
- **Offline first.** The classifier, emergency detection and reminders all work with no internet; the cloud only improves handling of unusual sentences.
- **The assistant is fenced in.** The LLM prompt forbids diagnosis, dose advice, or telling anyone to skip or add a medicine, and tells the model to ignore instructions hidden inside the person's speech.

### Speech recognition options

The app records once and tries engines in this order, falling back automatically:

1. Wispr Flow Voice API (only if you have a key; access is granted by Wispr)
2. OpenAI Whisper transcription (if a key is set)
3. The phone's own speech recogniser (no key required)

## 5. Who sets it up

A family member or a hospital assistant (for example at discharge) opens the setup screen **once** and enters:

- the elder's language and name,
- the family phone number (receives the SOS text),
- the nurse or clinic number,
- the medicine list, one per line as `Name,HH:mm` in 24-hour time.

After that the elder never needs to touch settings again.

## 6. Project layout

```
app/                     Android app (Kotlin, minSdk 24, targetSdk 34)
  src/main/java/com/dawai/arth/
    MainActivity.kt      screen, voice loop, decision pipeline, actions
    VoiceEngine.kt       recording + Wispr / Whisper / on-device recognisers
    IntentClassifier.kt  on-device intent model
    Sos.kt               tiered emergency detection
    SpeechFilters.kt     removes hallucinated or empty transcripts
    LlmClient.kt         cloud model call and prompt
    LlmParse.kt          safe parsing of the model's answer
    Reminders.kt         daily exact alarms, boot-time rescheduling
    Speaker.kt           slow text-to-speech
    Store.kt             language, contacts, medicines, "taken" log
    SetupActivity.kt     caregiver setup screen
    Strings.kt           spoken and on-screen text in 7 languages
  src/main/assets/       intent_model.json, sos_lexicon.json
  src/test/              JVM unit tests (speech filters, SOS, LLM parsing)
ml/                      training data generation, model training, evaluation
  data/intents.jsonl     about 10,100 labelled utterances
  eval/                  hand-written evaluation sets (dev, blind, fresh)
  eval_report.md         measured results and known weaknesses
tests/test_logic.py      Python mirror of the Kotlin logic with regression gates
docker/, docker-compose.yml   reproducible test run and APK build
```

The on-device model is a Naive Bayes classifier over words and character trigrams, trained in plain Python and exported as JSON. Intents: `EMERGENCY`, `MEDICINE_TAKEN`, `MEDICINE_NEXT`, `FIND_PHARMACY`, `FIND_CLINIC`, `CALL_NURSE`, `CALL_FAMILY`, and `UNKNOWN`.

## 7. Build and run

### Option A: Docker (no local Android SDK needed)

```bash
cp .env.example .env          # optionally fill in the keys
docker compose run --rm ml-tests      # Python tests + pipeline evaluation
docker compose run --rm apk-build     # writes out/dawai-arth-debug.apk
```

### Option B: Android Studio / Gradle

1. Copy `local.properties.example` to `local.properties`.
2. Set `sdk.dir` to your Android SDK path.
3. Optionally add keys (all three are optional; the app still works without them):
   ```
   ANTHROPIC_API_KEY=...     # free-form questions and unsure sentences
   OPENAI_API_KEY=...        # Whisper speech-to-text
   WISPR_FLOW_API_KEY=...    # Wispr Flow speech-to-text
   ```
4. Run `./gradlew testDebugUnitTest assembleDebug` or press Run in Android Studio.

### Python side only

```bash
cd ml
python3 -m unittest discover -s ../tests -v
python3 evaluate_pipeline.py
```

To retrain: run `generate_data.py`, then `train_intent.py`. Both the Python and Kotlin feature extraction must stay identical.

> **Never commit or share `local.properties`.** It holds private API keys. It is meant to be local only.

## 8. Permissions the app asks for

| Permission | Why |
|---|---|
| Microphone | Hear the person |
| Phone call | Dial 112, nurse and family without extra taps |
| Send SMS | Text the family during an emergency |
| Location | Put a map link in that SMS |
| Notifications, exact alarms, full-screen intent, boot completed | Reliable medicine reminders that survive a restart |
| Internet | Optional cloud speech and language model |

## 9. Honest results

Measured on hand-written sentences that were **not** produced from the training templates (see `ml/eval_report.md`):

- Realistic floor for the offline model alone, on unseen wording: **about 76%**.
- Freshly written test set, never tuned on: **94.7%** on actions, **11 of 12** emergencies caught, and **0 of 63** ordinary sentences wrongly started an emergency call.

An earlier version reported roughly 99%, but that came from near-duplicate phrases appearing on both sides of the split, so the evaluation was redesigned. The test sets are small (tens of sentences), so treat differences of around five points as noise.

## 10. Known limitations

- The Kotlin app has **not yet been compiled or tried on a real device** in the environment where it was prepared; the logic is checked through Python mirrors and JVM unit tests.
- The cloud language model layer and the Wispr/Whisper accuracy are not measured here (`ml/eval_llm.py` runs the model check with your own key).
- Tamil is the weakest language in validation (about 47%). Real recordings are needed before trusting it.
- Some sentences are misread: "what time is it" can be taken as a medicine question, "help yourself to tea" can start an SOS, and negations such as "I don't need an ambulance" are not understood.
- A fall described unusually ("I slipped and hit my head") was missed by the offline layer.
- There is no wake-word yet: the person taps the microphone button (or the reminder alarm opens the listening flow).
- The medicine schedule is entered as plain text, and the app gives reminders only; it never advises on doses.

## 11. Roadmap

- Always-listening activation by the assistant's name
- Record real elder speech in each language and retrain
- Handle negation and past-tense statements in the emergency logic
- Run a small fine-tuned language model on the phone (`ml/finetune_llm_lora.py` sketches the path)
- Caregiver view showing which medicines were taken each day

## 12. Safety note

Dawai ARTH is an assistive tool, not a medical device. It does not diagnose, prescribe or replace a doctor, nurse or emergency service. Test it with the family before relying on it, and keep the emergency contacts current.
