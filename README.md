# 📬 AI-Powered Communication Assistant

An AI-based support email management system that filters emails, extracts key info, prioritizes urgent ones, and drafts empathetic replies using NLP. Built with **Streamlit + SQLite + OpenAI/HuggingFace models**.

## 🚀 Features
- Upload CSV of support emails (sender, subject, body, date).
- Auto-filter by **status, priority, sentiment**.
- Detects **urgent emails** (priority queue).
- Generates **AI draft replies** with knowledge base.
- Displays **email stats & analytics** (total, pending, urgent, sentiment).
- Option to **clear/reset database**.
- Clean **Streamlit dashboard**.

## 🏗️ Tech Stack
- **Frontend/UI**: Streamlit  
- **Backend**: Python  
- **Database**: SQLite  
- **AI/NLP**: OpenAI API / Hugging Face models  

## ⚙️ Setup
```bash
git clone https://github.com/Piyush-000/AI-Communication-Assistant.git
cd AI-Communication-Assistant
pip install -r requirements.txt
streamlit run app.py
