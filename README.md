# Amm Subtitle Maker

Free audio/video-to-SRT subtitle maker powered by Faster-Whisper.

## Features
- Upload audio or video files.
- Extract audio from video using FFmpeg.
- Transcribe speech with Whisper AI.
- Auto-detect language or choose Bengali, English, Hindi, Urdu, Arabic and others.
- Preview and download an `.srt` subtitle file.
- No OpenAI API key required.

## Run locally

Python 3.10 or 3.11 is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux / macOS**
```bash
source .venv/bin/activate
```

Install dependencies and start:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown in the terminal (usually `http://localhost:8501`).

The first run downloads the selected Whisper model. This needs an internet connection.
No API key is needed. Processing uses the CPU and may be slow for long files.

## Deploy free with Streamlit Community Cloud

1. Create a GitHub repository named `Amm` (or use your existing repository).
2. Upload `app.py`, `requirements.txt`, and `README.md` to the repository root.
3. Commit the files to the `main` branch.
4. Sign in at https://share.streamlit.io/ with GitHub.
5. Choose **Create app** and select your repository, branch `main`, and main file path `app.py`.
6. Deploy. The first startup can take several minutes while packages and the Whisper model are downloaded.

## Notes and limits
- Streamlit Community Cloud resources are limited. Large or long recordings may be slow or may exceed available memory/runtime.
- The app currently limits an individual upload to 200 MB.
- For better speed, use `tiny`; for a balance, use `base`. `small` may improve accuracy but needs more resources.
- Files are processed on the server running the app. Avoid uploading sensitive recordings to a public deployment.
streamlit>=1.40,<2
faster-whisper==1.1.1
av<19
imageio-ffmpeg>=0.5.1
