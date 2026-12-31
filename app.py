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
    "Азерб": {
        "tr": "az",
        "name": "Azərbaycan",
        "voices": {
            "Babək (м)": "az-AZ-BabekNeural",
            "Banu (ж)": "az-AZ-BanuNeural",
        },
    },
    "Албан": {
        "tr": "sq",
        "name": "Shqip",
        "voices": {
            "Anila (ж)": "sq-AL-AnilaNeural",
            "Ilir (м)": "sq-AL-IlirNeural",
        },
    },
    "Амхар": {
        "tr": "am",
        "name": "Amharic",
        "voices": {
            "Mekdes (ж)": "am-ET-MekdesNeural",
            "Ameha (м)": "am-ET-AmehaNeural",
        },
    },
    "Англ": {
        "tr": "en",
        "name": "English",
        "voices": {
            "Aria (ж)": "en-US-AriaNeural",
            "Guy (м)": "en-US-GuyNeural",
            "Sonia (ж, UK)": "en-GB-SoniaNeural",
            "Ryan (м, UK)": "en-GB-RyanNeural",
        },
    },
    "Араб": {
        "tr": "ar",
        "name": "Arabic",
        "voices": {
            "Zariyah (ж)": "ar-SA-ZariyahNeural",
            "Hamed (м)": "ar-SA-HamedNeural",
        },
    },
    "Армян": {
        "tr": "hy",
        "name": "Hayeren",
        "voices": {
            "Anahit (ж)": "hy-AM-AnahitNeural",
            "Hrach (м)": "hy-AM-HrachyaNeural",
        },
    },
    "Африк": {
        "tr": "af",
        "name": "Afrikaans",
        "voices": {
            "Adri (ж)": "af-ZA-AdriNeural",
            "Willem (м)": "af-ZA-WillemNeural",
        },
    },
    "Баск": {
        "tr": "eu",
        "name": "Euskara",
        "voices": {
            "Ainhoa (ж)": "eu-ES-AinhoaNeural",
            "Ander (м)": "eu-ES-AnderNeural",
        },
    },
    "Белор": {
        "tr": "be",
        "name": "Belaruskaya",
        "voices": {
            "Alesia (ж)": "be-BY-AlesiaNeural",
            "Maksim (м)": "be-BY-MaksimNeural",
        },
    },
    "Бенгал": {
        "tr": "bn",
        "name": "Bangla",
        "voices": {
            "Nabanita (ж)": "bn-IN-NabanitaNeural",
            "Tanishaa (ж, BD)": "bn-BD-TanishaaNeural",
        },
    },
    "Бирман": {
        "tr": "my",
        "name": "Burmese",
        "voices": {
            "Nilar (ж)": "my-MM-NilarNeural",
            "Thiha (м)": "my-MM-ThihaNeural",
        },
    },
    "Болг": {
        "tr": "bg",
        "name": "Bulgarski",
        "voices": {
            "Kalina (ж)": "bg-BG-KalinaNeural",
            "Borislav (м)": "bg-BG-BorislavNeural",
        },
    },
    "Босн": {
        "tr": "bs",
        "name": "Bosanski",
        "voices": {
            "Vesna (ж)": "bs-BA-VesnaNeural",
            "Goran (м)": "bs-BA-GoranNeural",
        },
    },
    "Валлий": {
        "tr": "cy",
        "name": "Cymraeg",
        "voices": {
            "Nia (ж)": "cy-GB-NiaNeural",
            "Aled (м)": "cy-GB-AledNeural",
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
    "Вьет": {
        "tr": "vi",
        "name": "Tieng Viet",
        "voices": {
            "HoaiMy (ж)": "vi-VN-HoaiMyNeural",
            "NamMinh (м)": "vi-VN-NamMinhNeural",
        },
    },
    "Галис": {
        "tr": "gl",
        "name": "Galego",
        "voices": {
            "Sabela (ж)": "gl-ES-SabelaNeural",
            "Roi (м)": "gl-ES-RoiNeural",
        },
    },
    "Греч": {
        "tr": "el",
        "name": "Ellinika",
        "voices": {
            "Athina (ж)": "el-GR-AthinaNeural",
            "Nestoras (м)": "el-GR-NestorasNeural",
        },
    },
    "Груз": {
        "tr": "ka",
        "name": "Kartuli",
        "voices": {
            "Eka (ж)": "ka-GE-EkaNeural",
            "Giorgi (м)": "ka-GE-GiorgiNeural",
        },
    },
    "Гудж": {
        "tr": "gu",
        "name": "Gujarati",
        "voices": {
            "Dhwani (ж)": "gu-IN-DhwaniNeural",
            "Niranjan (м)": "gu-IN-NiranjanNeural",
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
    "Зулу": {
        "tr": "zu",
        "name": "isiZulu",
        "voices": {
            "Thando (ж)": "zu-ZA-ThandoNeural",
            "Themba (м)": "zu-ZA-ThembaNeural",
        },
    },
    "Ивр": {
        "tr": "he",
        "name": "Ivrit",
        "voices": {
            "Hila (ж)": "he-IL-HilaNeural",
            "Avri (м)": "he-IL-AvriNeural",
        },
    },
    "Индон": {
        "tr": "id",
        "name": "Bahasa Indonesia",
        "voices": {
            "Gadis (ж)": "id-ID-GadisNeural",
            "Ardi (м)": "id-ID-ArdiNeural",
        },
    },
    "Ирл": {
        "tr": "ga",
        "name": "Gaeilge",
        "voices": {
            "Orla (ж)": "ga-IE-OrlaNeural",
            "Colm (м)": "ga-IE-ColmNeural",
        },
    },
    "Исл": {
        "tr": "is",
        "name": "Islenska",
        "voices": {
            "Gudrun (ж)": "is-IS-GudrunNeural",
            "Gunnar (м)": "is-IS-GunnarNeural",
        },
    },
    "Исп": {
        "tr": "es",
        "name": "Espanol",
        "voices": {
            "Elvira (ж)": "es-ES-ElviraNeural",
            "Alvaro (м)": "es-ES-AlvaroNeural",
        },
    },
    "Итал": {
        "tr": "it",
        "name": "Italiano",
        "voices": {
            "Elsa (ж)": "it-IT-ElsaNeural",
            "Diego (м)": "it-IT-DiegoNeural",
        },
    },
    "Казах": {
        "tr": "kk",
        "name": "Qazaq tili",
        "voices": {
            "Aigul (ж)": "kk-KZ-AigulNeural",
            "Daulet (м)": "kk-KZ-DauletNeural",
        },
    },
    "Каннада": {
        "tr": "kn",
        "name": "Kannada",
        "voices": {
            "Sapna (ж)": "kn-IN-SapnaNeural",
            "Gagan (м)": "kn-IN-GaganNeural",
        },
    },
    "Каталан": {
        "tr": "ca",
        "name": "Catala",
        "voices": {
            "Joana (ж)": "ca-ES-JoanaNeural",
            "Enric (м)": "ca-ES-EnricNeural",
        },
    },
    "Китай": {
        "tr": "zh",
        "name": "Chinese",
        "voices": {
            "Xiaoxiao (ж)": "zh-CN-XiaoxiaoNeural",
            "Yunxi (м)": "zh-CN-YunxiNeural",
        },
    },
    "Кор": {
        "tr": "ko",
        "name": "Korean",
        "voices": {
            "SunHi (ж)": "ko-KR-SunHiNeural",
            "InJoon (м)": "ko-KR-InJoonNeural",
        },
    },
    "Латыш": {
        "tr": "lv",
        "name": "Latviesu",
        "voices": {
            "Everita (ж)": "lv-LV-EveritaNeural",
            "Nils (м)": "lv-LV-NilsNeural",
        },
    },
    "Литов": {
        "tr": "lt",
        "name": "Lietuviu",
        "voices": {
            "Ona (ж)": "lt-LT-OnaNeural",
            "Leonas (м)": "lt-LT-LeonasNeural",
        },
    },
    "Малай": {
        "tr": "ms",
        "name": "Bahasa Melayu",
        "voices": {
            "Yasmin (ж)": "ms-MY-YasminNeural",
            "Osman (м)": "ms-MY-OsmanNeural",
        },
    },
    "Мальт": {
        "tr": "mt",
        "name": "Malti",
        "voices": {
            "Grace (ж)": "mt-MT-GraceNeural",
            "Joseph (м)": "mt-MT-JosephNeural",
        },
    },
    "Маратхи": {
        "tr": "mr",
        "name": "Marathi",
        "voices": {
            "Aarohi (ж)": "mr-IN-AarohiNeural",
            "Manohar (м)": "mr-IN-ManoharNeural",
        },
    },
    "Монг": {
        "tr": "mn",
        "name": "Mongol",
        "voices": {
            "Yesui (ж)": "mn-MN-YesuiNeural",
            "Bataa (м)": "mn-MN-BataaNeural",
        },
    },
    "Немец": {
        "tr": "de",
        "name": "Deutsch",
        "voices": {
            "Katja (ж)": "de-DE-KatjaNeural",
            "Conrad (м)": "de-DE-ConradNeural",
        },
    },
    "Нидерл": {
        "tr": "nl",
        "name": "Nederlands",
        "voices": {
            "Colette (ж)": "nl-NL-ColetteNeural",
            "Maarten (м)": "nl-NL-MaartenNeural",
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
    "Перс": {
        "tr": "fa",
        "name": "Persian",
        "voices": {
            "Dilara (ж)": "fa-IR-DilaraNeural",
            "Farid (м)": "fa-IR-FaridNeural",
        },
    },
    "Польск": {
        "tr": "pl",
        "name": "Polski",
        "voices": {
            "Zofia (ж)": "pl-PL-ZofiaNeural",
            "Marek (м)": "pl-PL-MarekNeural",
        },
    },
    "Португ": {
        "tr": "pt",
        "name": "Portugues",
        "voices": {
            "Francisca (ж)": "pt-PT-FranciscaNeural",
            "Duarte (м)": "pt-PT-DuarteNeural",
        },
    },
    "Румын": {
        "tr": "ro",
        "name": "Romana",
        "voices": {
            "Alina (ж)": "ro-RO-AlinaNeural",
            "Emil (м)": "ro-RO-EmilNeural",
        },
    },
    "Рус": {
        "tr": "ru",
        "name": "Русский",
        "voices": {},
    },
    "Серб": {
        "tr": "sr",
        "name": "Srpski",
        "voices": {
            "Sophie (ж)": "sr-RS-SophieNeural",
            "Nicholas (м)": "sr-RS-NicholasNeural",
        },
    },
    "Словен": {
        "tr": "sl",
        "name": "Slovenscina",
        "voices": {
            "Petra (ж)": "sl-SI-PetraNeural",
            "Rok (м)": "sl-SI-RokNeural",
        },
    },
    "Укр": {
        "tr": "uk",
        "name": "Ukrainska",
        "voices": {
            "Polina (ж)": "uk-UA-PolinaNeural",
            "Ostap (м)": "uk-UA-OstapNeural",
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

LANG_ALIASES = {
    "рус": "ru", "русский": "ru", "ru": "ru", "ru-ru": "ru",
    "eng": "en", "англ": "en", "английский": "en", "en": "en", "en-us": "en", "en-gb": "en",
    "az": "az", "азерб": "az", "азербайджанский": "az",
    "tr": "tr", "турецкий": "tr",
    "de": "de", "немецкий": "de",
    "fr": "fr", "французский": "fr",
    "es": "es", "испанский": "es",
}

def normalize_lang_code(lang: str | None, voice: str | None = None) -> str:
    raw = (lang or "").strip().lower()
    if raw in LANG_ALIASES:
        return LANG_ALIASES[raw]
    for prefix, code in LANG_ALIASES.items():
        if raw.startswith(prefix):
            return code
    if voice:
        v_prefix = voice.strip().split("-")[0].lower()
        if v_prefix in LANG_ALIASES:
            return LANG_ALIASES[v_prefix]
        if len(v_prefix) == 2:
            return v_prefix
    return "ru"

if "mp3_bytes" not in st.session_state:
    
def synthesize_mp3(text: str, voice: str, lang: str = "en") -> bytes:
    text = text.strip()
    if not text:
        return b""

    cache_key = f"mp3:{lang}:{voice}:{text}"
    cached = _cache_path(cache_key)
    if cached.exists() and cached.stat().st_size > 0:
        return cached.read_bytes()
    
    raw_lang = (lang or "").strip().lower()
    if raw_lang.startswith(("ru", "рус")):
        lang_code = "ru"
    else:
        lang_code = (raw_lang or (voice.split("-")[0] if voice else "en")).lower()

    if lang_code.startswith("ru"):
        try:
            buf = io.BytesIO()
            gTTS(text=text, lang="ru").write_to_fp(buf)
            data = buf.getvalue()
            if data:
                cached.write_bytes(data)
                return data
        except Exception as exc:
            raise RuntimeError(f"gTTS failed: {exc}") from exc
            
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

    try:
        fallback_lang = lang_code[:2] if len(lang_code) >= 2 else "en"
        buf = io.BytesIO()
        gTTS(text=text, lang=fallback_lang).write_to_fp(buf)
        data = buf.getvalue()
        if data:
            cached.write_bytes(data)
            return data
    except Exception:
        pass

    return b""
    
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
if "tts_meta" not in st.session_state:
    st.session_state.tts_meta = ""

if st.button("Озвучить", type="primary"):
    if not source_text.strip():
        st.session_state.tts_error = "Сначала введи текст или загрузи файл."
    else:
        st.session_state.tts_error = ""
        with st.spinner("Создаю аудио..."):
            try:
                audio = synthesize_mp3(
                    text=source_text,
                    lang=target_lang,
                    voice=voice_code if "voice_code" in locals() else None,
                )
                st.session_state.mp3_bytes = audio
                resolved_lang = normalize_lang_code(
                    target_lang,
                    voice_code if "voice_code" in locals() else None,
                )
                st.session_state.tts_meta = f"Язык: {resolved_lang} • Размер: {len(audio) / 1024:.1f} КБ"
            except Exception as exc:
                st.session_state.mp3_bytes = b""
                st.session_state.tts_error = f"Ошибка озвучки: {exc}"

if st.session_state.tts_error:
    st.warning(st.session_state.tts_error)

if st.session_state.mp3_bytes:
    if st.session_state.tts_meta:
        st.caption(st.session_state.tts_meta)
    st.audio(st.session_state.mp3_bytes, format="audio/mp3")
    st.download_button(
        "Скачать MP3",
        data=st.session_state.mp3_bytes,
        file_name="reading_assistant.mp3",
        mime="audio/mpeg",
    )
