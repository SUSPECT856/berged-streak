"""Berger AI - Dynamic Island esintili Windows masaustu arayuzu."""
from __future__ import annotations

from PySide6.QtCore import Qt, QThreadPool, QRunnable, QObject, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication, QWidget, QFrame, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout, QScrollArea, QGraphicsDropShadowEffect
)

from ai_brain import AIBrain


class ReplySignals(QObject):
    finished = Signal(str)


class ReplyWorker(QRunnable):
    def __init__(self, brain: AIBrain, message: str):
        super().__init__()
        self.brain = brain
        self.message = message
        self.signals = ReplySignals()

    def run(self):
        try:
            answer = self.brain.reply(self.message)
        except Exception as exc:
            answer = f"Baglanti hatasi: {exc}"
        self.signals.finished.emit(answer)


class PillButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__("✦  BERGER     KİŞİSEL YAPAY ZEKÂ     ● HAZIR", parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(330, 66)
        self.setStyleSheet("""
            QPushButton {
                color: #edf4ff; text-align: left; padding-left: 22px;
                font-size: 11px; font-weight: 800; letter-spacing: 1px;
                border: 1px solid #344867; border-radius: 30px;
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #111c30, stop:0.55 #101729, stop:1 #24203c);
            }
            QPushButton:hover { border: 1px solid #7b9de0; }
        """)


class BergerWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Berger AI")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.pool = QThreadPool.globalInstance()
        self.brain = None
        self.brain_error = ""
        self.busy = False
        self.expanded = False
        self.animation = None
        self._build_ui()
        self._load_brain()
        self._place_small()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(9, 9, 9, 9)
        root.setSpacing(0)

        self.shell = QFrame()
        self.shell.setObjectName("shell")
        self.shell.setStyleSheet("""
            QFrame#shell {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #0b1423, stop:0.52 #10192b, stop:1 #1d1a32);
                border: 1px solid #2a3b59; border-radius: 27px;
            }
            QLabel { background: transparent; }
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(42)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(55, 105, 195, 115))
        self.shell.setGraphicsEffect(shadow)
        root.addWidget(self.shell)

        self.shell_layout = QVBoxLayout(self.shell)
        self.shell_layout.setContentsMargins(8, 8, 8, 8)
        self.shell_layout.setSpacing(8)

        self.pill = PillButton()
        self.pill.clicked.connect(self.expand)
        self.shell_layout.addWidget(self.pill, alignment=Qt.AlignCenter)

        self.panel = QFrame()
        self.panel.setStyleSheet("QFrame{background:transparent;border:none;}")
        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(13, 5, 13, 12)
        panel_layout.setSpacing(11)

        header = QHBoxLayout()
        brand = QLabel("✦  BERGER")
        brand.setStyleSheet("color:#f3f6ff;font-size:15px;font-weight:900;letter-spacing:2px;")
        self.status = QLabel("● HAZIR")
        self.status.setStyleSheet("color:#8de4c0;font-size:9px;font-weight:800;")
        minimize = QPushButton("–")
        minimize.setFixedSize(30, 30)
        minimize.clicked.connect(self.collapse)
        minimize.setStyleSheet("QPushButton{color:#dce7fa;background:#202d43;border:0;border-radius:10px;font-size:19px;} QPushButton:hover{background:#344967;}")
        close = QPushButton("×")
        close.setFixedSize(30, 30)
        close.clicked.connect(self.close)
        close.setStyleSheet("QPushButton{color:#dce7fa;background:#202d43;border:0;border-radius:10px;font-size:19px;} QPushButton:hover{background:#623a4a;}")
        header.addWidget(brand)
        header.addStretch(1)
        header.addWidget(self.status)
        header.addWidget(minimize)
        header.addWidget(close)
        panel_layout.addLayout(header)

        hero = QFrame()
        hero.setStyleSheet("QFrame{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #1b2c49,stop:1 #25213f);border:1px solid #354b70;border-radius:18px;}")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(16, 13, 16, 13)
        hello = QLabel("Merhaba. Ben Berger.")
        hello.setStyleSheet("color:#f4f7ff;font-size:17px;font-weight:800;")
        desc = QLabel("Sana nasil yardim edebilirim? Sohbet edebilir veya bilgisayarinda bir uygulama acmamı isteyebilirsin.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color:#adbed9;font-size:11px;")
        hero_layout.addWidget(hello)
        hero_layout.addWidget(desc)
        panel_layout.addWidget(hero)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("QScrollArea{background:transparent;} QScrollBar:vertical{background:#111a2a;width:6px;border-radius:3px;margin:2px;} QScrollBar::handle:vertical{background:#405575;min-height:24px;border-radius:3px;}")
        self.messages = QWidget()
        self.messages.setStyleSheet("background:transparent;")
        self.messages_layout = QVBoxLayout(self.messages)
        self.messages_layout.setContentsMargins(2, 4, 8, 4)
        self.messages_layout.setSpacing(10)
        self.messages_layout.addStretch(1)
        self.scroll.setWidget(self.messages)
        panel_layout.addWidget(self.scroll, 1)

        quick = QHBoxLayout()
        for label, prompt in [("Google'ı aç", "Google'ı aç"), ("YouTube'u aç", "YouTube'u aç"), ("Not Defteri", "Not Defteri'ni aç")]:
            button = QPushButton(label)
            button.setCursor(Qt.PointingHandCursor)
            button.setStyleSheet("QPushButton{color:#bdd0ed;background:#17253c;border:1px solid #304565;border-radius:11px;padding:8px 11px;font-size:10px;font-weight:700;} QPushButton:hover{background:#253b5e;}")
            button.clicked.connect(lambda checked=False, value=prompt: self._send(value))
            quick.addWidget(button)
        quick.addStretch(1)
        panel_layout.addLayout(quick)

        composer = QFrame()
        composer.setStyleSheet("QFrame{background:#111c2d;border:1px solid #30435f;border-radius:16px;}")
        composer_layout = QHBoxLayout(composer)
        composer_layout.setContentsMargins(12, 7, 8, 7)
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Berger'a bir mesaj yaz...")
        self.entry.returnPressed.connect(self._send_from_entry)
        self.entry.setStyleSheet("QLineEdit{color:#f2f6ff;background:transparent;border:0;font-size:12px;padding:8px;} QLineEdit:focus{border:0;}")
        self.send_button = QPushButton("↑")
        self.send_button.setFixedSize(39, 39)
        self.send_button.clicked.connect(self._send_from_entry)
        self.send_button.setStyleSheet("QPushButton{color:white;background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #55cbff,stop:1 #8184ff);border:0;border-radius:12px;font-size:21px;font-weight:800;} QPushButton:disabled{background:#39475d;color:#8795ac;}")
        composer_layout.addWidget(self.entry, 1)
        composer_layout.addWidget(self.send_button)
        panel_layout.addWidget(composer)

        foot = QLabel("ENTER GÖNDERİR  ·  BERGER AI")
        foot.setAlignment(Qt.AlignCenter)
        foot.setStyleSheet("color:#637590;font-size:8px;font-weight:800;letter-spacing:1px;")
        panel_layout.addWidget(foot)
        self.shell_layout.addWidget(self.panel)
        self.panel.hide()

    def _load_brain(self):
        try:
            self.brain = AIBrain()
            self.status.setText("● GEMINI HAZIR")
        except Exception as exc:
            self.brain_error = str(exc)
            self.status.setText("● API ANAHTARI GEREKLİ")
            self.status.setStyleSheet("color:#ffc17b;font-size:9px;font-weight:800;")
        self._add_message("Merhaba! Ben Berger. Bir sey sorabilir veya izin verilen bir uygulamayi acmamı isteyebilirsin.", False)

    def _add_message(self, text, is_user):
        bubble = QFrame()
        bubble.setStyleSheet(
            "QFrame{background:#233c61;border:1px solid #3a5b88;border-radius:15px;}" if is_user
            else "QFrame{background:#151f31;border:1px solid #2a3a55;border-radius:15px;}"
        )
        layout = QVBoxLayout(bubble)
        layout.setContentsMargins(13, 9, 13, 9)
        meta = QLabel("SEN" if is_user else "BERGER")
        meta.setStyleSheet("color:#9fc4ff;font-size:8px;font-weight:900;letter-spacing:1px;")
        body = QLabel(text)
        body.setWordWrap(True)
        body.setTextInteractionFlags(Qt.TextSelectableByMouse)
        body.setStyleSheet("color:#eff4ff;font-size:12px;")
        layout.addWidget(meta)
        layout.addWidget(body)
        line = QHBoxLayout()
        if is_user:
            line.addStretch(1)
            line.addWidget(bubble)
        else:
            line.addWidget(bubble)
            line.addStretch(1)
        self.messages_layout.insertLayout(max(0, self.messages_layout.count()-1), line)
        self.scroll.verticalScrollBar().setValue(self.scroll.verticalScrollBar().maximum())

    def _send_from_entry(self):
        self._send(self.entry.text())

    def _send(self, message):
        message = message.strip()
        if not message or self.busy:
            return
        self.entry.clear()
        self._add_message(message, True)
        if not self.brain:
            self._add_message("Gemini baglantisi hazir degil. .env dosyasindaki GEMINI_API_KEY degerini kontrol et. " + self.brain_error, False)
            return
        self.busy = True
        self.send_button.setEnabled(False)
        self.status.setText("● DÜŞÜNÜYOR")
        worker = ReplyWorker(self.brain, message)
        worker.signals.finished.connect(self._on_reply)
        self.pool.start(worker)

    def _on_reply(self, answer):
        self.busy = False
        self.send_button.setEnabled(True)
        self.status.setText("● GEMINI HAZIR")
        self._add_message(answer, False)

    def _place_small(self):
        screen = QApplication.primaryScreen().availableGeometry()
        width, height = 350, 84
        self.setGeometry(screen.x() + (screen.width()-width)//2, screen.y()+5, width, height)

    def expand(self):
        if self.expanded:
            return
        self.expanded = True
        self.pill.hide()
        self.panel.show()
        self._animate_to_expanded()

    def _animate_to_expanded(self):
        screen = QApplication.primaryScreen().availableGeometry()
        width = min(580, screen.width()-30)
        height = min(690, screen.height()-30)
        x = screen.x() + (screen.width()-width)//2
        y = screen.y() + max(10, (screen.height()-height)//2)
        self._animate_geometry(self.geometry().__class__(x, y, width, height))

    def collapse(self):
        if not self.expanded:
            return
        self.expanded = False
        self.panel.hide()
        self.pill.show()
        screen = QApplication.primaryScreen().availableGeometry()
        width, height = 350, 84
        x = screen.x() + (screen.width()-width)//2
        self._animate_geometry(self.geometry().__class__(x, screen.y()+5, width, height))

    def _animate_geometry(self, target):
        self.animation = QPropertyAnimation(self, b"geometry", self)
        self.animation.setDuration(320)
        self.animation.setStartValue(self.geometry())
        self.animation.setEndValue(target)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        self.animation.start()
