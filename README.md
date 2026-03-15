# 🌾 NutriVision AI — Streamlit Version

A Streamlit chatbot for personalized Indian diet recommendations powered by **OpenAI GPT-4o**.

## 🚀 Run Locally

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

### 3. Open browser
Streamlit opens automatically at `http://localhost:8501`

### 4. Enter your OpenAI API key in the sidebar
Get a key at: https://platform.openai.com/api-keys

---

## ☁️ Deploy to Streamlit Cloud (Free!)

1. Push this folder to a GitHub repo
2. Go to https://share.streamlit.io
3. Connect your GitHub repo
4. Set `app.py` as the main file
5. Add your OpenAI key as a **Secret**:
   - Key: `OPENAI_API_KEY`
   - Value: `sk-...`
6. Deploy!

---

## ✨ Features

- 💬 Conversational chat interface (Streamlit native chat)
- 📸 Selfie upload for facial analysis via sidebar
- ⚡ Quick-start chip buttons
- 📊 BMI Chart tab (Indian standards)
- 💡 Wellness Tips tab
- 🔄 New Consultation reset button
- 🤖 GPT-4o vision for selfie analysis

## 📁 Structure
```
nutrivision_streamlit/
├── app.py            # Main Streamlit app
├── requirements.txt
└── README.md
```

## ⚠️ Disclaimer
For guidance only. Consult a registered dietitian or doctor before major dietary changes.
