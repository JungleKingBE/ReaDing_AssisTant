import asyncio
import io
import tempfile
import edge_tts
import fitz
from PIL import Image
import streamlit as st

st.set_page_config(page_title="ReaDing_AssisTant", layout="centered")
st.title("Спикер PDF и фото")

VOICES = {
    "Азербайджанский (Babek)": "az-AZ-BabekNeural",
    "Русский (Dmitry)": "ru-RU-DmitryNeural",
    "Английский (Guy)": "en-US-GuyNeural",
}


async def synth_mp3(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(text, voice)
    buf = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buf.write(chunk["data"])
    return buf.getvalue()


def extract_pdf_text(file_bytes: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        tmp.flush()
        doc = fitz.open(tmp.name)
        pages = [page.get_text("text") for page in doc]
        doc.close()
    return "\n".join(pages).strip()


mode = st.radio("Источник", ["PDF", "Фото", "Текст"], horizontal=True)
voice_label = st.selectbox("Голос", list(VOICES.keys()))
text = ""

if mode == "PDF":
    uploaded = st.file_uploader("Загрузи PDF", type=["pdf"])
    if uploaded:
        text = extract_pdf_text(uploaded.getvalue())
elif mode == "Фото":
    uploaded = st.file_uploader("Загрузи изображение", type=["png", "jpg", "jpeg", "webp"])
    if uploaded:
        img = Image.open(uploaded)
        st.image(img, caption="Загруженное фото", use_container_width=True)
        text = st.text_area("Текст с фото (если нужно озвучить)", height=150)
else:
    text = st.text_area("Вставь текст", height=180)

if text:
    st.text_area("Текст для озвучки", value=text, height=180)

if st.button("Озвучить"):
    if not text.strip():
        st.warning("Нет текста для озвучки.")
    else:
        with st.spinner("Генерирую MP3..."):
            audio_bytes = asyncio.run(synth_mp3(text.strip(), VOICES[voice_label]))
        st.audio(audio_bytes, format="audio/mp3")
        st.download_button(
            "Скачать MP3",
            data=audio_bytes,
            file_name="reading_assistant.mp3",
            mime="audio/mpeg",
        )
