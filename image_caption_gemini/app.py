import streamlit as st
from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Caption Generator",
    page_icon="🖼️",
    layout="centered"
)

# ---------- CUSTOM STYLE ----------
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        font-size: 40px;
        font-weight: bold;
        color: #4CAF50;
    }
    .sub-text {
        text-align: center;
        color: gray;
        margin-bottom: 20px;
    }
    .caption-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        font-size: 18px;
        text-align: center;
        font-weight: 500;
    }
    </style>
""", unsafe_allow_html=True)

# ---------- TITLE ----------
st.markdown('<div class="main-title">🖼️ Caption Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">Upload an image and get an automatic AI caption</div>', unsafe_allow_html=True)

# ---------- LOAD MODEL ----------
@st.cache_resource
def load_model():
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
    return processor, model

processor, model = load_model()

# ---------- IMAGE UPLOAD ----------
uploaded_file = st.file_uploader("📤 Upload an image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")

    st.image(image, caption="Uploaded Image", width="stretch")


    if st.button("✨ Generate Caption"):
        with st.spinner("Generating caption... Please wait ⏳"):

            inputs = processor(images=image, return_tensors="pt")
            output = model.generate(**inputs)
            caption = processor.decode(output[0], skip_special_tokens=True)

        st.success("Caption Generated Successfully!")

        st.markdown(
            f'<div class="caption-box">{caption}</div>',
            unsafe_allow_html=True
        )