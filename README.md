Audio Downloader & Converter

A simple Python script to download audio from links (e.g. YouTube), with optional conversion, normalization, and processing using FFmpeg.

---

Features

- Download best available audio using yt-dlp
- Convert audio to MP3
- Normalize audio volume
- Repeat audio (2x)
- Optional deletion of original file
- Playlist support
- Custom bitrate selection

---

Requirements

- Python 3.x
- FFmpeg installed and available in PATH
- yt-dlp

Install dependency:

pip install yt-dlp

---

Usage

Run the script:

python script.py

You will be prompted to choose:

- Convert to MP3
- Normalize audio
- Repeat audio
- Delete original file
- Download full playlist
- Select bitrate

---

Links File

Create a file named "links" in the same directory, with one URL per line:

https://www.youtube.com/watch?v=example1 <br>
https://www.youtube.com/watch?v=example2

---

How It Works

1. Reads links from the file
2. Downloads audio using yt-dlp
3. Processes audio with FFmpeg:
   - Normalization (loudnorm)
   - Repetition using filter graph
4. Converts to MP3 if enabled

---

License

This project is free to use and modify.