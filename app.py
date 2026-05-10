import streamlit as st
import easyocr
import cv2
import numpy as np
import imagehash
from PIL import Image

st.set_page_config(page_title="محرك بحث أبو حمزة", layout="wide")
st.title("🚦 محرك بحث اللوحات الذكي")

@st.cache_resource
def load_reader():
    return easyocr.Reader(['ar', 'en'], gpu=False)

reader = load_reader()

def analyze_img(img_pil):
    img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    texts = reader.readtext(np.array(img_pil), detail=0)
    h = imagehash.phash(img_pil)
    return {"texts": [t.lower() for t in texts], "hash": h, "pil": img_pil}

# القائمة الجانبية للكتالوج
with st.sidebar:
    st.header("📂 إدارة الكتالوج")
    uploaded_files = st.file_uploader("ارفع الـ 342 صورة هنا", accept_multiple_files=True)
    if st.button("بدء المعالجة") and uploaded_files:
        st.session_state['catalog'] = {}
        progress_bar = st.progress(0)
        for i, file in enumerate(uploaded_files):
            img = Image.open(file).convert('RGB')
            st.session_state['catalog'][file.name] = analyze_img(img)
            progress_bar.progress((i + 1) / len(uploaded_files))
        st.success("✅ تمت الفهرسة!")

# البحث
st.subheader("🔎 ابحث عن لوحة (رفع أو Paste)")
search_file = st.file_uploader("حط صورة البحث هنا", type=['png', 'jpg', 'jpeg'])
if search_file and 'catalog' in st.session_state:
    q_data = analyze_img(Image.open(search_file).convert('RGB'))
    results = []
    for name, c_data in st.session_state['catalog'].items():
        score = 0
        if set(q_data['texts']) & set(c_data['texts']): score += 50
        score += max(0, 50 - (q_data['hash'] - c_data['hash']))
        results.append((name, score, c_data['pil']))
    results.sort(key=lambda x: x[1], reverse=True)
    cols = st.columns(5)
    for i, (name, score, img_pil) in enumerate(results[:5]):
        with cols[i]:
            st.image(img_pil, use_container_width=True)
            st.write(f"**دقة: {int(score)}%**")
