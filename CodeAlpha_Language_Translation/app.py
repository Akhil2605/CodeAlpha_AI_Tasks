import streamlit as st
from google import genai
import os

st.set_page_config(page_title="CodeAlpha - AI Language Translation Tool", page_icon="🌐", layout="centered")

st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button {
        background-color: #4f46e5;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
    }
    .stButton>button:hover { background-color: #4338ca; }
    .translation-box {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid #e5e7eb;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🌐 CodeAlpha: AI Language Translation Tool")
st.markdown("Translate text between any languages seamlessly using Google Gemini AI.")

st.sidebar.header("Configuration")
api_key_input = st.sidebar.text_input("Gemini API Key", type="password", value=os.environ.get("GEMINI_API_KEY", ""))

languages = [
    "English", "Spanish", "French", "German", "Hindi", "Chinese (Mandarin)", 
    "Japanese", "Arabic", "Portuguese", "Russian", "Italian", "Korean", 
    "Dutch", "Turkish", "Bengali", "Telugu", "Tamil", "Marathi", "Urdu", "Vietnamese"
]

col1, col2 = st.columns(2)
with col1:
    source_lang = st.selectbox("Source Language", ["Auto-Detect"] + languages)
with col2:
    target_lang = st.selectbox("Target Language", languages, index=4)

text_to_translate = st.text_area("Enter text to translate:", placeholder="Type or paste your text here...", height=150)

if st.button("Translate Text", use_container_width=True):
    if not text_to_translate.strip():
        st.warning("Please enter some text to translate.")
    elif not api_key_input:
        st.error("Please provide a valid Gemini API Key in the sidebar.")
    else:
        with st.spinner("Translating with Gemini AI..."):
            try:
                client = genai.Client(api_key=api_key_input)
                
                prompt = f"""You are an expert professional translator.
Translate the following text accurately and naturally.
Source Language: {source_lang}
Target Language: {target_lang}

Text to translate:
\"\"\"
{text_to_translate}
\"\"\"

Provide ONLY the direct translation without any extra conversational filler, notes, or meta-commentary."""

                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                
                translated_text = response.text.strip()
                
                st.markdown("### Translated Result")
                st.markdown(f'<div class="translation-box"><h4>{translated_text}</h4></div>', unsafe_allow_html=True)
                st.success("Translation completed successfully!")
                
            except Exception as e:
                st.error(f"An error occurred during translation: {e}")

st.markdown("---")
st.markdown("<p style='text-align: center; color: gray;'>CodeAlpha AI Internship | Task 1: Language Translation Tool</p>", unsafe_allow_html=True)
