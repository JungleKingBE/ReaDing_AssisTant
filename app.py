import asyncio
import io
import time
import edge_tts
import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator

LANGUAGES = {
    "Англ": {
        "tr": "en",
        "name": "English",
        "voices": {
            "По умолчанию": "en-US-AriaNeural",
        },
    },
    "Аз.": {
        "tr": "az",
        "name": "Azərbaycan",
        "voices": {
            "По умолчанию": "az-AZ-BabekNeural",
        },
    },
    "Рус": {
        "tr": "ru",
        "name": "Русский",
        "voices": {
            "По умолчанию": "ru-RU-SvetlanaNeural",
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


def translate_text(text: str, target_lang: str, chunk_size: int = 3000) -> str:
    text = text.strip()
    if not text:
        return ""

    chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
    translated_chunks = []

    for chunk in chunks:
        translated = None

        for attempt in range(2):
            try:
                translated = GoogleTranslator(source="auto", target=target_lang).translate(chunk)
                break
            except Exception:
                time.sleep(1.5 * (attempt + 1))

        if translated is None:
            try:
                translated = MyMemoryTranslator(source="auto", target=target_lang).translate(chunk)
            except Exception:
                st.warning("Сервис перевода временно ограничил запросы — озвучиваю исходный текст.")
                translated = chunk

        translated_chunks.append(translated or chunk)

    return " ".join(translated_chunks)
async def _synthesize_edge_tts_bytes(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            buffer.write(chunk["data"])
    return buffer.getvalue()


def synthesize_mp3(text: str, voice: str) -> bytes:
    text = text.strip()
    if not text:
        return b""
    return asyncio.run(_synthesize_edge_tts_bytes(text, voice))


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
    source_text = st.text_area("Текст для перевода и озвучки", height=150)
elif input_mode == "PDF":
    pdf_file = st.file_uploader("Загрузи PDF", type=["pdf"])
    if pdf_file is not None:
        st.info("Чтение PDF пока не подключено — вставь текст вручную ниже.")
        source_text = st.text_area("Текст из PDF", height=150)
elif input_mode == "Фото":
    img_file = st.file_uploader("Загрузи фото", type=["png", "jpg", "jpeg", "webp"])
    if img_file is not None:
        st.info("Распознавание фото пока не подключено — вставь текст вручную ниже.")
        source_text = st.text_area("Текст с фото", height=150)

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""
if "mp3_bytes" not in st.session_state:
    st.session_state.mp3_bytes = b""
if "tts_error" not in st.session_state:
    st.session_state.tts_error = ""

if st.button("Перевести и озвучить"):
    if not source_text.strip():
        st.warning("Сначала введи текст или загрузи файл.")
    else:
        st.session_state.tts_error = ""
        with st.spinner("Перевожу и создаю аудио..."):
            translated = translate_text(source_text, target_lang)
            st.session_state.translated_text = translated
            try:
                st.session_state.mp3_bytes = synthesize_mp3(translated, voice_code)
            except Exception as exc:
                st.session_state.mp3_bytes = b""
                st.session_state.tts_error = f"Не удалось озвучить голос {voice_code}: {exc}"

if st.session_state.translated_text:
    st.text_area("Перевод", value=st.session_state.translated_text, height=180)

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
