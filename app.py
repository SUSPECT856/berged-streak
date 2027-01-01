"""Berger AI - Windows 8.1 için yeniden tasarlanmış masaüstü asistanı."""
from __future__ import annotations

import queue
import re
import time
import threading
import tkinter as tk
from tkinter import font as tkfont

from ai_brain import AIBrain
from computer_control import capture_screen, available as computer_available, is_control_command, is_desktop_task

BG = "#080D18"
PANEL = "#0D1727"
SURFACE = "#111F33"
SURFACE_2 = "#172840"
BORDER = "#263A57"
TEXT = "#F1F5FD"
MUTED = "#91A4C1"
BLUE = "#7C9CFF"
GREEN = "#69DDB0"
PURPLE = "#B69BFF"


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
        self.brain_error = ""
        self._fonts()
        self._build()
        self._load_brain()
        self.collapse()
        self.root.bind("<Escape>", lambda _e: self.collapse() if self.expanded else None)
        self.root.after(100, self._poll)

    def _fonts(self):
        self.f_brand = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.f_body = tkfont.Font(family="Segoe UI", size=10)
        self.f_small = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.f_title = tkfont.Font(family="Segoe UI", size=19, weight="bold")
        self.f_message = tkfont.Font(family="Segoe UI", size=10)

    def _button(self, parent, label, command, bg=SURFACE_2, fg=TEXT, padx=12, pady=8):
        return tk.Button(
            parent, text=label, command=command, bg=bg, fg=fg,
            activebackground=BORDER, activeforeground=TEXT,
            relief="flat", bd=0, padx=padx, pady=pady,
            cursor="hand2", font=self.f_small, highlightthickness=0,
        )

    def _build(self):
        self.shell = tk.Frame(self.root, bg=BORDER, padx=1, pady=1)
        self.shell.pack(fill="both", expand=True)
        self.base = tk.Frame(self.shell, bg=BG)
        self.base.pack(fill="both", expand=True)

        # Compact floating capsule.
        self.pill = tk.Frame(self.base, bg="#111B2B", padx=18, pady=12)
        self.pill.pack(fill="both", expand=True)
        self.pill.bind("<ButtonPress-1>", self._drag_start)
        self.pill.bind("<B1-Motion>", self._drag)
        self.pill.bind("<Double-Button-1>", lambda _e: self.expand())
        self.logo = tk.Label(self.pill, text="✦", bg="#111B2B", fg=BLUE, font=("Segoe UI", 18, "bold"))
        self.logo.pack(side="left", padx=(0, 10))
        self.brand = tk.Label(self.pill, text="BERGER", bg="#111B2B", fg=TEXT, font=self.f_brand)
        self.brand.pack(side="left")
        self.pill_hint = tk.Label(self.pill, text="YARDIMA HAZIR", bg="#111B2B", fg=MUTED, font=self.f_small)
        self.pill_hint.pack(side="left", padx=(12, 0))
        self.status = tk.Label(self.pill, text="● HAZIR", bg="#111B2B", fg=GREEN, font=self.f_small)
        self.status.pack(side="right", padx=(8, 0))
        self.pill_entry = tk.Entry(self.pill, bg="#1A2940", fg=TEXT, insertbackground=TEXT,
                                   relief="flat", font=self.f_body, width=30,
                                   highlightthickness=1, highlightbackground=BORDER)
        self.pill_entry.pack(side="left", fill="x", expand=True, padx=(14, 6), ipady=7)
        self.pill_entry.insert(0, "Berger'a bir şey söyle...")
        self.pill_entry.bind("<FocusIn>", self._clear_pill_placeholder)
        self.pill_entry.bind("<Return>", lambda _e: self.send_from_pill())
        self.pill_send = tk.Button(self.pill, text="➤", command=self.send_from_pill,
                                   bg="#526FCB", fg="white", activebackground=BLUE,
                                   relief="flat", bd=0, padx=10, pady=6, cursor="hand2")
        self.pill_send.pack(side="right")
        for widget in (self.logo, self.brand, self.pill_hint, self.status):
            widget.bind("<Button-1>", lambda _e: self.expand())
        self._animate_capsule()

        # Expanded application window.
        self.panel = tk.Frame(self.base, bg=BG, padx=18, pady=15)
        header = tk.Frame(self.panel, bg=BG)
        header.pack(fill="x", pady=(0, 13))
        identity = tk.Frame(header, bg=BG)
        identity.pack(side="left")
        tk.Label(identity, text="✦", bg=BG, fg=BLUE, font=("Segoe UI", 23, "bold")).pack(side="left", padx=(0, 9))
        titlebox = tk.Frame(identity, bg=BG)
        titlebox.pack(side="left")
        tk.Label(titlebox, text="BERGER AI", bg=BG, fg=TEXT, font=self.f_brand).pack(anchor="w")
        tk.Label(titlebox, text="PERSONAL DESKTOP ASSISTANT", bg=BG, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w", pady=(2, 0))
        self._button(header, "×", self.root.destroy, bg="#392535", padx=13).pack(side="right")
        self._button(header, "—", self.collapse, padx=13).pack(side="right", padx=(0, 7))

        body = tk.Frame(self.panel, bg=BG)
        body.pack(fill="both", expand=True)

        # Sidebar.
        self.sidebar = tk.Frame(body, bg=PANEL, width=184, padx=12, pady=14,
                                highlightthickness=1, highlightbackground=BORDER)
        self.sidebar.pack(side="left", fill="y", padx=(0, 12))
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="ÇALIŞMA ALANI", bg=PANEL, fg=MUTED,
                 font=self.f_small).pack(anchor="w", pady=(0, 13))
        self._button(self.sidebar, "＋  Yeni sohbet", self._new_chat, bg=SURFACE).pack(fill="x", pady=(0, 7))
        self._button(self.sidebar, "▣  Ekranı incele", self.analyze_screen,
                     bg="#26365A", fg="#C9D5FF").pack(fill="x", pady=4)
        tk.Label(self.sidebar, text="HIZLI ERİŞİM", bg=PANEL, fg=MUTED,
                 font=self.f_small).pack(anchor="w", pady=(22, 9))
        for caption, prompt in (
            ("Google", "Google'ı aç"),
            ("YouTube", "YouTube'u aç"),
            ("Not Defteri", "Not Defteri'ni aç"),
            ("Hesap Makinesi", "Hesap makinesini aç"),
        ):
            self._button(self.sidebar, caption, lambda p=prompt: self.send(p),
                         bg=PANEL, fg=TEXT, padx=8, pady=7).pack(fill="x", pady=2)
        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill="x", pady=15)
        tk.Label(self.sidebar, text="BİLGİSAYAR KONTROLÜ", bg=PANEL, fg=MUTED,
                 font=self.f_small).pack(anchor="w", pady=(0, 7))
        self.control_status = tk.Label(
            self.sidebar,
            text="● Fare ve klavye hazır" if computer_available() else "● Kontrol modülü kullanılamıyor",
            bg=PANEL, fg=GREEN if computer_available() else "#F0B36D",
            font=("Segoe UI", 8), justify="left", wraplength=155,
        )
        self.control_status.pack(anchor="w")
        tk.Label(self.sidebar, text="Ekran görüntüsü yalnızca\nsen istediğinde alınır.",
                 bg=PANEL, fg="#71839F", font=("Segoe UI", 8),
                 justify="left").pack(side="bottom", anchor="w")

        # Main chat column.
        main = tk.Frame(body, bg=BG)
        main.pack(side="left", fill="both", expand=True)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)
        welcome = tk.Frame(main, bg=SURFACE, padx=17, pady=14,
                           highlightthickness=1, highlightbackground=BORDER)
        welcome.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tk.Label(welcome, text="Merhaba, ben Berger.", bg=SURFACE, fg=TEXT,
                 font=self.f_title).pack(anchor="w")
        tk.Label(welcome, text="Sor, iste, bilgisayarında bir işi birlikte yapalım.",
                 bg=SURFACE, fg=MUTED, font=self.f_body).pack(anchor="w", pady=(4, 0))

        chat_head = tk.Frame(main, bg=BG)
        chat_head.grid(row=1, column=0, sticky="ew", pady=(0, 7))
        tk.Label(chat_head, text="SOHBET", bg=BG, fg=MUTED, font=self.f_small).pack(side="left")
        self.model_label = tk.Label(chat_head, text="AKILLI MODEL SEÇİMİ", bg=BG,
                                    fg=BLUE, font=("Segoe UI", 7, "bold"))
        self.model_label.pack(side="right")

        history_box = tk.Frame(main, bg=SURFACE, padx=1, pady=1)
        history_box.grid(row=2, column=0, sticky="nsew")
        self.history = tk.Text(
            history_box, bg="#0B1422", fg=TEXT, insertbackground=TEXT,
            relief="flat", wrap="word", padx=16, pady=14,
            font=self.f_message, state="disabled", spacing1=3, spacing3=8,
            highlightthickness=0, selectbackground="#334B78",
        )
        scrollbar = tk.Scrollbar(history_box, command=self.history.yview,
                                 bg=SURFACE, troughcolor=BG, relief="flat")
        self.history.configure(yscrollcommand=scrollbar.set)
        self.history.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.history.tag_configure("user", foreground="#AFC5FF", font=("Segoe UI", 9, "bold"))
        self.history.tag_configure("berger", foreground="#8EA9FF", font=("Segoe UI", 9, "bold"))
        self.history.tag_configure("body", foreground="#D9E2F2", lmargin1=2, lmargin2=2)
        self.history.tag_configure("gap", spacing3=10)
        self._append("BERGER", "Merhaba! Ben Berger. Sohbet edebilir, uygulama açabilir, fare ve klavyeyi kullanabilir veya izninle ekranını inceleyebilirim.")

        composer = tk.Frame(main, bg=SURFACE_2, padx=10, pady=8,
                            highlightthickness=1, highlightbackground=BORDER)
        composer.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        self.entry = tk.Entry(composer, bg=SURFACE_2, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=self.f_body, takefocus=True)
        self.entry.pack(side="left", fill="x", expand=True, padx=8, ipady=9)
        self.placeholder = "Berger'a mesaj yaz..."
        self.entry.insert(0, self.placeholder)
        self.entry.bind("<FocusIn>", self._clear_placeholder)
        self.entry.bind("<Return>", lambda _e: self.send_from_entry())
        self.send_btn = tk.Button(
            composer, text="Gönder  ➤", command=self.send_from_entry,
            bg="#526FCB", fg="white", activebackground=BLUE,
            activeforeground="white", relief="flat", bd=0,
            padx=15, pady=9, cursor="hand2", font=self.f_brand,
        )
        self.send_btn.pack(side="right")
        tk.Label(main, text="ENTER  GÖNDER   •   ESC  KÜÇÜLT   •   EKRAN İNCELEME: MANUEL",
                 bg=BG, fg="#637895", font=("Segoe UI", 7, "bold")).grid(row=4, column=0, sticky="ew", pady=(8, 0))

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

    def _clear_pill_placeholder(self, _event):
        if self.pill_entry.get() == "Berger'a bir şey söyle...":
            self.pill_entry.delete(0, "end")

    def send_from_pill(self):
        value = self.pill_entry.get().strip()
        if value and value != "Berger'a bir şey söyle...":
            self.pill_entry.delete(0, "end")
            self.send(value)

    def _animate_capsule(self):
        if not self.root.winfo_exists():
            return
        phase = int(time.time() * 2.2) % 4
        shades = (BLUE, "#91A9FF", "#B0BEFF", "#91A9FF")
        self.logo.configure(fg=shades[phase])
        self.root.after(260, self._animate_capsule)

    def _show_marker(self, x, y):
        """Briefly draw a click-through-style target ring at the action location."""
        try:
            marker = tk.Toplevel(self.root)
            marker.overrideredirect(True)
            marker.attributes("-topmost", True)
            marker.configure(bg="#ff00ff")
            try:
                marker.attributes("-transparentcolor", "#ff00ff")
            except Exception:
                pass
            size = 76
            marker.geometry("%dx%d+%d+%d" % (size, size, max(0, x-size//2), max(0, y-size//2)))
            canvas = tk.Canvas(marker, width=size, height=size, bg="#ff00ff",
                               highlightthickness=0, bd=0)
            canvas.pack(fill="both", expand=True)
            canvas.create_oval(7, 7, 69, 69, outline="#FF4D6D", width=4)
            canvas.create_oval(29, 29, 47, 47, outline="#FFFFFF", width=2)
            canvas.create_line(38, 0, 38, 15, fill="#FFFFFF", width=2)
            canvas.create_line(38, 61, 38, 76, fill="#FFFFFF", width=2)
            canvas.create_line(0, 38, 15, 38, fill="#FFFFFF", width=2)
            canvas.create_line(61, 38, 76, 38, fill="#FFFFFF", width=2)
            marker.after(1100, marker.destroy)
        except Exception:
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
        self.root.overrideredirect(False)
        self.pill.pack_forget()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        width, height = min(980, sw - 36), min(760, sh - 70)
        x, y = max(0, (sw-width)//2), max(0, (sh-height)//2)
        self.root.geometry("%dx%d+%d+%d" % (width, height, x, y))
        self.panel.pack(fill="both", expand=True)
        self.root.update_idletasks()
        self.root.lift()
        self.root.after(120, self.entry.focus_set)

    def collapse(self):
        self.expanded = False
        self.panel.pack_forget()
        self.root.overrideredirect(True)
        self.pill.pack(fill="both", expand=True)
        self.root.update_idletasks()
        x = max(0, (self.root.winfo_screenwidth()-360)//2)
        self.root.geometry("650x66+%d+10" % x)

    def _new_chat(self):
        self.history.configure(state="normal")
        self.history.delete("1.0", "end")
        self.history.configure(state="disabled")
        if self.brain:
            self.brain.history = []
        self._append("BERGER", "Yeni sohbet başladı. Sana nasıl yardımcı olayım?")

    def send_from_entry(self):
        value = self.entry.get().strip()
        if value == self.placeholder:
            return
        self.send(value)

    def _set_busy(self, value):
        self.busy = value
        self.send_btn.configure(state="disabled" if value else "normal")
        self.status.configure(text="● ÇALIŞIYOR" if value else "● ÇEVRİMİÇİ",
                              fg=BLUE if value else GREEN)
        if hasattr(self, "pill_hint"):
            self.pill_hint.configure(text="İŞLEM YAPIYORUM" if value else "YARDIMA HAZIR")

    def send(self, message):
        message = message.strip()
        if not message or self.busy:
            return
        if any(word in message.lower() for word in ("ekranimi incele", "ekranımı incele", "ekranimi gor", "ekranımı gör", "ekrana bak")):
            self.analyze_screen(message)
            self.entry.delete(0, "end")
            return
        self.entry.delete(0, "end")
        if hasattr(self, "pill_entry"):
            self.pill_entry.delete(0, "end")
        self._append("SEN", message)
        if not self.brain:
            self._append("BERGER", "Gemini bağlantısı hazır değil. .env dosyasındaki GEMINI_API_KEY değerini kontrol et. " + self.brain_error)
            return
        self._set_busy(True)
        self.model_label.configure(text="İSTEK ANALİZ EDİLİYOR")
        # Yield focus to the app behind Berger before sending mouse/keyboard input.
        keep_capsule_visible = is_control_command(message) or is_desktop_task(message)
        if keep_capsule_visible:
            if self.expanded:
                self.collapse()
            self.root.attributes("-topmost", True)

        def worker():
            try:
                if keep_capsule_visible:
                    time.sleep(0.45)
                lower = message.lower()
                target_match = re.search(
                    r"ekrandaki\s+(.+?)\s+(?:butonuna|dugmesine|düğmesine|simgeye|simgesine|sekmesine|ogesine|öğesine)?\s*t[ıi]kla",
                    message, re.IGNORECASE,
                )
                if target_match:
                    image = capture_screen()
                    answer = self.brain.click_screen_target(image, target_match.group(1).strip())
                elif is_desktop_task(message):
                    image = capture_screen()
                    answer = self.brain.perform_desktop_task(
                        image, message,
                        marker_callback=lambda x, y: self.root.after(0, lambda: self._show_marker(x, y)),
                        progress_callback=lambda status: self.root.after(
                            0, lambda value=status: self.pill_hint.configure(text=value[:24])
                        )
                    )
                elif any(word in lower for word in ("ekranimi incele", "ekranımı incele", "ekranimi gor", "ekranımı gör", "ekrana bak")):
                    image = capture_screen()
                    answer = self.brain.analyze_screen(image, message)
                else:
                    answer = self.brain.reply(message)
                self.results.put((answer, self.brain.last_model, None))
            except Exception as exc:
                self.results.put(("", "", str(exc)))
        threading.Thread(target=worker, daemon=True).start()

    def analyze_screen(self, question="Ekranımda ne olduğunu açık ve kısa şekilde anlat."):
        if self.busy:
            return
        if not self.brain:
            self._append("BERGER", "Ekran analizi için önce .env dosyasına Gemini API anahtarını eklemelisin.")
            return
        if not computer_available():
            self._append("BERGER", "Ekran yakalama bu bilgisayarda kullanılamıyor. Gerekli modül kurulu değil.")
            return
        self._append("SEN", question)
        self._set_busy(True)
        self.model_label.configure(text="EKRAN GÖRÜNTÜSÜ ANALİZ EDİLİYOR")
        # Keep the compact Dynamic Island visible during screen analysis too.
        if self.expanded:
            self.collapse()
        self.root.attributes("-topmost", True)

        def worker():
            try:
                image = capture_screen()
                answer = self.brain.analyze_screen(image, question)
                self.results.put((answer, self.brain.last_model, None))
            except Exception as exc:
                self.results.put(("", "", str(exc)))
        self.root.after(350, lambda: threading.Thread(target=worker, daemon=True).start())

    def _poll(self):
        try:
            while True:
                answer, model, error = self.results.get_nowait()
                if not self.root.winfo_viewable():
                    self.root.deiconify()
                self.root.lift()
                self._set_busy(False)
                if error:
                    self._append("BERGER", "İşlem tamamlanamadı: " + error)
                    self.model_label.configure(text="İŞLEM TAMAMLANAMADI")
                else:
                    self.model_label.configure(text=("MODEL: " + model.upper()) if model else "YEREL İŞLEM")
                    self._append("BERGER", answer)
        except queue.Empty:
            pass
        self.root.after(100, self._poll)


def run_app():
    root = tk.Tk()
    BergerWindow(root)
    root.mainloop()
