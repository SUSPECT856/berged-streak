"""Berger AI - Windows 8.1 uyumlu Dynamic Island esintili arayuz (Tkinter)."""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import font as tkfont

from ai_brain import AIBrain


BG = "#090f1b"
PANEL = "#101a2b"
CARD = "#17253b"
BORDER = "#2c4160"
TEXT = "#eef4ff"
MUTED = "#9aacc8"
ACCENT = "#7b9cff"
GREEN = "#83e0ba"


class BergerWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Berger AI")
        self.root.configure(bg=BG)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.geometry("360x76")
        self.expanded = False
        self.busy = False
        self.drag_origin = None
        self.results: queue.Queue[str] = queue.Queue()
        self.brain = None
        self._fonts()
        self._build_capsule()
        self._load_brain()
        self._position_capsule()
        self.root.after(120, self._poll_results)

    def _fonts(self):
        self.font_brand = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.font_body = tkfont.Font(family="Segoe UI", size=10)
        self.font_small = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.font_title = tkfont.Font(family="Segoe UI", size=16, weight="bold")

    def _build_capsule(self):
        self.outer = tk.Frame(self.root, bg=BORDER, padx=1, pady=1)
        self.outer.pack(fill="both", expand=True)
        self.surface = tk.Frame(self.outer, bg=PANEL)
        self.surface.pack(fill="both", expand=True)
        self.pill = tk.Frame(self.surface, bg="#121e31", padx=18, pady=13)
        self.pill.pack(fill="both", expand=True)
        self.pill.bind("<Button-1>", lambda _e: self.expand())
        self.pill.bind("<B1-Motion>", self._drag)
        self.pill.bind("<ButtonPress-1>", self._drag_start)
        self.brand = tk.Label(self.pill, text="✦  BERGER", bg="#121e31", fg=TEXT, font=self.font_brand)
        self.brand.pack(side="left")
        self.brand.bind("<Button-1>", lambda _e: self.expand())
        self.brand.bind("<B1-Motion>", self._drag)
        self.state = tk.Label(self.pill, text="● HAZIR", bg="#121e31", fg=GREEN, font=self.font_small)
        self.state.pack(side="right")
        self.state.bind("<Button-1>", lambda _e: self.expand())

        self.panel = tk.Frame(self.surface, bg=PANEL, padx=18, pady=14)
        head = tk.Frame(self.panel, bg=PANEL)
        head.pack(fill="x")
        tk.Label(head, text="✦  BERGER", bg=PANEL, fg=TEXT, font=self.font_brand).pack(side="left")
        tk.Button(head, text="—", command=self.collapse, bg=CARD, fg=TEXT,
                  activebackground=BORDER, activeforeground=TEXT, relief="flat",
                  bd=0, width=3, cursor="hand2").pack(side="right", padx=(5, 0))
        tk.Button(head, text="×", command=self.root.destroy, bg=CARD, fg=TEXT,
                  activebackground="#633b4b", activeforeground=TEXT, relief="flat",
                  bd=0, width=3, cursor="hand2").pack(side="right")

        hero = tk.Frame(self.panel, bg=CARD, padx=14, pady=13,
                        highlightthickness=1, highlightbackground=BORDER)
        hero.pack(fill="x", pady=(14, 10))
        tk.Label(hero, text="Merhaba. Ben Berger.", bg=CARD, fg=TEXT,
                 font=self.font_title).pack(anchor="w")
        tk.Label(hero, text="Sohbet et veya bilgisayarinda bir sey acmamı iste.",
                 bg=CARD, fg=MUTED, font=self.font_body, wraplength=470,
                 justify="left").pack(anchor="w", pady=(5, 0))

        history_wrap = tk.Frame(self.panel, bg=PANEL)
        history_wrap.pack(fill="both", expand=True)
        self.history = tk.Text(history_wrap, bg="#0d1625", fg=TEXT, insertbackground=TEXT,
                               relief="flat", wrap="word", padx=12, pady=10,
                               font=self.font_body, state="disabled",
                               highlightthickness=1, highlightbackground=BORDER)
        scroll = tk.Scrollbar(history_wrap, command=self.history.yview)
        self.history.configure(yscrollcommand=scroll.set)
        self.history.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.history.tag_configure("user", foreground="#a9c6ff", spacing1=8, spacing3=3)
        self.history.tag_configure("berger", foreground="#eaf1ff", spacing1=8, spacing3=8)
        self._append("BERGER", "Merhaba! Ben Berger. Sana nasil yardimci olabilirim?", "berger")

        quick = tk.Frame(self.panel, bg=PANEL)
        quick.pack(fill="x", pady=9)
        for caption, prompt in (("Google", "Google'ı aç"), ("YouTube", "YouTube'u aç"), ("Not Defteri", "Not Defteri'ni aç")):
            tk.Button(quick, text=caption, command=lambda p=prompt: self.send(p),
                      bg=CARD, fg=MUTED, activebackground=BORDER,
                      activeforeground=TEXT, relief="flat", bd=0,
                      padx=9, pady=6, cursor="hand2", font=self.font_small).pack(side="left", padx=(0, 6))

        compose = tk.Frame(self.panel, bg="#0d1625", padx=8, pady=7,
                           highlightthickness=1, highlightbackground=BORDER)
        compose.pack(fill="x")
        self.entry = tk.Entry(compose, bg="#0d1625", fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=self.font_body)
        self.entry.pack(side="left", fill="x", expand=True, padx=6, ipady=7)
        self.entry.insert(0, "Berger'a bir mesaj yaz...")
        self.entry.bind("<FocusIn>", self._clear_placeholder)
        self.entry.bind("<Return>", lambda _e: self.send_from_entry())
        self.send_btn = tk.Button(compose, text="➤", command=self.send_from_entry,
                                  bg="#526fca", fg="white", activebackground="#718cf0",
                                  relief="flat", bd=0, padx=12, pady=7, cursor="hand2")
        self.send_btn.pack(side="right")
        tk.Label(self.panel, text="ENTER GÖNDERİR  ·  BERGER AI",
                 bg=PANEL, fg="#647895", font=self.font_small).pack(pady=(9, 0))

    def _load_brain(self):
        try:
            self.brain = AIBrain()
            self.state.configure(text="● GEMINI HAZIR", fg=GREEN)
        except Exception as exc:
            self.brain_error = str(exc)
            self.state.configure(text="● API ANAHTARI GEREKLİ", fg="#ffc17b")

    def _position_capsule(self):
        self.root.update_idletasks()
        width = 360
        x = (self.root.winfo_screenwidth() - width) // 2
        self.root.geometry(f"{width}x76+{x}+12")

    def expand(self):
        if self.expanded:
            return
        self.expanded = True
        self.pill.pack_forget()
        self.root.geometry("560x690")
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 560) // 2
        y = max(12, (self.root.winfo_screenheight() - 690) // 2)
        self.root.geometry(f"560x690+{x}+{y}")
        self.panel.pack(fill="both", expand=True)

    def collapse(self):
        if not self.expanded:
            return
        self.expanded = False
        self.panel.pack_forget()
        self.pill.pack(fill="both", expand=True)
        self._position_capsule()

    def _drag_start(self, event):
        self.drag_origin = (event.x_root - self.root.winfo_x(),
                            event.y_root - self.root.winfo_y())

    def _drag(self, event):
        if self.drag_origin:
            self.root.geometry(f"+{event.x_root-self.drag_origin[0]}+{event.y_root-self.drag_origin[1]}")

    def _clear_placeholder(self, _event):
        if self.entry.get() == "Berger'a bir mesaj yaz...":
            self.entry.delete(0, "end")

    def _append(self, who, message, tag):
        self.history.configure(state="normal")
        self.history.insert("end", who + "\n", tag)
        self.history.insert("end", message + "\n\n")
        self.history.configure(state="disabled")
        self.history.see("end")

    def send_from_entry(self):
        message = self.entry.get().strip()
        if message == "Berger'a bir mesaj yaz...":
            return
        self.send(message)

    def send(self, message):
        message = message.strip()
        if not message or self.busy:
            return
        self.entry.delete(0, "end")
        self._append("SEN", message, "user")
        if not self.brain:
            self._append("BERGER", "Gemini baglantisi hazir degil. .env dosyasindaki GEMINI_API_KEY degerini kontrol et. " + self.brain_error, "berger")
            return
        self.busy = True
        self.send_btn.configure(state="disabled")
        self.state.configure(text="● DÜŞÜNÜYOR", fg=ACCENT)

        def work():
            try:
                answer = self.brain.reply(message)
            except Exception as exc:
                answer = "Baglanti hatasi: " + str(exc)
            self.results.put(answer)

        threading.Thread(target=work, daemon=True).start()

    def _poll_results(self):
        try:
            while True:
                answer = self.results.get_nowait()
                self.busy = False
                self.send_btn.configure(state="normal")
                self.state.configure(text="● GEMINI HAZIR", fg=GREEN)
                self._append("BERGER", answer, "berger")
        except queue.Empty:
            pass
        self.root.after(120, self._poll_results)


def run_app():
    root = tk.Tk()
    BergerWindow(root)
    root.mainloop()
