"""Berger AI - Windows 8.1 için profesyonel, Dynamic Island esintili masaüstü."""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import font as tkfont

from ai_brain import AIBrain

BG = "#080D18"
SURFACE = "#111B2B"
SURFACE_2 = "#17243A"
BORDER = "#263957"
TEXT = "#F2F6FF"
MUTED = "#91A2BE"
BLUE = "#7898FF"
GREEN = "#6FE0B2"


class BergerWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Berger AI")
        self.root.configure(bg=BG)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.expanded = False
        self.busy = False
        self.drag_origin = None
        self.results = queue.Queue()
        self.brain = None
        self._fonts()
        self._build()
        self._load_brain()
        self.collapse()
        self.root.after(100, self._poll)

    def _fonts(self):
        self.f_brand = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_body = tkfont.Font(family="Segoe UI", size=10)
        self.f_small = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.f_title = tkfont.Font(family="Segoe UI", size=18, weight="bold")

    def _button(self, parent, label, command, bg=SURFACE_2, fg=TEXT, padx=12):
        return tk.Button(parent, text=label, command=command, bg=bg, fg=fg,
                         activebackground=BORDER, activeforeground=TEXT,
                         relief="flat", bd=0, padx=padx, pady=7,
                         cursor="hand2", font=self.f_small)

    def _build(self):
        self.shell = tk.Frame(self.root, bg=BORDER, padx=1, pady=1)
        self.shell.pack(fill="both", expand=True)
        self.base = tk.Frame(self.shell, bg=BG)
        self.base.pack(fill="both", expand=True)

        self.pill = tk.Frame(self.base, bg="#111B2B", padx=18, pady=13)
        self.pill.pack(fill="both", expand=True)
        for widget in (self.pill,):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag)
            widget.bind("<Double-Button-1>", lambda _e: self.expand())
        self.logo = tk.Label(self.pill, text="✦", bg="#111B2B", fg=BLUE, font=("Segoe UI", 17, "bold"))
        self.logo.pack(side="left", padx=(0, 9))
        self.brand = tk.Label(self.pill, text="BERGER", bg="#111B2B", fg=TEXT, font=self.f_brand)
        self.brand.pack(side="left")
        self.status = tk.Label(self.pill, text="● HAZIR", bg="#111B2B", fg=GREEN, font=self.f_small)
        self.status.pack(side="right")
        for w in (self.logo, self.brand, self.status):
            w.bind("<Button-1>", lambda _e: self.expand())

        self.panel = tk.Frame(self.base, bg=BG, padx=20, pady=16)
        header = tk.Frame(self.panel, bg=BG)
        header.pack(fill="x")
        left = tk.Frame(header, bg=BG)
        left.pack(side="left")
        tk.Label(left, text="✦", bg=BG, fg=BLUE, font=("Segoe UI", 20, "bold")).pack(side="left", padx=(0, 8))
        names = tk.Frame(left, bg=BG)
        names.pack(side="left")
        tk.Label(names, text="BERGER AI", bg=BG, fg=TEXT, font=self.f_brand).pack(anchor="w")
        tk.Label(names, text="PERSONAL DESKTOP ASSISTANT", bg=BG, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))
        self._button(header, "×", self.root.destroy, bg="#382638", padx=12).pack(side="right")
        self._button(header, "—", self.collapse, padx=12).pack(side="right", padx=(0, 7))

        hero = tk.Frame(self.panel, bg=SURFACE, padx=17, pady=15,
                        highlightthickness=1, highlightbackground=BORDER)
        hero.pack(fill="x", pady=(18, 12))
        tk.Label(hero, text="Merhaba, ben Berger.", bg=SURFACE, fg=TEXT,
                 font=self.f_title).pack(anchor="w")
        tk.Label(hero, text="Ne yapmak istersin? Sana yardımcı olmaya hazırım.",
                 bg=SURFACE, fg=MUTED, font=self.f_body).pack(anchor="w", pady=(5, 0))

        section = tk.Frame(self.panel, bg=BG)
        section.pack(fill="x", pady=(0, 7))
        tk.Label(section, text="SOHBET", bg=BG, fg=MUTED,
                 font=self.f_small).pack(side="left")
        self.model_label = tk.Label(section, text="AKILLI MODEL SEÇİMİ", bg=BG,
                                    fg=BLUE, font=("Segoe UI", 7, "bold"))
        self.model_label.pack(side="right")

        history_box = tk.Frame(self.panel, bg=SURFACE, padx=1, pady=1)
        history_box.pack(fill="both", expand=True)
        self.history = tk.Text(history_box, bg="#0C1422", fg=TEXT, insertbackground=TEXT,
                               relief="flat", wrap="word", padx=15, pady=14,
                               font=self.f_body, state="disabled", spacing1=3,
                               spacing3=7, highlightthickness=0)
        scrollbar = tk.Scrollbar(history_box, command=self.history.yview,
                                 bg=SURFACE, troughcolor=BG, relief="flat")
        self.history.configure(yscrollcommand=scrollbar.set)
        self.history.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.history.tag_configure("user", foreground="#AFC5FF", font=("Segoe UI", 9, "bold"))
        self.history.tag_configure("berger", foreground=TEXT, font=("Segoe UI", 9, "bold"))
        self.history.tag_configure("body", foreground="#D5DEEF")
        self._append("BERGER", "Merhaba! Ben Berger. İstersen sohbet edebilir, istersen bilgisayarında uygulama açmamı isteyebilirsin.")
        
        quick = tk.Frame(self.panel, bg=BG)
        quick.pack(fill="x", pady=10)
        tk.Label(quick, text="HIZLI KOMUTLAR", bg=BG, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(side="left", padx=(0, 9))
        for caption, prompt in (("Google", "Google'ı aç"), ("YouTube", "YouTube'u aç"),
                                ("Not Defteri", "Not Defteri'ni aç")):
            self._button(quick, caption, lambda p=prompt: self.send(p), padx=9).pack(side="left", padx=(0, 6))

        composer = tk.Frame(self.panel, bg=SURFACE_2, padx=9, pady=8,
                            highlightthickness=1, highlightbackground=BORDER)
        composer.pack(fill="x")
        self.entry = tk.Entry(composer, bg=SURFACE_2, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=self.f_body)
        self.entry.pack(side="left", fill="x", expand=True, padx=8, ipady=8)
        self.entry.configure(takefocus=True, state="normal", cursor="xterm")
        self.placeholder = "Berger'a mesaj yaz..."
        self.entry.insert(0, self.placeholder)
        self.entry.bind("<FocusIn>", self._clear_placeholder)
        # Windows 8.1 + borderless Tk windows can lose keyboard focus after
        # changing geometry. Refocus on mouse release without blocking the click.
        self.entry.bind("<ButtonRelease-1>", self._focus_input)
        self.entry.bind("<Return>", lambda _e: self.send_from_entry())
        self.send_btn = tk.Button(composer, text="➤", command=self.send_from_entry,
                                  bg="#526FCB", fg="white", activebackground=BLUE,
                                  activeforeground="white", relief="flat", bd=0,
                                  padx=15, pady=8, cursor="hand2", font=self.f_brand)
        self.send_btn.pack(side="right")
        tk.Label(self.panel, text="ENTER  GÖNDER  •  ESC  KÜÇÜLT",
                 bg=BG, fg="#637895", font=("Segoe UI", 7, "bold")).pack(pady=(10, 0))
        self.root.bind("<Escape>", lambda _e: self.collapse())

    def _load_brain(self):
        try:
            self.brain = AIBrain()
            self.status.configure(text="● ÇEVRİMİÇİ", fg=GREEN)
        except Exception as exc:
            self.brain_error = str(exc)
            self.status.configure(text="● API ANAHTARI GEREKLİ", fg="#FFC27A")

    def _append(self, who, message):
        self.history.configure(state="normal")
        tag = "user" if who == "SEN" else "berger"
        self.history.insert("end", who + "\n", tag)
        self.history.insert("end", message + "\n\n", "body")
        self.history.configure(state="disabled")
        self.history.see("end")

    def _clear_placeholder(self, _event):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, "end")

    def _focus_input(self, _event=None):
        if not self.expanded:
            return
        try:
            self.root.lift()
            self.root.focus_force()
            self.entry.configure(state="normal")
            self.entry.focus_force()
        except tk.TclError:
            pass

    def _drag_start(self, event):
        self.drag_origin = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def _drag(self, event):
        if self.drag_origin and not self.expanded:
            self.root.geometry("+%d+%d" % (event.x_root-self.drag_origin[0], event.y_root-self.drag_origin[1]))

    def expand(self):
        if self.expanded:
            return
        self.expanded = True
        # Use a normal Windows top-level window while chatting. Borderless
        # always-on-top Tk windows can fail to receive keyboard focus on Win 8.1.
        self.root.overrideredirect(False)
        self.pill.pack_forget()
        width, height = 610, 700
        x = max(0, (self.root.winfo_screenwidth()-width)//2)
        y = max(0, (self.root.winfo_screenheight()-height)//2)
        self.root.geometry("%dx%d+%d+%d" % (width, height, x, y))
        self.panel.pack(fill="both", expand=True)
        self.root.update_idletasks()
        self.root.after(80, self._focus_input)
        self.root.after(300, self._focus_input)

    def collapse(self):
        self.expanded = False
        self.panel.pack_forget()
        self.root.overrideredirect(True)
        self.pill.pack(fill="both", expand=True)
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()-360)//2
        self.root.geometry("360x68+%d+10" % x)

    def send_from_entry(self):
        value = self.entry.get().strip()
        if value == self.placeholder:
            return
        self.send(value)

    def send(self, message):
        message = message.strip()
        if not message or self.busy:
            return
        self.entry.delete(0, "end")
        self._append("SEN", message)
        if not self.brain:
            self._append("BERGER", "Gemini bağlantısı hazır değil. .env dosyasındaki GEMINI_API_KEY değerini kontrol et. " + self.brain_error)
            return
        self.busy = True
        self.send_btn.configure(state="disabled")
        self.status.configure(text="● İŞLENİYOR", fg=BLUE)
        self.model_label.configure(text="İSTEK ANALİZ EDİLİYOR")

        def worker():
            try:
                answer = self.brain.reply(message)
                used_model = self.brain.last_model
                self.results.put((answer, used_model))
            except Exception as exc:
                self.results.put(("Bir hata oluştu: " + str(exc), ""))
        threading.Thread(target=worker, daemon=True).start()

    def _poll(self):
        try:
            while True:
                answer, model = self.results.get_nowait()
                self.busy = False
                self.send_btn.configure(state="normal")
                self.status.configure(text="● ÇEVRİMİÇİ", fg=GREEN)
                self.model_label.configure(text=("MODEL: " + model.upper()) if model else "YEREL İŞLEM")
                self._append("BERGER", answer)
        except queue.Empty:
            pass
        self.root.after(100, self._poll)


def run_app():
    root = tk.Tk()
    BergerWindow(root)
    root.mainloop()
