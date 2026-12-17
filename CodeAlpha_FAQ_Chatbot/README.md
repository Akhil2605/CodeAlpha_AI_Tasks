# CodeAlpha Task 2: Chatbot for FAQs

An intelligent FAQ chatbot built with **Streamlit**, featuring **NLP preprocessing**, **TF-IDF & Cosine Similarity** matching, and optional **Google Gemini AI** semantic fallback.

## Features
- **FAQ Knowledge Base**: JSON-backed structured FAQ database covering CodeAlpha internships, perks, tasks, and submissions.
- **NLP Text Preprocessing**: Cleans and tokenizes input text (lowercase, punctuation removal).
- **Cosine Similarity Matching**: Computes TF-IDF vector similarity to retrieve the best matching FAQ response with confidence scoring.
- **Gemini AI Integration**: Seamless fallback to Google Gemini AI for conversational intelligence and complex queries.
- **Interactive Chat UI**: Modern chat interface with persistent session history.

## Setup & Installation

1. Navigate to this folder:
   ```bash
   cd CodeAlpha_FAQ_Chatbot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   streamlit run app.py
   ```
