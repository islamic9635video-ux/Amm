import os
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import streamlit as st
from faster_whisper import WhisperModel

st.set_page_config(page_title="Amm Subtitle Maker", page_icon="🎬", layout="centered")

st.title("🎬 Amm Subtitle Maker")
st.caption("Free audio & video to SRT subtitles powered by Whisper AI")

st.write(
    "Upload an audio or video file. Amm will transcribe the speech and create "
    "a downloadable SRT subtitle file."
)

SUPPORTED_TYPES = [
    "mp3", "wav", "m4a", "aac", "flac", "ogg", "wma",
    "mp4", "mkv", "mov", "webm", "avi", "mpeg", "mpg"
]

LANGUAGES = {
    "Auto detect": None,
    "Bengali (বাংলা)": "bn",
    "English": "en",
    "Hindi (हिन्दी)": "hi",
    "Urdu (اردو)": "ur",
    "Arabic (العربية)": "ar",
    "Tamil (தமிழ்)": "ta",
    "Telugu (తెలుగు)": "te",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Indonesian": "id",
    "Other / Auto detect": None,
}

@st.cache_resource(show_spinner="Loading Whisper AI model (first run may take a few minutes)...")
def load_model():
    # "base" is a practical balance for free CPU hosting.
    # Change to "tiny" for lower memory use or "small" for better accuracy
    # if your server has enough RAM and processing time.
    return WhisperModel("base", device="cpu", compute_type="int8")

def srt_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours, remainder = divmod(total_ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, milliseconds = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"

def make_srt(segments) -> str:
    entries = []
    for index, segment in enumerate(segments, start=1):
        text = segment.text.strip()
        if not text:
            continue
        start = srt_timestamp(segment.start)
        end = srt_timestamp(segment.end)
        entries.append(f"{index}\n{start} --> {end}\n{text}\n")
    return "\n".join(entries)

uploaded = st.file_uploader(
    "Choose an audio or video file",
    type=SUPPORTED_TYPES,
    help="Supported: MP3, WAV, M4A, FLAC, OGG, MP4, MKV, MOV, WEBM, AVI and more."
)

language_label = st.selectbox("Spoken language", list(LANGUAGES.keys()), index=0)
model_size = st.selectbox(
    "Whisper model",
    ["base", "tiny", "small"],
    index=0,
    help="Tiny is faster; small may be more accurate but needs more memory and time."
)

if uploaded:
    size_mb = uploaded.size / (1024 * 1024)
    st.info(f"Selected: {uploaded.name} · {size_mb:.1f} MB")

    if size_mb > 200:
        st.error("This demo is limited to 200 MB per upload. Try a smaller or shorter file.")
        st.stop()

    if st.button("✨ Generate SRT subtitles", type="primary", use_container_width=True):
        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                source_path = temp_path / ("source" + Path(uploaded.name).suffix.lower())
                wav_path = temp_path / "audio_16khz_mono.wav"

                source_path.write_bytes(uploaded.getvalue())

                ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
                command = [
                    ffmpeg, "-y", "-i", str(source_path),
                    "-vn", "-ac", "1", "-ar", "16000",
                    "-c:a", "pcm_s16le", str(wav_path)
                ]

                with st.spinner("Preparing audio from your file..."):
                    result = subprocess.run(
                        command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                    )

                if result.returncode != 0 or not wav_path.exists():
                    st.error("Could not read this file. Please try another audio/video format.")
                    with st.expander("Technical details"):
                        st.code(result.stderr[-3000:])
                    st.stop()

                with st.spinner(f"Loading Whisper {model_size} model..."):
                    model = load_model() if model_size == "base" else WhisperModel(
                        model_size, device="cpu", compute_type="int8"
                    )

                language_code = LANGUAGES[language_label]
                with st.spinner("Whisper is listening and creating subtitles. This may take a while..."):
                    segments, info = model.transcribe(
                        str(wav_path),
                        language=language_code,
                        task="transcribe",
                        vad_filter=True,
                        beam_size=5
                    )
                    segment_list = list(segments)
                    srt_text = make_srt(segment_list)

                if not srt_text.strip():
                    st.warning("No speech was detected. Try another file or check the selected language.")
                    st.stop()

                detected = info.language or "unknown"
                st.success(f"Subtitle generation complete! Detected language: {detected}")
                st.text_area("SRT preview", srt_text, height=300)

                original_stem = Path(uploaded.name).stem
                st.download_button(
                    "⬇️ Download SRT file",
                    data=srt_text.encode("utf-8-sig"),
                    file_name=f"{original_stem}.srt",
                    mime="application/x-subrip",
                    type="primary",
                    use_container_width=True
                )

        except Exception as exc:
            st.error("Something went wrong while generating subtitles.")
            st.exception(exc)

st.divider()
st.caption("Amm Subtitle Maker · Free Whisper AI · No API key required")
st.caption("Privacy note: Files are processed by the app server. Do not upload private or sensitive recordings to a public demo.")
