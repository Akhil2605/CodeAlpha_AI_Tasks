import json
import re
import os
import streamlit as st
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from google import genai

st.set_page_config(page_title="CodeAlpha - AI FAQ Chatbot", page_icon="🤖", layout="centered")

st.markdown("""
    <style>
    .chat-container {
        background-color: #f9fafb;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }
    .stButton>button {
        background-color: #2563eb;
        color: white;
        font-weight: bold;
        border-radius: 8px;
    }
    .stButton>button:hover { background-color: #1d4ed8; }
    </style>
""", unsafe_allow_html=True)

st.title("🤖 CodeAlpha: AI FAQ Chatbot")
st.markdown("Ask questions about CodeAlpha, internships, tasks, and submissions! Powered by NLP TF-IDF & Gemini AI.")

@st.cache_data
def load_faqs():
    json_path = os.path.join(os.path.dirname(__file__), "faqs.json")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

faqs = load_faqs()

def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    return text

faq_questions = [item["question"] for item in faqs]
preprocessed_faq_questions = [preprocess_text(q) for q in faq_questions]

vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(preprocessed_faq_questions)

st.sidebar.header("Chatbot Settings")
api_key_input = st.sidebar.text_input("Gemini API Key (Optional Fallback)", type="password", value=os.environ.get("GEMINI_API_KEY", ""))
matching_mode = st.sidebar.radio("Matching Engine", ["NLP Cosine Similarity (TF-IDF)", "Google Gemini AI Intelligent Match"])
similarity_threshold = st.sidebar.slider("Confidence Threshold (TF-IDF)", 0.0, 1.0, 0.2)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your CodeAlpha Assistant. Ask me anything about the internship, tasks, or guidelines!"}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if user_query := st.chat_input("Type your question here..."):
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response_text = ""
            
            if matching_mode == "NLP Cosine Similarity (TF-IDF)":
                processed_query = preprocess_text(user_query)
                query_vector = vectorizer.transform([processed_query])
                similarities = cosine_similarity(query_vector, tfidf_matrix).flatten()
                
                best_match_idx = np.argmax(similarities)
                best_score = similarities[best_match_idx]
                
                if best_score >= similarity_threshold:
                    matched_faq = faqs[best_match_idx]
                    response_text = f"**Answer:** {matched_faq['answer']}\n\n*(Matched FAQ: \"{matched_faq['question']}\" | Confidence: {best_score:.2f})*"
                else:
                    if api_key_input:
                        try:
                            client = genai.Client(api_key=api_key_input)
                            context = "\n".join([f"Q: {f['question']}\nA: {f['answer']}" for f in faqs])
                            prompt = f"""You are the official FAQ chatbot for CodeAlpha AI Internship.
Here is the FAQ knowledge base:
{context}

User Question: "{user_query}"

If the question relates to the knowledge base, answer it accurately based on the FAQ. If it's general or greetings, respond politely as the CodeAlpha assistant."""
                            res = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
                            response_text = f"**Answer (Gemini Intelligent Match):**\n\n{res.text.strip()}"
                        except Exception as e:
                            response_text = "I couldn't find an exact match in our FAQ database. Please check our official documentation or contact support at services@codealpha.tech."
                    else:
                        response_text = "I couldn't find a sufficiently matching question in our FAQ database. Please provide a Gemini API Key in the sidebar for AI fallback."
            else:
                if api_key_input:
                    try:
                        client = genai.Client(api_key=api_key_input)
                        context = "\n".join([f"Q: {f['question']}\nA: {f['answer']}" for f in faqs])
                        prompt = f"""You are the official FAQ chatbot for CodeAlpha AI Internship.
Here is the FAQ knowledge base:
{context}

User Question: "{user_query}"

Answer the user professionally and accurately based on the CodeAlpha guidelines and FAQs."""
                        res = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
                        response_text = res.text.strip()
                    except Exception as e:
                        response_text = f"Error connecting to Gemini API: {e}"
                else:
                    response_text = "Please provide a Gemini API key in the sidebar for AI intelligent matching."

            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})
