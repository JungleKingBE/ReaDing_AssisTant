import asyncio
import io
from PIL import Image
from pypdf import PdfReader
import pytesseract
import edge_tts
import streamlit as st
from gtts import gTTS

LANGUAGES = {
    "Англ": {
        "tr": "en",
        "name": "English",
        "voices": {
            "Brian (м)": "en-US-BrianNeural",
            "Aria (ж)": "en-US-AriaNeural",
        },
    },
    "Аз": {
        "tr": "az",
        "name": "Azərbaycan",
        "voices": {
            "Babek (м)": "az-AZ-BabekNeural",
            "Banu (ж)": "az-AZ-BanuNeural",
        },
    },
    "Рус": {
        "tr": "ru",
        "name": "Русский",
        "voices": {
            "Андрей (м)": "en-EN-AndrewMultilingualNeural",
            "Аня (ж)": "en-EN-AvaMultilingualNeural",
        },
    },
    "Тур": {
        "tr": "tr",
        "name": "Türkçe",
        "voices": {
            "Ahmet (м)": "tr-TR-AhmetNeural",
            "Emel (ж)": "tr-TR-EmelNeural",
        },
    },
    "Нем": {
        "tr": "de",
        "name": "Deutsch",
        "voices": {
            "Conrad (м)": "de-DE-ConradNeural",
            "Amala (ж)": "de-DE-AmalaNeural",
        },
    },
    "Фр": {
        "tr": "fr",
        "name": "Français",
        "voices": {
            "Henri (м)": "fr-FR-HenriNeural",
            "Eloise (ж)": "fr-FR-EloiseNeural",
        },
    },
    "Исп": {
        "tr": "es",
        "name": "Español",
        "voices": {
            "Alvaro (м)": "es-ES-AlvaroNeural",
            "Elvira (ж)": "es-ES-ElviraNeural",
        },
    },
    "Ит": {
        "tr": "it",
        "name": "Italiano",
        "voices": {
            "Diego (м)": "it-IT-DiegoNeural",
            "Isabella (ж)": "it-IT-IsabellaNeural",
        },
    },
    "Укр": {
        "tr": "uk",
        "name": "Українська",
        "voices": {
            "Ostap (м)": "uk-UA-OstapNeural",
            "Polina (ж)": "uk-UA-PolinaNeural",
        },
    },
    "Пол": {
        "tr": "pl",
        "name": "Polski",
        "voices": {
            "Marek (м)": "pl-PL-MarekNeural",
            "Zofia (ж)": "pl-PL-ZofiaNeural",
        },
    },
    "Порт": {
        "tr": "pt",
        "name": "Português",
        "voices": {
            "Antonio (BR, м)": "pt-BR-AntonioNeural",
            "Duarte (PT, м)": "pt-PT-DuarteNeural",
        },
    },
}


def render_language_and_voice_selectors():
    selected_lang = st.selectbox(
        "Языки >",
        options=list(LANGUAGES.keys()),
        format_func=lambda k: f"{k} — {LANGUAGES[k]['name']}",
    )
    lang_cfg = LANGUAGES[selected_lang]
    voices_dict = lang_cfg["voices"]

    selected_voice_label = st.selectbox(
        "Голос >",
        options=list(voices_dict.keys()),
    )
    return lang_cfg["tr"], voices_dict[selected_voice_label]

async def _synthesize_edge_tts_bytes(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])
    return buffer.getvalue()


def synthesize_mp3(text: str, voice: str, lang: str = "ru") -> bytes:
    text = text.strip()
    if not text:
        return b""

    lang_code = (lang or (voice.split("-")[0] if voice else "ru")).lower()

    if lang_code.startswith("ru"):
        buf = io.BytesIO()
        gTTS(text=text, lang="ru").write_to_fp(buf)
        return buf.getvalue()

    try:
        return asyncio.run(_synthesize_edge_tts_bytes(text, voice))
    except Exception:
        buf = io.BytesIO()
        gTTS(text=text, lang=lang_code[:2] or "en").write_to_fp(buf)
        return buf.getvalue()
def extract_text_from_pdf(uploaded_file) -> str:
    reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
    pages = []
    for page in reader.pages:
        txt = (page.extract_text() or "").strip()
        if txt:
            pages.append(txt)
    return "\n\n".join(pages)


def extract_text_from_image(uploaded_file, lang: str = "rus+ukr+eng+aze") -> str:
    image = Image.open(io.BytesIO(uploaded_file.getvalue()))
    return pytesseract.image_to_string(image, lang=lang).strip()

target_lang, voice_code = render_language_and_voice_selectors()
if "input_mode" not in st.session_state:
    st.session_state.input_mode = "Текст"

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Текст", use_container_width=True):
        st.session_state.input_mode = "Текст"
with col2:
    if st.button("PDF", use_container_width=True):
        st.session_state.input_mode = "PDF"
with col3:
    if st.button("Фото", use_container_width=True):
        st.session_state.input_mode = "Фото"

input_mode = st.session_state.input_mode
source_text = ""

if input_mode == "Текст":
    source_text = st.text_area("Текст для озвучки", height=150)
elif input_mode == "PDF":
    pdf_file = st.file_uploader("Загрузи PDF", type=["pdf"])
    extracted = ""
    if pdf_file is not None:
        try:
            extracted = extract_text_from_pdf(pdf_file)
            if not extracted:
                st.warning("Текст в PDF не найден — возможно, это скан.")
        except Exception as exc:
            st.error(f"Не удалось прочитать PDF: {exc}")
    source_text = st.text_area("Текст из PDF", value=extracted, height=150)

elif input_mode == "Фото":
    img_file = st.file_uploader("Загрузи фото", type=["png", "jpg", "jpeg", "webp"])
    extracted = ""
    if img_file is not None:
        try:
            extracted = extract_text_from_image(img_file)
            if not extracted:
                st.warning("Не удалось распознать текст — введи его вручную ниже.")
        except Exception as exc:
            st.warning(f"OCR недоступен ({exc}) — вставь текст вручную ниже.")
    source_text = st.text_area("Текст с фото", value=extracted, height=150)

if "mp3_bytes" not in st.session_state:
    st.session_state.mp3_bytes = b""
if "tts_error" not in st.session_state:
    st.session_state.tts_error = ""

if st.button("Озвучить"):
    if not source_text.strip():
        st.warning("Сначала введи текст или загрузи файл.")
    else:
        st.session_state.tts_error = ""
    with st.spinner("Создаю аудио..."):
        try:
            st.session_state.mp3_bytes = synthesize_mp3(source_text, voice_code, target_lang)
        except Exception as exc:
            st.session_state.mp3_bytes = b""
            st.session_state.tts_error = f"Не удалось озвучить голос {voice_code}: {exc}"

if st.session_state.tts_error:
    st.warning(st.session_state.tts_error)

if st.session_state.mp3_bytes:
    st.audio(st.session_state.mp3_bytes, format="audio/mp3")
    st.download_button(
        "Скачать MP3",
        data=st.session_state.mp3_bytes,
        file_name="reading_assistant.mp3",
        mime="audio/mpeg",
    )
