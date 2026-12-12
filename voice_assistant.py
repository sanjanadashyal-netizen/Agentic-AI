from pathlib import Path
from tempfile import NamedTemporaryFile

import anthropic
from gtts import gTTS
import pyttsx3                      # text -> speech (works offline)
from playsound3 import playsound
import sounddevice as sd            # records from the microphone
import speech_recognition as sr     # speech -> text
from dotenv import load_dotenv

load_dotenv()  # reads ANTHROPIC_API_KEY from the .env file

MODEL = "claude-haiku-5-5"   # fast replies matter for voice
LISTEN_SECONDS = 5           # how long to record each time
SAMPLE_RATE = 16000          # 16,000 sound samples per second
LANGUAGES = {
    "1": {
        "name": "English",
        "speech_code": "en-IN",
        "tts_code": "en",
        "script": "Latin script",
        "exit_phrases": ("bye", "stop", "exit"),
        "messages": {
            "greeting": "Hello! I am Jarvis. How can I help you?",
            "not_understood": "Sorry, I did not catch that. Please try again.",
            "speech_service_error": "I cannot reach the speech service. Please check the internet.",
            "assistant_error": "Sorry, I could not reach my brain. Please try again.",
            "goodbye": "Goodbye! All the best for your studies.",
            "form_greeting": "Hello! I am Jarvis. Tell me which file to register students from.",
            "starting_registration": "Starting registration for {count} students. Please watch the browser.",
        },
    },
    "2": {
        "name": "Kannada",
        "speech_code": "kn-IN",
        "tts_code": "kn",
        "script": "Kannada script",
        "exit_phrases": ("ನಿಲ್ಲಿಸು", "ನಿಲ್ಲಿಸಿ", "ವಿದಾಯ"),
        "messages": {
            "greeting": "ನಮಸ್ಕಾರ! ನಾನು ಜಾರ್ವಿಸ್. ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಲಿ?",
            "not_understood": "ಕ್ಷಮಿಸಿ, ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
            "speech_service_error": "ಭಾಷಣ ಗುರುತಿಸುವ ಸೇವೆಯನ್ನು ಸಂಪರ್ಕಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಇಂಟರ್ನೆಟ್ ಪರಿಶೀಲಿಸಿ.",
            "assistant_error": "ಕ್ಷಮಿಸಿ, ಈಗ ಉತ್ತರಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
            "goodbye": "ವಿದಾಯ! ನಿಮ್ಮ ಓದಿಗೆ ಶುಭಾಶಯಗಳು.",
            "form_greeting": "ನಮಸ್ಕಾರ! ಯಾವ ಫೈಲ್‌ನಲ್ಲಿರುವ ವಿದ್ಯಾರ್ಥಿಗಳನ್ನು ನೋಂದಾಯಿಸಬೇಕು ಎಂದು ಹೇಳಿ.",
            "starting_registration": "{count} ವಿದ್ಯಾರ್ಥಿಗಳ ನೋಂದಣಿಯನ್ನು ಪ್ರಾರಂಭಿಸುತ್ತಿದ್ದೇನೆ. ದಯವಿಟ್ಟು ಬ್ರೌಸರ್ ನೋಡಿ.",
        },
    },
    "3": {
        "name": "Hindi",
        "speech_code": "hi-IN",
        "tts_code": "hi",
        "script": "Devanagari script",
        "exit_phrases": ("रुको", "बंद करो", "अलविदा"),
        "messages": {
            "greeting": "नमस्ते! मैं जार्विस हूँ। मैं आपकी कैसे मदद कर सकता हूँ?",
            "not_understood": "क्षमा करें, मैं समझ नहीं पाया। कृपया फिर से बोलें।",
            "speech_service_error": "मैं वाक् पहचान सेवा से संपर्क नहीं कर पा रहा हूँ। कृपया इंटरनेट जाँचें।",
            "assistant_error": "क्षमा करें, अभी उत्तर नहीं मिल पाया। कृपया फिर से कोशिश करें।",
            "goodbye": "अलविदा! आपकी पढ़ाई के लिए शुभकामनाएँ।",
            "form_greeting": "नमस्ते! बताइए कि किस फ़ाइल के विद्यार्थियों का पंजीकरण करना है।",
            "starting_registration": "{count} विद्यार्थियों का पंजीकरण शुरू कर रहा हूँ। कृपया ब्राउज़र देखें।",
        },
    },
    "4": {
        "name": "Tamil",
        "speech_code": "ta-IN",
        "tts_code": "ta",
        "script": "Tamil script",
        "exit_phrases": ("நிறுத்து", "நிறுத்துங்கள்", "பிரியாவிடை"),
        "messages": {
            "greeting": "வணக்கம்! நான் ஜார்விஸ். உங்களுக்கு எப்படி உதவலாம்?",
            "not_understood": "மன்னிக்கவும், எனக்கு புரியவில்லை. மீண்டும் பேசுங்கள்.",
            "speech_service_error": "பேச்சு அறிதல் சேவையை அணுக முடியவில்லை. இணைய இணைப்பைச் சரிபார்க்கவும்.",
            "assistant_error": "மன்னிக்கவும், இப்போது பதிலளிக்க முடியவில்லை. மீண்டும் முயற்சிக்கவும்.",
            "goodbye": "பிரியாவிடை! உங்கள் படிப்புக்கு வாழ்த்துகள்.",
            "form_greeting": "வணக்கம்! எந்தக் கோப்பில் உள்ள மாணவர்களைப் பதிவு செய்ய வேண்டும் என்று சொல்லுங்கள்.",
            "starting_registration": "{count} மாணவர்களின் பதிவைத் தொடங்குகிறேன். உலாவியைப் பாருங்கள்.",
        },
    },
}

client = anthropic.Anthropic()
recognizer = sr.Recognizer()

def choose_language():
    print("Choose a language / ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ / भाषा चुनें / மொழியைத் தேர்ந்தெடுக்கவும்:")
    print("1. English")
    print("2. Kannada (ಕನ್ನಡ)")
    print("3. Hindi (हिन्दी)")
    print("4. Tamil (தமிழ்)")
    while True:
        choice = input("Enter 1, 2, 3, or 4: ").strip()
        if choice in LANGUAGES:
            return LANGUAGES[choice]
        print("Please enter 1, 2, 3, or 4.")

# ---------- EARS: microphone -> text ----------
def find_tts_voice(language):
    engine = pyttsx3.init()
    language_code = language["speech_code"].split("-")[0].lower()
    language_name = language["name"].lower()
    try:
        for voice in engine.getProperty("voices"):
            metadata = " ".join(
                [str(voice.name), str(voice.id)]
                + [str(code) for code in voice.languages]
            ).lower()
            voice_codes = [
                str(code).lower().lstrip("b'\"").split("-")[0]
                for code in voice.languages
            ]
            if language_code in voice_codes or language_name in metadata:
                return voice.id
        return None
    finally:
        engine.stop()


def listen(language_code):
    input("\n🎤 Press Enter and speak...")
    print(f"   Listening for {LISTEN_SECONDS} seconds...")
    audio = sd.rec(int(LISTEN_SECONDS * SAMPLE_RATE), samplerate=SAMPLE_RATE,
                   channels=1, dtype="int16")
    sd.wait()  # wait until recording is finished

    # Wrap the raw sound in the format SpeechRecognition understands
    audio_data = sr.AudioData(audio.tobytes(), SAMPLE_RATE, 2)
    try:
        # Free Google speech service: the audio is sent to Google to turn into text
        return recognizer.recognize_google(audio_data, language=language_code)
    except sr.UnknownValueError:
        return None  # could not understand


# ---------- BRAIN: text -> answer ----------
def think(conversation, language):
    system_prompt = (
        "You are Jarvis, a friendly voice assistant for engineering students. "
        f"Reply only in {language['name']} using {language['script']}. "
        "Your answer will be read aloud, so use 1-3 short sentences, "
        "with no bullet points, markdown, emojis, or code."
    )
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=system_prompt,
        messages=conversation,
        output_config={"effort": "low"},
    )
    if response.stop_reason == "refusal":
        return "Sorry, I can't help with that."
    return "".join(block.text for block in response.content if block.type == "text")


# ---------- MOUTH: text -> speech ----------
def speak(text, voice_id=None, tts_code="en"):
    print(f"🤖 Jarvis: {text}")
    if tts_code in ("kn", "hi", "ta"):
        with NamedTemporaryFile(suffix=".mp3", delete=False) as audio_file:
            audio_path = Path(audio_file.name)
        try:
            gTTS(text=text, lang=tts_code).save(str(audio_path))
            playsound(str(audio_path))
        finally:
            audio_path.unlink(missing_ok=True)
        return

    engine = pyttsx3.init()          # a fresh engine each time avoids a Windows freeze
    engine.setProperty("rate", 175)  # speaking speed
    if voice_id:
        engine.setProperty("voice", voice_id)
    engine.say(text)
    engine.runAndWait()
    engine.stop()


def main():
    print("=== Voice Assistant (Jarvis) ===")
    language = choose_language()
    voice_id = find_tts_voice(language) if language["tts_code"] == "en" else None
    if language["tts_code"] in ("kn", "hi", "ta"):
        print("Kannada, Hindi, and Tamil speech use Google TTS. Replies are sent to Google for audio.")
    elif voice_id is None:
        print(
            f"No {language['name']} Windows speech voice is installed. "
            "Replies will use the default voice; install a matching Windows voice "
            "for better pronunciation."
        )
    print(f"Using {language['name']}. Say the equivalent of 'bye' or 'stop' to finish.")
    conversation = []  # memory, so you can ask follow-up questions
    speak(language["messages"]["greeting"], voice_id, language["tts_code"])

    while True:
        try:
            text = listen(language["speech_code"])
        except sr.RequestError:
            speak(language["messages"]["speech_service_error"], voice_id, language["tts_code"])
            continue
        except sd.PortAudioError:
            print("No microphone found. Plug one in and try again.")
            break

        if not text:
            speak(language["messages"]["not_understood"], voice_id, language["tts_code"])
            continue
        print(f"🧑 You said: {text}")

        if any(phrase in text.casefold() for phrase in language["exit_phrases"]):
            speak(language["messages"]["goodbye"], voice_id, language["tts_code"])
            break

        conversation.append({"role": "user", "content": text})
        try:
            reply = think(conversation, language)
        except anthropic.AuthenticationError:
            print("Invalid API key. Check ANTHROPIC_API_KEY in your .env file.")
            break
        except (anthropic.APIStatusError, anthropic.APIConnectionError):
            conversation.pop()  # forget the question that failed
            speak(language["messages"]["assistant_error"], voice_id, language["tts_code"])
            continue

        conversation.append({"role": "assistant", "content": reply})
        speak(reply, voice_id, language["tts_code"])


if __name__ == "__main__":
    main()
