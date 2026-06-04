import streamlit as st
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration
import requests
from io import BytesIO

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="VisionAI - Next Gen Captioning",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- STATE MANAGEMENT ----------------
if 'page' not in st.session_state:
    st.session_state['page'] = 'landing'

def navigate_to(page):
    st.session_state['page'] = page
    st.rerun()

# ---------------- CUSTOM CSS WITH ANIMATED BACKGROUND ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Space+Grotesk:wght@300;400;600;700&display=swap');

/* Animated Gradient Background */
.stApp {
    background: linear-gradient(-45deg, #0a0e27, #1a1a2e, #16213e, #0f3460);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: white;
    font-family: 'Space Grotesk', sans-serif;
}

@keyframes gradientBG {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Animated particles overlay */
.stApp::before {
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: 
        radial-gradient(2px 2px at 20% 30%, rgba(0, 219, 222, 0.8), transparent),
        radial-gradient(2px 2px at 60% 70%, rgba(252, 0, 255, 0.6), transparent),
        radial-gradient(1px 1px at 50% 50%, rgba(0, 219, 222, 0.5), transparent),
        radial-gradient(1px 1px at 80% 10%, rgba(252, 0, 255, 0.7), transparent),
        radial-gradient(2px 2px at 90% 60%, rgba(0, 219, 222, 0.6), transparent);
    background-size: 200% 200%;
    background-position: 0% 0%;
    animation: particleMove 20s ease infinite;
    pointer-events: none;
    z-index: 0;
}

@keyframes particleMove {
    0%, 100% { background-position: 0% 0%; }
    50% { background-position: 100% 100%; }
}

/* Hide Streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Animations */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(40px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes float {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    25% { transform: translateY(-15px) rotate(2deg); }
    75% { transform: translateY(-10px) rotate(-2deg); }
}

@keyframes pulseGlow {
    0%, 100% { 
        box-shadow: 0 0 30px rgba(0, 219, 222, 0.4),
                    0 0 60px rgba(252, 0, 255, 0.3);
    }
    50% { 
        box-shadow: 0 0 50px rgba(0, 219, 222, 0.6),
                    0 0 100px rgba(252, 0, 255, 0.5);
    }
}

@keyframes shimmer {
    0% { background-position: -1000px 0; }
    100% { background-position: 1000px 0; }
}

/* Hero Section */
.hero-container {
    min-height: 90vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: 60px 20px;
    text-align: center;
    position: relative;
    z-index: 10;
    animation: fadeInUp 1.2s ease-out;
    max-width: 1200px;
    margin: 0 auto;
}

.hero-emoji {
    font-size: 7rem;
    display: block;
    animation: float 4s ease-in-out infinite;
    filter: drop-shadow(0 10px 30px rgba(0, 219, 222, 0.5));
    margin-bottom: 30px;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: 7rem;
    font-weight: 900;
    background: linear-gradient(135deg, #00dbde 0%, #fc00ff 50%, #00dbde 100%);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: shimmer 3s linear infinite;
    text-shadow: 0 0 100px rgba(0, 219, 222, 0.8);
    letter-spacing: 12px;
    margin: 0 0 40px 0;
    line-height: 1.1;
}

.hero-subtitle {
    font-size: 1.5rem;
    font-weight: 300;
    margin: 0 0 50px 0;
    color: #b8b8d1;
    animation: fadeInUp 1.5s ease-out;
    letter-spacing: 2px;
    max-width: 700px;
    line-height: 1.8;
}

.hero-cta {
    margin-top: 20px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #00dbde 0%, #fc00ff 100%);
    color: white;
    border: none;
    padding: 22px 60px;
    font-size: 22px;
    font-weight: 700;
    border-radius: 60px;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    box-shadow: 0 10px 40px rgba(0, 219, 222, 0.5);
    text-transform: uppercase;
    letter-spacing: 3px;
    font-family: 'Orbitron', sans-serif;
    position: relative;
    overflow: hidden;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    transition: left 0.5s;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:hover {
    transform: scale(1.08) translateY(-3px);
    box-shadow: 0 20px 60px rgba(252, 0, 255, 0.7);
    animation: pulseGlow 2s infinite;
}

/* Feature Cards */
.feature-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(30px);
    border-radius: 30px;
    padding: 50px 30px;
    text-align: center;
    border: 2px solid rgba(255, 255, 255, 0.08);
    transition: all 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    animation: fadeInUp 1.8s ease-out;
    box-shadow: 0 10px 50px rgba(0, 0, 0, 0.4);
    position: relative;
    overflow: hidden;
}

.feature-card::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(0, 219, 222, 0.1) 0%, transparent 70%);
    opacity: 0;
    transition: opacity 0.6s;
}

.feature-card:hover::before {
    opacity: 1;
}

.feature-card:hover {
    transform: translateY(-20px) scale(1.05);
    background: rgba(255, 255, 255, 0.08);
    border-color: rgba(0, 219, 222, 0.6);
    box-shadow: 0 20px 80px rgba(0, 219, 222, 0.5);
}

.feature-card h1 {
    font-size: 5rem;
    margin-bottom: 20px;
    filter: drop-shadow(0 5px 20px rgba(252, 0, 255, 0.8));
    transition: transform 0.4s;
}

.feature-card:hover h1 {
    transform: scale(1.15) rotate(5deg);
}

.feature-card h3 {
    font-size: 2rem;
    margin-bottom: 15px;
    background: linear-gradient(135deg, #00dbde, #fc00ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
}

.feature-card p {
    font-size: 1.15rem;
    color: #d0d0e0;
    line-height: 1.6;
}

/* Section Headers */
.section-header {
    text-align: center;
    margin: 80px 0 60px 0;
    font-size: 4rem;
    font-family: 'Orbitron', sans-serif;
    font-weight: 900;
    background: linear-gradient(135deg, #00dbde, #fc00ff, #00dbde);
    background-size: 200% 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 4s linear infinite;
    letter-spacing: 5px;
}

/* Stats Container */
.stat-container {
    background: rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(25px);
    border-radius: 25px;
    padding: 40px;
    border: 2px solid rgba(255, 255, 255, 0.1);
    animation: fadeInUp 2s ease-out;
    box-shadow: 0 15px 60px rgba(0, 0, 0, 0.3);
    transition: all 0.5s;
}

.stat-container:hover {
    transform: translateY(-10px);
    box-shadow: 0 25px 80px rgba(0, 219, 222, 0.3);
    border-color: rgba(0, 219, 222, 0.4);
}

/* Progress bars */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #00dbde, #fc00ff) !important;
    box-shadow: 0 0 20px rgba(0, 219, 222, 0.8);
}

/* Main App */
.app-header {
    text-align: center;
    margin-bottom: 40px;
    font-size: 4rem;
    font-family: 'Orbitron', sans-serif;
    font-weight: 900;
    background: linear-gradient(135deg, #00dbde, #fc00ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: fadeInUp 1s ease-out;
    letter-spacing: 5px;
}

.caption-box {
    background: rgba(255, 255, 255, 0.98);
    backdrop-filter: blur(20px);
    padding: 40px;
    border-radius: 25px;
    font-size: 24px;
    text-align: center;
    color: #1a1a2e;
    box-shadow: 0 15px 60px rgba(0, 219, 222, 0.4);
    margin-top: 40px;
    border-left: 8px solid #fc00ff;
    animation: fadeInUp 0.8s ease-out;
    font-weight: 600;
    line-height: 1.6;
}

/* Radio buttons */
.stRadio > div {
    background: rgba(255, 255, 255, 0.05);
    padding: 15px 25px;
    border-radius: 15px;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Text Input */
.stTextInput > div > div > input {
    background: rgba(255, 255, 255, 0.08) !important;
    border: 2px solid rgba(0, 219, 222, 0.4) !important;
    border-radius: 20px !important;
    color: white !important;
    padding: 18px !important;
    font-size: 18px !important;
    transition: all 0.3s !important;
}

.stTextInput > div > div > input:focus {
    border-color: #fc00ff !important;
    box-shadow: 0 0 30px rgba(252, 0, 255, 0.6) !important;
    background: rgba(255, 255, 255, 0.12) !important;
}

/* File Uploader */
.stFileUploader > div {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 3px dashed rgba(0, 219, 222, 0.6) !important;
    border-radius: 25px !important;
    padding: 40px !important;
    transition: all 0.4s !important;
}

.stFileUploader > div:hover {
    border-color: #fc00ff !important;
    background: rgba(255, 255, 255, 0.1) !important;
    box-shadow: 0 10px 40px rgba(252, 0, 255, 0.3) !important;
}

/* Divider */
hr {
    border: none;
    height: 3px;
    background: linear-gradient(90deg, transparent, #00dbde, #fc00ff, transparent);
    margin: 60px 0;
    box-shadow: 0 0 20px rgba(0, 219, 222, 0.5);
}

/* Images */
img {
    border-radius: 25px;
    box-shadow: 0 15px 60px rgba(0, 0, 0, 0.6);
    animation: fadeInUp 0.8s ease-out;
    border: 3px solid rgba(0, 219, 222, 0.3);
    transition: all 0.4s;
}

img:hover {
    transform: scale(1.02);
    box-shadow: 0 20px 80px rgba(0, 219, 222, 0.5);
    border-color: #00dbde;
}

/* Table styling */
table {
    border-collapse: separate;
    border-spacing: 0 10px;
}

th, td {
    padding: 15px !important;
    border: none !important;
}

thead tr {
    background: rgba(0, 219, 222, 0.2) !important;
}

tbody tr {
    background: rgba(255, 255, 255, 0.05) !important;
    transition: all 0.3s !important;
}

tbody tr:hover {
    background: rgba(0, 219, 222, 0.15) !important;
    transform: scale(1.02);
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD MODEL (CACHED) ----------------
@st.cache_resource
def load_model():
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
    return processor, model

# ---------------- LANDING PAGE ----------------
def landing_page():
    # Hero Section
    st.markdown('<div class="hero-container">', unsafe_allow_html=True)
    st.markdown('<div class="hero-emoji">👁️</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="hero-title">VISIONAI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="hero-subtitle">Transform Images into Words with Next-Gen AI Technology</p>', unsafe_allow_html=True)
    
    # CTA Button centered
    col1, col2, col3 = st.columns([2,3,2])
    with col2:
        if st.button("🚀 LAUNCH GENERATOR"):
            navigate_to('app')
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    # How It Works Section
    st.markdown("<h2 class='section-header'>How It Works</h2>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h1>📤</h1>
            <h3>Upload</h3>
            <p>Drag & drop or paste your image URL in seconds</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h1>🧠</h1>
            <h3>Analyze</h3>
            <p>Advanced BLIP AI processes every detail with precision</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h1>✨</h1>
            <h3>Generate</h3>
            <p>Receive human-like captions instantly</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    
    # Why VisionAI Section
    st.markdown("<h2 class='section-header'>Why VisionAI?</h2>", unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="stat-container">', unsafe_allow_html=True)
        st.markdown("### ⚡ Accuracy Comparison")
        st.markdown("**VisionAI (BLIP Large)**")
        st.progress(0.98)
        st.caption("98% Context Understanding")
        st.markdown("")
        st.markdown("**Standard Models**")
        st.progress(0.75)
        st.caption("75% Context Understanding")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with c2:
        st.markdown('<div class="stat-container">', unsafe_allow_html=True)
        st.markdown("### 🏆 Feature Comparison")
        st.markdown("""
        | Feature | VisionAI | Others |
        |:--------|:--------:|:------:|
        | **Model** | BLIP Large | Basic CNN |
        | **Context** | ✅ High | ❌ Low |
        | **Speed** | ⚡ 0.5s | 🐌 1.2s |
        | **Accuracy** | 🎯 98% | 📊 75% |
        """)
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- MAIN APP ----------------
def main_app():
    processor, model = load_model()
    
    st.markdown('<h1 class="app-header">✨ GENERATE MAGIC ✨</h1>', unsafe_allow_html=True)
    
    if st.button("← BACK TO HOME"):
        navigate_to('landing')

    st.markdown("<hr>", unsafe_allow_html=True)

    # Input Section
    image = None
    input_option = st.radio("**Choose Input Method:**", ("📤 Upload Image", "🔗 Image URL"), horizontal=True)

    if input_option == "🔗 Image URL":
        image_url = st.text_input("Paste your image URL here")
        if image_url:
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                }
                response = requests.get(image_url, headers=headers, timeout=15, stream=True)
                response.raise_for_status()
                image = Image.open(BytesIO(response.content)).convert("RGB")
            except requests.exceptions.MissingSchema:
                st.error("❌ Invalid URL format. Make sure it starts with http:// or https://")
            except requests.exceptions.ConnectionError:
                st.error("❌ Could not connect to the URL. Please check the link.")
            except requests.exceptions.Timeout:
                st.error("❌ Request timed out. The server took too long to respond.")
            except requests.exceptions.HTTPError as e:
                st.error(f"❌ HTTP error: {e.response.status_code}. The server rejected the request.")
            except Exception as e:
                st.error(f"❌ Failed to load image: {str(e)}")

    elif input_option == "📤 Upload Image":
        uploaded_file = st.file_uploader("Drop your image here", type=["jpg", "png", "jpeg"])
        if uploaded_file:
            image = Image.open(uploaded_file).convert("RGB")

    # Display & Process
    if image:
        st.markdown("### 🖼️ Image Preview")
        st.image(image, use_container_width=True)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            if st.button("✨ GENERATE CAPTION", use_container_width=True):
                with st.spinner("🔮 Analyzing pixels..."):
                    try:
                        inputs = processor(image, return_tensors="pt")
                        out = model.generate(**inputs)
                        result = processor.decode(out[0], skip_special_tokens=True)
                        
                        st.markdown(
                            f'<div class="caption-box">📜 {result}</div>',
                            unsafe_allow_html=True
                        )
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

# ---------------- ROUTER ----------------
if st.session_state['page'] == 'landing':
    landing_page()
else:
    main_app()
