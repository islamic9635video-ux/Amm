# AI SRT Maker (বাংলা)

## কী আছে
- MP3/WAV/M4A অডিও এবং MP4/WEBM ভিডিও আপলোড
- Faster-Whisper দিয়ে স্বয়ংক্রিয় speech-to-text
- শব্দের timestamp ব্যবহার করে ছোট subtitle segment
- সাবটাইটেল এডিট ও SRT ডাউনলোড
- মোবাইল-উপযোগী ওয়েব ইন্টারফেস

## চালানোর নিয়ম
এটি একটি starter web app; চালাতে কম্পিউটার বা hosting server লাগবে। শুধু HTML ফাইল খুললে AI transcription চলবে না।

1. Python 3.10 বা নতুন সংস্করণ ইনস্টল করুন।
2. এই ফোল্ডারে Terminal/Command Prompt খুলুন।
3. চালান:
   `pip install -r requirements.txt`
4. চালান:
   `uvicorn app:app --host 0.0.0.0 --port 8000`
5. একই কম্পিউটারে `http://127.0.0.1:8000` খুলুন। একই Wi-Fi-তে ফোন থেকে ব্যবহার করতে কম্পিউটারের local IP-তে `:8000` যোগ করুন।

প্রথমবার Whisper model ডাউনলোড হবে, তাই ইন্টারনেট ও কিছু সময় লাগবে। `small` মডেল ডিফল্ট; কম শক্তির কম্পিউটারে `WHISPER_MODEL=base` সেট করতে পারেন।

## গুরুত্বপূর্ণ
- Public website করতে হলে HTTPS, login/rate limit, upload size limit, temporary file cleanup, এবং নিরাপদ hosting যোগ করুন।
- ব্যক্তিগত বা সংবেদনশীল অডিও অচেনা সার্ভারে আপলোড করবেন না।
- AI transcription-এ ভুল হতে পারে; SRT প্রকাশের আগে ভিডিও চালিয়ে timing ও বানান যাচাই করুন।
- এটি production-ready hosted service নয়; এটি চালানোর মতো starter project।
