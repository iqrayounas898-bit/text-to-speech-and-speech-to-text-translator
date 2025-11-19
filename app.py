# app.py
import streamlit as st
from gtts import gTTS
import base64
import tempfile
import os
import wave
from vosk import Model, KaldiRecognizer
import json

st.set_page_config(page_title="Offline STT + TTS App", layout="wide")
st.title("🎤 Offline Speech-To-Text & Text-To-Speech App")

# ---------------- TEXT TO SPEECH ---------------------
def text_to_speech(text):
    tts = gTTS(text)
    fp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(fp.name)
    return fp.name

# ---------------- SPEECH TO TEXT ---------------------
@st.cache_resource
def load_vosk_model():
    return Model("model")   # Local model folder

def speech_to_text(audio_file):

    model = load_vosk_model()
    rec = KaldiRecognizer(model, 16000)

    # Convert uploaded file to WAV 16k if needed
    temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    os.system(f"ffmpeg -i {audio_file} -ar 16000 -ac 1 {temp_wav.name} -y -loglevel quiet")

    wf = wave.open(temp_wav.name, "rb")

    result_text = ""

    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            part = json.loads(rec.Result())["text"]
            result_text += part + " "

    final = json.loads(rec.FinalResult())["text"]
    result_text += final

    return result_text.strip()

# ================= UI TABS ======================
tab1, tab2 = st.tabs(["🎧 Text → Speech", "🎤 Speech → Text"])

# ================= TEXT TO SPEECH ===============
with tab1:
    st.header("🗣 Convert Text to Speech (Offline)")
    text = st.text_area("Enter text")

    if st.button("Generate Speech"):
        if text.strip():
            speech_file = text_to_speech(text)

            # Display audio
            audio_bytes = open(speech_file, "rb").read()
            st.audio(audio_bytes, format="audio/mp3")

            # Download link
            st.download_button("Download MP3", audio_bytes, "speech.mp3")
        else:
            st.warning("Enter some text first.")

# ================= SPEECH TO TEXT ===============
with tab2:
    st.header("🎤 Convert Audio to Text (Offline)")
    audio = st.file_uploader("Upload WAV / MP3", type=["wav", "mp3"])

    if audio:
        # Save temp file
        with tempfile.NamedTemporaryFile(delete=False) as f:
            f.write(audio.read())
            upload_path = f.name

        if st.button("Transcribe"):
            st.info("Processing...")
            text = speech_to_text(upload_path)
            st.success("Done!")
            st.text_area("Transcription", text, height=200)
