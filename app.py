import asyncio
import concurrent.futures
import hashlib
import re
import tempfile
from pathlib import Path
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
            "Emma (ж)": "en-US-EmmaNeural",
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
            "По Умолчанию": "en-EN-AndrewMultilingualNeural",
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
    "Нид": {
        "tr": "nl",
        "name": "Nederlands",
        "voices": {
            "Colette (ж)": "nl-NL-ColetteNeural",
            "Maarten (м)": "nl-NL-MaartenNeural",
        },
    },
    "Швед": {
        "tr": "sv",
        "name": "Svenska",
        "voices": {
            "Sofie (ж)": "sv-SE-SofieNeural",
            "Mattias (м)": "sv-SE-MattiasNeural",
        },
    },
    "Норв": {
        "tr": "nb",
        "name": "Norsk",
        "voices": {
            "Pernille (ж)": "nb-NO-PernilleNeural",
            "Finn (м)": "nb-NO-FinnNeural",
        },
    },
    "Дат": {
        "tr": "da",
        "name": "Dansk",
        "voices": {
            "Christel (ж)": "da-DK-ChristelNeural",
            "Jeppe (м)": "da-DK-JeppeNeural",
        },
    },
    "Фин": {
        "tr": "fi",
        "name": "Suomi",
        "voices": {
            "Noora (ж)": "fi-FI-NooraNeural",
            "Harri (м)": "fi-FI-HarriNeural",
        },
    },
    "Чеш": {
        "tr": "cs",
        "name": "Čeština",
        "voices": {
            "Vlasta (ж)": "cs-CZ-VlastaNeural",
            "Antonin (м)": "cs-CZ-AntoninNeural",
        },
    },
    "Словац": {
        "tr": "sk",
        "name": "Slovenčina",
        "voices": {
            "Viktoria (ж)": "sk-SK-ViktoriaNeural",
            "Lukas (м)": "sk-SK-LukasNeural",
        },
    },
    "Венг": {
        "tr": "hu",
        "name": "Magyar",
        "voices": {
            "Noemi (ж)": "hu-HU-NoemiNeural",
            "Tamas (м)": "hu-HU-TamasNeural",
        },
    },
    "Рум": {
        "tr": "ro",
        "name": "Română",
        "voices": {
            "Alina (ж)": "ro-RO-AlinaNeural",
            "Emil (м)": "ro-RO-EmilNeural",
        },
    },
    "Болг": {
        "tr": "bg",
        "name": "Български",
        "voices": {
            "Kalina (ж)": "bg-BG-KalinaNeural",
            "Borislav (м)": "bg-BG-BorislavNeural",
        },
    },
    "Греч": {
        "tr": "el",
        "name": "Ελληνικά",
        "voices": {
            "Athina (ж)": "el-GR-AthinaNeural",
            "Nestoras (м)": "el-GR-NestorasNeural",
        },
    },
    "Хорв": {
        "tr": "hr",
        "name": "Hrvatski",
        "voices": {
            "Gabrijela (ж)": "hr-HR-GabrijelaNeural",
            "Srecko (м)": "hr-HR-SreckoNeural",
        },
    },
    "Серб": {
        "tr": "sr",
        "name": "Српски",
        "voices": {
            "Sophie (ж)": "sr-RS-SophieNeural",
            "Nicholas (м)": "sr-RS-NicholasNeural",
        },
    },
    "Словен": {
        "tr": "sl",
        "name": "Slovenščina",
        "voices": {
            "Petra (ж)": "sl-SI-PetraNeural",
            "Rok (м)": "sl-SI-RokNeural",
        },
    },
}

AUDIO_CACHE_DIR = Path(tempfile.gettempdir()) / "reading_assistant_audio"
AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _run_async(coro):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()


def _split_text(text: str, max_chars: int = 1200) -> list[str]:
    text = text.strip()
    if len(text) <= max_chars:
        return [text]

    parts = re.split(r"(?<=[.!?…\n])\s+", text)
    chunks, current = [], ""
    for part in parts:
        if len(current) + len(part) + 1 <= max_chars:
            current = f"{current} {part}".strip()
        else:
            if current:
                chunks.append(current)
            current = part[:max_chars]
    if current:
        chunks.append(current)
    return chunks


def _cache_path(key: str) -> Path:
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return AUDIO_CACHE_DIR / f"{digest}.mp3"


async def _edge_chunk_to_bytes(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    buf = bytearray()
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            buf.extend(chunk["data"])
    if not buf:
        raise RuntimeError(f"Пустой аудиопоток для голоса {voice}")
    return bytes(buf)


def _gtts_chunk_to_bytes(text: str, lang_code: str) -> bytes:
    tmp_path = AUDIO_CACHE_DIR / f"tmp_{hashlib.md5(text.encode('utf-8')).hexdigest()}.mp3"
    try:
        gTTS(text=text, lang=lang_code).save(str(tmp_path))
        return tmp_path.read_bytes()
    finally:
        tmp_path.unlink(missing_ok=True)
        
def render_language_and_voice_selectors():
    selected_lang = st.selectbox(
        "Языки >",
        options=list(LANGUAGES.keys()),
        format_func=lambda k: f"{k} - {LANGUAGES[k]['name']}",
    )
    lang_cfg = LANGUAGES[selected_lang]

    if lang_cfg.get("tr") == "ru":
        return selected_lang, None

    voices_dict = lang_cfg.get("voices", {})
    if not voices_dict:
        return selected_lang, None

    selected_voice_label = st.selectbox(
        "Голос >",
        options=list(voices_dict.keys()),
    )
    return selected_lang, voices_dict[selected_voice_label]

async def _synthesize_edge_tts_bytes(text: str, voice: str) -> bytes:
    chunks = _split_text(text)
    out = bytearray()
    for chunk in chunks:
        communicate = edge_tts.Communicate(text=chunk, voice=voice)
        buffer = io.BytesIO()
        async for item in communicate.stream():
            if item.get("type") == "audio":
                buffer.write(item["data"])
        out.extend(buffer.getvalue())
    return bytes(out)


def synthesize_mp3(text: str, voice: str, lang: str = "ru") -> bytes:
    text = text.strip()
    if not text:
        return b""

    cache_key = f"mp3:{lang}:{voice}:{text}"
    cached = _cache_path(cache_key)
    if cached.exists() and cached.stat().st_size > 0:
        return cached.read_bytes()
        
    lang_code = (lang or (voice.split("-")[0] if voice else "ru")).lower()
    if lang_code.startswith("ru"):
        buf = io.BytesIO()
        gTTS(text=text, lang="ru").write_to_fp(buf)
        data = buf.getvalue()
        if data:
            cached.write_bytes(data)
        return data

    lang_cfg = next(
        (cfg for cfg in LANGUAGES.values() if cfg.get("tr") == lang_code[:2]),
        {},
    )
    candidates = [voice] + [
        v for v in lang_cfg.get("voices", {}).values() if v and v != voice
    ]

    for candidate in candidates:
        try:
            data = _run_async(_synthesize_edge_tts_bytes(text, candidate))
            if data:
                cached.write_bytes(data)
                return data
        except Exception:
            continue

    buf = io.BytesIO()
    gTTS(text=text, lang=lang_code[:2] or "en").write_to_fp(buf)
    data = buf.getvalue()
    if data:
        cached.write_bytes(data)
    return data
    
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
