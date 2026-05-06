# 🎬 Play in VLC

> Play YouTube videos directly in VLC Media Player — **no ads, no browser, in your desired quality** (up to 4K).

---

## ✨ Features

- 🔗 Paste any YouTube URL and play it instantly in VLC
- 🎯 Choose your preferred quality — **4K, 1440p, 1080p, 720p, 480p, 360p**, or Best Available
- 🔇 **Zero ads** — streams directly via yt-dlp, bypassing the browser entirely
- ⚡ Separate video + audio streams merged in real-time using ffmpeg
- 🖥️ Clean dark-themed GUI built with Python's built-in `tkinter`
- ✅ Startup dependency check — warns you if yt-dlp, VLC, or ffmpeg is missing

---

## 🛠️ Dependencies

Make sure these are installed before running the app:

| Tool | Purpose | Install |
|------|---------|---------|
| [VLC Media Player](https://www.videolan.org/) | Plays the video stream | `winget install VideoLAN.VLC` |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Extracts YouTube stream URLs | `pip install yt-dlp` |
| [ffmpeg](https://ffmpeg.org/) | Merges video + audio for high quality | `winget install ffmpeg` |

> The app checks for all three on startup and tells you which ones are missing.

---

## 🚀 Getting Started

### Option 1 — Run the `.exe` (No Python needed)

1. Go to [Releases](https://github.com/GaganKumarSingh-Dev/Play_in_VLC/releases)
2. Download `YT-VLC.exe`
3. Double-click and run

> Make sure VLC, yt-dlp, and ffmpeg are still installed on your system.

---

### Option 2 — Run from source

**1. Clone the repo**
```bash
git clone https://github.com/GaganKumarSingh-Dev/Play_in_VLC.git
cd Play_in_VLC
```

**2. Install yt-dlp**
```bash
pip install yt-dlp
```

**3. Run the app**
```bash
python yt_vlc.py
```

---

## 🧪 Build `.exe` yourself

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "YT-VLC" yt_vlc.py
```

Output will be in the `dist/` folder.

---

## 🎮 How to Use

1. Launch the app
2. Paste a YouTube video URL into the input field
3. Select your desired quality from the dropdown
4. Click **▶ Play**
5. VLC opens automatically and starts streaming

---

## 🏗️ How It Works

```
YouTube URL
    │
    ▼
yt-dlp extracts stream URLs (video + audio separately)
    │
    ▼
App passes video URL + audio URL to VLC via --input-slave
    │
    ▼
VLC plays the stream in real-time (no download needed)
```

High quality streams (1080p+) on YouTube have separate video and audio tracks. ffmpeg enables yt-dlp to resolve both, and VLC muxes them together on the fly.

---

## 📁 Project Structure

```
Play_in_VLC/
├── yt_vlc.py          # Main application source
├── YT-VLC.spec        # PyInstaller build spec
├── build/             # PyInstaller build artifacts
└── dist/              # Compiled .exe output
```

---

## 👨‍💻 Author

**Gagan Kumar Singh**
- GitHub: [@GaganKumarSingh-Dev](https://github.com/GaganKumarSingh-Dev)

---


## 📄 License

This project is open source and available under the [MIT License](LICENSE).
