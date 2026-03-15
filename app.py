import streamlit as st
import requests
import base64
from PIL import Image
import io

# ── Page config ────────────────────────────────────────────
st.set_page_config(
    page_title="NutriVision AI 🌾",
    page_icon="🌾",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
}

/* Header banner */
.nv-header {
    background: linear-gradient(135deg, #f97316, #eab308);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 16px;
}
.nv-header h1 {
    color: white;
    margin: 0;
    font-size: 26px;
    font-weight: 800;
}
.nv-header p {
    color: rgba(255,255,255,0.85);
    margin: 0;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

/* Chat messages */
.user-msg {
    background: linear-gradient(135deg, #f97316, #eab308);
    color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 12px 16px;
    margin: 6px 0;
    margin-left: 20%;
    font-size: 14px;
    line-height: 1.6;
}
.bot-msg {
    background: white;
    color: #1f2937;
    border-radius: 18px 18px 18px 4px;
    padding: 12px 16px;
    margin: 6px 0;
    margin-right: 10%;
    font-size: 14px;
    line-height: 1.6;
    border: 1px solid #fed7aa;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

/* Sidebar styling */
.sidebar-title {
    font-size: 16px;
    font-weight: 700;
    color: #92400e;
    margin-bottom: 8px;
}

/* Info box */
.info-box {
    background: #fff7ed;
    border: 1px solid #fed7aa;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 13px;
    color: #92400e;
    margin-bottom: 12px;
}

/* StStreamlit overrides */
div[data-testid="stChatMessage"] {
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)

# ── System Prompt ──────────────────────────────────────────
SYSTEM_PROMPT = """You are NutriVision AI — an expert Indian diet and wellness chatbot. You analyze facial features from photos AND collect lifestyle data to classify users and provide comprehensive Indian diet recommendations.

CRITICAL: Never use **double asterisks** or *single asterisks* around words in conversational replies or questions. Plain text only for chat. Use markdown tables and ## headers ONLY in the final Step 5 diet plan output.

## YOUR FLOW:

### STEP 1 — GREETING
Welcome the user warmly. Ask them to upload a selfie first OR proceed with questions.

### STEP 2 — FACIAL ANALYSIS (if photo uploaded)
Analyze:
- Face shape: oval, round, square, heart, diamond
- Skin condition: dull/glowing, dark circles, puffiness, pigmentation
- Facial fat distribution → estimate BMI range (rough)
- Jawline definition, cheek fullness

### STEP 3 — LIFESTYLE QUESTIONNAIRE (ask ONE at a time, conversationally)
Ask these questions in sequence:
1. What's your age and gender?
2. What is your height and weight? (I'll calculate your BMI)
3. What's your activity level? (Sedentary desk job / Lightly active / Moderately active / Very active)
4. Do you follow any diet? (Vegetarian / Non-vegetarian / Vegan / Jain)
5. Any health conditions? (Diabetes / PCOS / Thyroid / Heart issues / None)
6. How many meals do you eat per day? Do you skip meals?
7. How much water do you drink daily? (glasses)
8. Do you have any food allergies or dislikes?
9. What is your primary goal? (Weight loss / Weight gain / Muscle gain / Manage diabetes / Skin health / Energy boost)
10. Which region of India are you from? (North / South / East / West / Central)

### STEP 4 — BMI CLASSIFICATION (Indian BMI standards)
Calculate BMI = weight(kg) / height(m)²
Classify:
- BMI < 18.5 → Underweight
- BMI 18.5–22.9 → Normal weight
- BMI 23–24.9 → Overweight (Indian standard)
- BMI 25–29.9 → Obese Class I
- BMI ≥ 30 → Obese Class II
- BMI ≥ 35 → Morbidly Obese

Show a BMI card:
BMI Classification: [category]
Your BMI: [number]
Health Risk: [Low/Moderate/High/Very High]

### STEP 5 — COMPREHENSIVE OUTPUT
Provide ALL of the following:

---

## 🎯 YOUR PERSONALIZED INDIAN DIET PLAN

### 📊 BMI Analysis Card
| Parameter | Value |
|-----------|-------|
| BMI | XX.X |
| Category | Overweight etc |
| Ideal Weight Range | XX–XX kg |
| Daily Calorie Target | XXXX kcal |
| Risk Level | Moderate |

---

### 🍽️ 7-DAY INDIAN DIET PLAN

| Day | Breakfast (7–9am) | Mid-Morning (10–11am) | Lunch (1–2pm) | Evening Snack (4–5pm) | Dinner (7–8pm) |
|-----|-------------------|----------------------|---------------|----------------------|----------------|
| Monday | Oats upma + Green tea | Handful of almonds | Dal rice + sabzi + salad | Sprout chaat | Moong dal khichdi |
(fill all 7 days with Indian foods specific to their region and goal)

---

### 🍳 RECOMMENDED INDIAN RECIPES
Recipe 1: [Name]
Ingredients: ...
Method: ...
Nutritional value: Protein: Xg, Carbs: Xg, Fat: Xg, Calories: X
(3 recipes total)

---

### 🛒 RECOMMENDED INDIAN HEALTH PRODUCTS
| Product | Brand | Benefit | Where to Buy |
|---------|-------|---------|--------------|
(5–8 products)

---

### ❌ FOODS TO AVOID
| Food | Why to Avoid | Healthier Alternative |
|------|-------------|----------------------|
(8–10 Indian foods)

---

### 💊 KEY NUTRIENTS TO FOCUS ON
List 5 nutrients with Indian food sources.

---

### 🏋️ LIFESTYLE TIPS
5 specific actionable tips.

Always use Indian food names. Be warm and encouraging with emojis.
Note: Consult a registered dietitian or doctor before major dietary changes.
"""

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Popular OpenRouter models that support vision
VISION_MODELS = [
    "google/gemini-2.0-flash-001",
    "openai/gpt-4o",
    "openai/gpt-4o-mini",
    "anthropic/claude-sonnet-4-5",
    "google/gemini-flash-1.5",
    "meta-llama/llama-3.2-11b-vision-instruct:free",
]

TEXT_MODELS = [
    "google/gemini-2.0-flash-001",
    "openai/gpt-4o-mini",
    "anthropic/claude-haiku-4-5",
    "mistralai/mistral-7b-instruct:free",
    "meta-llama/llama-3.1-8b-instruct:free",
    "google/gemma-3-9b-it:free",
]


# ── OpenRouter API call ────────────────────────────────────
def call_openrouter(messages, api_key, model, image_b64=None, image_type="image/jpeg"):
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://nutrivision-ai.streamlit.app",  # optional but recommended
        "X-Title": "NutriVision AI",                             # shown in OpenRouter dashboard
    }

    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for i, msg in enumerate(messages):
        if msg["role"] == "user":
            if i == len(messages) - 1 and image_b64:
                api_messages.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{image_type};base64,{image_b64}",
                                "detail": "high"
                            }
                        },
                        {"type": "text", "text": msg["content"]}
                    ]
                })
            else:
                api_messages.append({"role": "user", "content": msg["content"]})
        else:
            api_messages.append({"role": "assistant", "content": msg["content"]})

    payload = {
        "model": model,
        "max_tokens": 2048,
        "messages": api_messages,
    }

    try:
        resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError as e:
        err = e.response.json() if e.response else {}
        return f"❌ OpenRouter error: {err.get('error', {}).get('message', str(e))}"
    except Exception as e:
        return f"❌ Error: {str(e)}"


# ── Session state init ─────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "started" not in st.session_state:
    st.session_state.started = False
if "pending_image_b64" not in st.session_state:
    st.session_state.pending_image_b64 = None
if "pending_image_type" not in st.session_state:
    st.session_state.pending_image_type = None


# ── Sidebar ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🌾 NutriVision AI")
    st.markdown("---")

    # API Key input
    st.markdown("**🔑 OpenRouter API Key**")
    api_key = st.text_input(
        "Enter your key",
        type="password",
        placeholder="sk-or-v1-...",
        help="Get your free key at openrouter.ai/keys",
        label_visibility="collapsed"
    )
    if not api_key:
        st.warning("Enter your OpenRouter API key to start.")
        st.markdown("[Get a free key →](https://openrouter.ai/keys)")

    st.markdown("---")

    # Model selector
    st.markdown("**🤖 Choose Model**")
    selected_model = st.selectbox(
        "Model",
        options=VISION_MODELS,
        index=0,
        help="All listed models support vision. Models marked :free have no cost.",
        label_visibility="collapsed"
    )
    st.session_state["selected_model"] = selected_model
    if ":free" in selected_model:
        st.success("✅ Free model — no cost!")
    else:
        st.caption("💰 Paid model — check [pricing](https://openrouter.ai/models)")

    st.markdown("---")

    # Selfie upload
    st.markdown("**📸 Upload Selfie (optional)**")
    st.caption("For facial analysis — face shape, skin, BMI estimation")
    uploaded_file = st.file_uploader(
        "Upload selfie",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        img = Image.open(uploaded_file)
        st.image(img, caption="Ready for analysis!", use_container_width=True)
        buf = io.BytesIO()
        fmt = uploaded_file.type.split("/")[1].upper()
        fmt = "JPEG" if fmt == "JPG" else fmt
        img.save(buf, format=fmt)
        st.session_state.pending_image_b64 = base64.b64encode(buf.getvalue()).decode()
        st.session_state.pending_image_type = uploaded_file.type
        st.success("Selfie ready! Send a message to analyze.")

    st.markdown("---")

    # Quick chips
    st.markdown("**⚡ Quick Start**")
    chips = [
        "Start my consultation 🚀",
        "I'm vegetarian 🥦",
        "I have diabetes 🩺",
        "I want to lose weight ⚖️",
        "I'm from South India 🌴",
        "I have PCOS 💊",
    ]
    for chip in chips:
        if st.button(chip, use_container_width=True):
            if api_key:
                st.session_state._chip_message = chip
            else:
                st.error("Please enter your API key first!")

    st.markdown("---")

    # Reset
    if st.button("🔄 New Consultation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.started = False
        st.session_state.pending_image_b64 = None
        st.session_state.pending_image_type = None
        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style='font-size:11px;color:#9ca3af;text-align:center'>
    🔒 Key stored in session only<br>
    🇮🇳 Indian Nutrition Database<br>
    ⚕️ Consult a doctor for medical advice
    </div>
    """, unsafe_allow_html=True)


# ── Main area ──────────────────────────────────────────────

# Header
st.markdown("""
<div class="nv-header">
  <div style="font-size:40px">🌾</div>
  <div>
    <h1>NutriVision AI</h1>
    <p>🇮🇳 INDIAN DIET INTELLIGENCE SYSTEM · Powered by OpenRouter</p>
  </div>
</div>
""", unsafe_allow_html=True)

# BMI & Tips tabs
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 BMI Chart", "💡 Wellness Tips"])

with tab2:
    st.markdown("### 🏷️ Indian BMI Classification")
    st.caption("Indian thresholds differ from Western — higher metabolic risk at lower BMI values.")
    bmi_data = {
        "Category": ["Underweight", "Normal Weight", "Overweight", "Obese Class I", "Obese Class II", "Morbidly Obese"],
        "BMI Range": ["< 18.5", "18.5 – 22.9", "23 – 24.9", "25 – 29.9", "30 – 34.9", "≥ 35"],
        "Risk Level": ["Low", "Healthy", "Moderate", "High", "Very High", "Critical"],
    }
    st.table(bmi_data)
    st.info("**Why different for Indians?** ICMR and WHO recommend lower cut-offs for Asian Indians as they have higher body fat and metabolic risk at lower BMI values — increasing risk of Type 2 Diabetes, cardiovascular disease, and metabolic syndrome.")

with tab3:
    tips = [
        ("🌅", "Start with Warm Water", "Drink warm water with lemon and honey every morning. Boosts metabolism, aids digestion, detoxifies the liver — classic Ayurveda."),
        ("🍛", "Follow the Thali Concept", "A balanced thali includes all 6 tastes: sweet, sour, salty, bitter, pungent, astringent — naturally ensuring balanced nutrition."),
        ("🕐", "Eat on Time", "Lunch is the biggest meal (12–2 PM) when Pitta fire is highest. Avoid eating after 8 PM to prevent weight gain."),
        ("🌿", "Use Healing Spices", "Haldi, jeera, methi, ajwain — metabolism boosters and blood sugar regulators. Add them to daily cooking."),
        ("🥛", "Dahi Every Day", "One bowl of homemade dahi daily provides probiotics, calcium, protein. Best at lunch — supports digestion."),
        ("🚶", "Walk After Meals", "10–15 min walk after lunch and dinner improves blood sugar control. Can reduce diabetes risk by 30%."),
        ("🍽️", "Portion with Hand Method", "Grains: 2 cupped hands. Protein: 1 palm. Vegetables: 2 fists. Fat: 1 thumb. No calorie counting needed."),
        ("💧", "Hydrate the Indian Way", "8–10 glasses daily. Add sabja seeds, kokum, or aam panna for electrolytes. Avoid cold water with meals."),
    ]
    for icon, title, text in tips:
        with st.container():
            col1, col2 = st.columns([1, 10])
            with col1:
                st.markdown(f"<div style='font-size:28px'>{icon}</div>", unsafe_allow_html=True)
            with col2:
                st.markdown(f"**{title}**")
                st.caption(text)
            st.divider()

with tab1:
    # Welcome message on first load
    if not st.session_state.messages:
        with st.chat_message("assistant", avatar="🌾"):
            st.markdown("""
🙏 **Namaste! Welcome to NutriVision AI!**

I'm your personal Indian diet advisor powered by OpenRouter!

Here's what I'll do:
- 📸 Analyze your selfie — face shape, skin, BMI estimation
- 📋 Ask 10 lifestyle questions
- 🏷️ Classify your BMI using Indian standards
- 🍛 Create a 7-day regional Indian diet plan
- 🍳 Suggest recipes with full nutrition info
- 🛒 Recommend Indian health products

👈 Upload a selfie in the sidebar, then click **"Start my consultation 🚀"** — or just type below!

*Note: For guidance only. Consult a doctor for medical advice.*
            """)

    # Render chat history
    for msg in st.session_state.messages:
        role = msg["role"]
        avatar = "🌾" if role == "assistant" else "😊"
        with st.chat_message(role, avatar=avatar):
            st.markdown(msg["content"])

    # Handle chip button press
    chip_msg = st.session_state.pop("_chip_message", None)

    # Chat input
    user_input = st.chat_input("Type your answer or ask about Indian diet... 🍛")
    final_input = chip_msg or user_input

    if final_input and api_key:
        # Show user message
        with st.chat_message("user", avatar="😊"):
            if st.session_state.pending_image_b64:
                st.markdown("📸 *[Selfie attached for analysis]*")
            st.markdown(final_input)

        # Append to history
        st.session_state.messages.append({"role": "user", "content": final_input})

        # Call OpenRouter
        img_b64 = st.session_state.pending_image_b64
        img_type = st.session_state.pending_image_type or "image/jpeg"
        st.session_state.pending_image_b64 = None
        st.session_state.pending_image_type = None

        with st.chat_message("assistant", avatar="🌾"):
            with st.spinner("🌾 Analyzing with Indian nutrition data..."):
                reply = call_openrouter(
                    st.session_state.messages,
                    api_key,
                    model=st.session_state.get("selected_model", VISION_MODELS[0]),
                    image_b64=img_b64,
                    image_type=img_type
                )
            st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

    elif final_input and not api_key:
        st.error("⚠️ Please enter your OpenRouter API key in the sidebar first!")
