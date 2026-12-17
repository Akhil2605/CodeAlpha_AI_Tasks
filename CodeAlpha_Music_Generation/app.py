import streamlit as st
import mido
import os
import random
from google import genai

st.set_page_config(page_title="CodeAlpha - AI Music Generator", page_icon="🎵", layout="centered")

st.markdown("""
    <style>
    .main { background-color: #fdfbf7; }
    .stButton>button {
        background-color: #d97706;
        color: white;
        font-weight: bold;
        border-radius: 8px;
    }
    .stButton>button:hover { background-color: #b45309; }
    </style>
""", unsafe_allow_html=True)

st.title("🎵 CodeAlpha: AI Music Generation & Synthesis")
st.markdown("Generate musical sequences using algorithmic rule models & Google Gemini AI, save as MIDI, and play/download them!")

st.sidebar.header("Music Generation Parameters")
genre = st.sidebar.selectbox("Musical Style / Genre", ["Classical Melody", "Jazz Swing", "Ambient Chords", "Upbeat Pop", "Lo-Fi Beats"])
key_signature = st.sidebar.selectbox("Key / Scale", ["C Major", "A Minor", "G Major", "E Minor", "D Major"])
tempo = st.sidebar.slider("Tempo (BPM)", 60, 180, 120)
num_notes = st.sidebar.slider("Number of Notes", 16, 128, 64)

api_key_input = st.sidebar.text_input("Gemini API Key (Optional AI Enhancement)", type="password", value=os.environ.get("GEMINI_API_KEY", ""))

scales = {
    "C Major": [60, 62, 64, 65, 67, 69, 71, 72, 74, 76],
    "A Minor": [57, 59, 60, 62, 64, 65, 67, 69, 71, 72],
    "G Major": [55, 57, 59, 60, 62, 64, 65, 67, 69, 71],
    "E Minor": [52, 54, 55, 57, 59, 60, 62, 64, 65, 67],
    "D Major": [62, 64, 66, 67, 69, 71, 73, 74, 76, 78]
}

def generate_midi_file(filename, notes_seq, bpm):
    mid = mido.MidiFile()
    track = mido.MidiTrack()
    mid.tracks.append(track)
    
    tempo_microseconds = mido.bpm2tempo(bpm)
    track.append(mido.MetaMessage('set_tempo', tempo=tempo_microseconds, time=0))
    track.append(mido.Message('program_change', program=0, time=0))
    
    note_duration = 240
    
    for note in notes_seq:
        track.append(mido.Message('note_on', note=int(note), velocity=75, time=0))
        track.append(mido.Message('note_off', note=int(note), velocity=75, time=note_duration))
        
    mid.save(filename)

if st.button("Generate Music Sequence", use_container_width=True):
    with st.spinner("Composing music with AI & algorithmic patterns..."):
        scale_notes = scales.get(key_signature, scales["C Major"])
        
        generated_notes = []
        if api_key_input and genre in ["Classical Melody", "Jazz Swing"]:
            try:
                client = genai.Client(api_key=api_key_input)
                prompt = f"""You are an expert AI music composer. Generate a sequence of {num_notes} MIDI note numbers for a {genre} piece in the key of {key_signature}.
Available notes in this scale/key are: {scale_notes}.
Return ONLY a comma-separated list of integer MIDI note numbers (e.g. 60, 62, 64, 67...), with no other text."""
                res = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
                raw_text = res.text.strip()
                import re
                nums = re.findall(r'\d+', raw_text)
                generated_notes = [int(n) for n in nums if 30 <= int(n) <= 100]
            except Exception as e:
                st.warning(f"Gemini API fallback to algorithmic generator: {e}")
        
        if len(generated_notes) < 10:
            current = random.choice(scale_notes)
            for _ in range(num_notes):
                generated_notes.append(current)
                idx = scale_notes.index(current) if current in scale_notes else 0
                step = random.choice([-2, -1, 1, 2])
                new_idx = max(0, min(len(scale_notes) - 1, idx + step))
                current = scale_notes[new_idx]

        os.makedirs("output", exist_ok=True)
        midi_filename = "output/generated_composition.mid"
        generate_midi_file(midi_filename, generated_notes, tempo)
        
        st.success("Music successfully generated and compiled to MIDI!")
        
        st.markdown("### Composition Details")
        st.write(f"- **Genre:** {genre}")
        st.write(f"- **Key/Scale:** {key_signature}")
        st.write(f"- **Tempo:** {tempo} BPM")
        st.write(f"- **Total Notes Generated:** {len(generated_notes)}")
        
        st.code(", ".join(map(str, generated_notes[:32])) + ("..." if len(generated_notes) > 32 else ""))
        
        with open(midi_filename, "rb") as f:
            st.download_button(
                label="📥 Download Generated MIDI File (.mid)",
                data=f,
                file_name="codealpha_ai_music.mid",
                mime="audio/midi",
                use_container_width=True
            )

st.markdown("---")
st.markdown("<p style='text-align: center; color: gray;'>CodeAlpha AI Internship | Task 3: Music Generation with AI</p>", unsafe_allow_html=True)
