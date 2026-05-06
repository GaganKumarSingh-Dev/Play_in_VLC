import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import shutil
import sys

# ── Config ──────────────────────────────────────────────────────────────────
BG       = "#0e0e0e"
CARD     = "#181818"
BORDER   = "#2a2a2a"
ACCENT   = "#ff4444"
ACCENT2  = "#ff6b35"
FG       = "#f0f0f0"
FG_DIM   = "#888888"
FONT_H   = ("Georgia", 26, "bold")
FONT_LBL = ("Consolas", 10)
FONT_BTN = ("Georgia", 14, "bold")
FONT_SML = ("Consolas", 9)

QUALITIES = ["4K (2160p)", "1440p", "1080p", "720p", "480p", "360p", "Best Available"]
ITAG_MAP = {
    "4K (2160p)":    "bestvideo[height<=2160]+bestaudio/best[height<=2160]",
    "1440p":         "bestvideo[height<=1440]+bestaudio/best[height<=1440]",
    "1080p":         "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "720p":          "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "480p":          "bestvideo[height<=480]+bestaudio/best[height<=480]",
    "360p":          "bestvideo[height<=360]+bestaudio/best[height<=360]",
    "Best Available":"bestvideo+bestaudio/best",
}
# ────────────────────────────────────────────────────────────────────────────


VLC_PATHS = [
    r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
]

def find_vlc():
    found = shutil.which("vlc")
    if found:
        return found
    import os
    for p in VLC_PATHS:
        if os.path.isfile(p):
            return p
    return None

def check_deps():
    missing = []
    if not shutil.which("yt-dlp"):
        missing.append("yt-dlp")
    if not find_vlc():
        missing.append("vlc")
    if not shutil.which("ffmpeg"):
        missing.append("ffmpeg")
    return missing


def get_stream_urls(yt_url, quality_fmt):
    """Run yt-dlp -g and return (video_url, audio_url) or (combined_url, None)."""
    result = subprocess.run(
        ["yt-dlp", "-g", "-f", quality_fmt, yt_url],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "yt-dlp failed")
    lines = [l.strip() for l in result.stdout.strip().splitlines() if l.strip()]
    if len(lines) >= 2:
        return lines[0], lines[1]   # separate video + audio (ffmpeg available)
    return lines[0], None           # combined stream


def open_in_vlc(video_url, audio_url=None):
    """Launch VLC. With ffmpeg, pass both streams; VLC handles muxing via --input-slave."""
    vlc_path = find_vlc()
    cmd = [vlc_path, video_url]
    if audio_url:
        # VLC's --input-slave plays the audio track alongside the video stream
        cmd += [f"--input-slave={audio_url}"]
    subprocess.Popen(cmd)


# ── App ──────────────────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YT → VLC")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._build_ui()
        self._center()
        self.after(300, self._startup_dep_check)

    def _startup_dep_check(self):
        missing = check_deps()
        if missing:
            names = ", ".join(missing)
            self.status_var.set(f"⚠️  Missing: {names} — see warning for install instructions.")
            messagebox.showwarning(
                "Missing Dependencies",
                f"The following dependencies were not found:\n\n"
                + "\n".join(f"  ✗  {m}" for m in missing)
                + "\n\n── Install commands ──\n"
                "  yt-dlp :  pip install yt-dlp\n"
                "  vlc    :  winget install VideoLAN.VLC\n"
                "  ffmpeg :  winget install ffmpeg"
            )
        else:
            self.status_var.set("✅  All dependencies found. Ready.")

    def _center(self):
        self.update_idletasks()
        w, h = 620, 400
        x = (self.winfo_screenwidth()  - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # ── outer frame with border glow ──
        outer = tk.Frame(self, bg=ACCENT, padx=1, pady=1)
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        inner = tk.Frame(outer, bg=CARD, padx=36, pady=30)
        inner.pack(fill="both", expand=True)

        # ── title ──
        title = tk.Label(inner, text="Play YT videos in VLC",
                         font=FONT_H, bg=CARD, fg=FG)
        title.pack(pady=(0, 28))

        # ── URL input ──
        url_frame = tk.Frame(inner, bg=BORDER, padx=1, pady=1)
        url_frame.pack(fill="x")

        url_inner = tk.Frame(url_frame, bg="#1f1f1f")
        url_inner.pack(fill="x")

        self.url_var = tk.StringVar()
        self.url_entry = tk.Entry(
            url_inner, textvariable=self.url_var,
            font=("Consolas", 12), bg="#1f1f1f", fg=FG_DIM,
            insertbackground=ACCENT, relief="flat",
            bd=0, highlightthickness=0
        )
        self.url_entry.insert(0, "Paste YouTube URL here...")
        self.url_entry.pack(fill="x", ipady=14, ipadx=14)
        self.url_entry.bind("<FocusIn>",  self._clear_placeholder)
        self.url_entry.bind("<FocusOut>", self._add_placeholder)

        # ── bottom row ──
        row = tk.Frame(inner, bg=CARD)
        row.pack(fill="x", pady=(24, 0))

        # quality selector
        ql = tk.Frame(row, bg=CARD)
        ql.pack(side="left")

        tk.Label(ql, text="Select Quality:", font=FONT_LBL,
                 bg=CARD, fg=FG_DIM).pack(anchor="w", pady=(0, 6))

        self.quality_var = tk.StringVar(value="Best Available")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TCombobox",
            fieldbackground="#1f1f1f", background="#1f1f1f",
            foreground=FG, arrowcolor=ACCENT,
            bordercolor=BORDER, lightcolor=BORDER,
            darkcolor=BORDER, relief="flat")
        style.map("Dark.TCombobox",
            fieldbackground=[("readonly","#1f1f1f")],
            background=[("readonly","#1f1f1f")])

        self.combo = ttk.Combobox(
            ql, textvariable=self.quality_var,
            values=QUALITIES, state="readonly",
            style="Dark.TCombobox", width=16,
            font=("Consolas", 11)
        )
        self.combo.pack()

        # play button
        self.play_btn = tk.Button(
            row, text="▶  Play",
            font=FONT_BTN, bg=ACCENT, fg=FG,
            activebackground=ACCENT2, activeforeground=FG,
            relief="flat", bd=0, padx=28, pady=14,
            cursor="hand2", command=self._on_play
        )
        self.play_btn.pack(side="right")

        # ── status bar ──
        self.status_var = tk.StringVar(value="Ready.")
        status = tk.Label(inner, textvariable=self.status_var,
                          font=FONT_SML, bg=CARD, fg=FG_DIM, anchor="w")
        status.pack(fill="x", pady=(18, 0))

    # ── placeholder helpers ──────────────────────────────────────────────────
    def _clear_placeholder(self, _):
        if self.url_entry.get() == "Paste YouTube URL here...":
            self.url_entry.delete(0, "end")
            self.url_entry.config(fg=FG)

    def _add_placeholder(self, _):
        if not self.url_entry.get().strip():
            self.url_entry.insert(0, "Paste YouTube URL here...")
            self.url_entry.config(fg=FG_DIM)

    # ── play logic ───────────────────────────────────────────────────────────
    def _on_play(self):
        url = self.url_var.get().strip()
        if not url or url == "Paste YouTube URL here...":
            messagebox.showwarning("No URL", "Please paste a YouTube URL first.")
            return

        quality_label = self.quality_var.get()
        fmt = ITAG_MAP.get(quality_label, "bestvideo+bestaudio/best")

        self.play_btn.config(state="disabled", text="Loading…")
        self.status_var.set(f"⏳  Fetching stream for {quality_label}…")
        self.update_idletasks()

        threading.Thread(target=self._fetch_and_play,
                         args=(url, fmt, quality_label),
                         daemon=True).start()

    def _fetch_and_play(self, url, fmt, label):
        try:
            self.status_var.set("⏳  Running yt-dlp (ffmpeg merging enabled)…")
            video_url, audio_url = get_stream_urls(url, fmt)
            self.status_var.set(f"✅  Got stream ({label}) — launching VLC…")
            open_in_vlc(video_url, audio_url)
            self.after(2000, lambda: self.status_var.set("✅  VLC launched! Enjoy."))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, lambda: self.status_var.set("❌  Failed. Check the URL or your connection."))
        finally:
            self.after(0, lambda: self.play_btn.config(state="normal", text="▶  Play"))


if __name__ == "__main__":
    app = App()
    app.mainloop()
