# -*- coding: utf-8 -*-
import json
import os
import random
import re
from datetime import datetime

from kivy.app import App
from kivy.animation import Animation
from kivy.core.audio import SoundLoader
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


PERSIAN_IN = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
PERSIAN_OUT = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def latin(s):
    return str(s).translate(PERSIAN_IN)


def fa(s):
    return str(s).translate(PERSIAN_OUT)


class GuessDigitsV3(App):
    def build(self):
        Window.clearcolor = get_color_from_hex("#0B1220")
        self.secret = ""
        self.finished = True
        self.left = 0
        self.guess_no = 0
        self.max_attempts = 10
        self.player = "بازیکن"
        self.difficulty = "معمولی"
        self.records = []
        self.sound_win = None
        self.sound_lose = None
        self.load_data()

        root = BoxLayout(orientation="vertical", padding=dp(13), spacing=dp(8))
        top = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        top.add_widget(self.label("حدس اعداد | نسخه ۳", 23, "#F8FAFC", True))
        top.add_widget(self.small_button("رتبه‌بندی", self.show_leaderboard, "#334155"))
        root.add_widget(top)

        self.player_input = TextInput(
            text=self.player, hint_text="نام بازیکن", multiline=False,
            size_hint_y=None, height=dp(42), font_size="16sp",
            background_normal="", background_active="",
            background_color=get_color_from_hex("#F1F5F9"),
            foreground_color=get_color_from_hex("#0F172A"),
            padding=[dp(10), dp(8)]
        )
        root.add_widget(self.player_input)

        settings = GridLayout(cols=2, spacing=dp(7), size_hint_y=None, height=dp(96))
        settings.add_widget(self.label("تعداد رقم‌ها", 14))
        self.length_spinner = self.spinner(
            ["۴ رقم", "۵ رقم", "۶ رقم", "۷ رقم", "۸ رقم", "۹ رقم"], "۴ رقم")
        settings.add_widget(self.length_spinner)
        settings.add_widget(self.label("سطح بازی", 14))
        self.level_spinner = self.spinner(["آسان", "معمولی", "سخت"], "معمولی")
        settings.add_widget(self.level_spinner)
        root.add_widget(settings)

        self.level_info = self.label("آسان: ۲۰ فرصت | معمولی: ۱۰ فرصت | سخت: ۵ فرصت", 12, "#94A3B8")
        self.level_info.size_hint_y = None
        self.level_info.height = dp(27)
        root.add_widget(self.level_info)

        self.start_btn = self.button("شروع بازی جدید", self.new_game, "#2563EB", 45)
        root.add_widget(self.start_btn)

        self.status = self.label("نام بازیکن را وارد و بازی را شروع کن.", 15, "#E2E8F0", True)
        self.status.size_hint_y = None
        self.status.height = dp(38)
        root.add_widget(self.status)

        self.guess_input = TextInput(
            hint_text="عدد حدس خود را وارد کن", multiline=False, input_filter="int",
            halign="center", font_size="23sp", size_hint_y=None, height=dp(50),
            background_normal="", background_active="",
            background_color=get_color_from_hex("#F1F5F9"),
            foreground_color=get_color_from_hex("#0F172A"),
            padding=[dp(10), dp(8)]
        )
        self.guess_input.bind(on_text_validate=self.submit_guess)
        root.add_widget(self.guess_input)

        self.guess_btn = self.button("ثبت حدس", self.submit_guess, "#059669", 44)
        self.guess_btn.disabled = True
        root.add_widget(self.guess_btn)

        self.feedback = self.label("صورت = رقم‌های مشترک | مخرج = جایگاه‌های درست", 15, "#F8FAFC", True)
        self.feedback.size_hint_y = None
        self.feedback.height = dp(66)
        root.add_widget(self.feedback)

        hist_header = BoxLayout(size_hint_y=None, height=dp(29))
        hist_header.add_widget(self.label("تاریخچه حدس‌ها", 13, "#CBD5E1", True))
        hist_header.add_widget(self.small_button("پاک‌کردن", self.clear_history, "#475569"))
        root.add_widget(hist_header)

        scroll = ScrollView()
        self.history_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4))
        self.history_box.bind(minimum_height=self.history_box.setter("height"))
        scroll.add_widget(self.history_box)
        root.add_widget(scroll)

        footer = self.label("بدون صفر و بدون رقم تکراری", 12, "#64748B")
        footer.size_hint_y = None
        footer.height = dp(25)
        root.add_widget(footer)

        return root

    def label(self, text, size=15, color="#E2E8F0", bold=False):
        return Label(text=text, font_size=f"{size}sp", color=get_color_from_hex(color),
                     bold=bold, halign="center", valign="middle",
                     text_size=(Window.width - dp(28), None))

    def button(self, text, callback, color, height=44):
        b = Button(text=text, size_hint_y=None, height=dp(height), bold=True,
                   background_normal="", background_down="",
                   background_color=get_color_from_hex(color),
                   color=(1, 1, 1, 1), font_size="15sp")
        b.bind(on_press=callback)
        return b

    def small_button(self, text, callback, color):
        b = Button(text=text, size_hint_x=None, width=dp(94),
                   background_normal="", background_color=get_color_from_hex(color),
                   color=(1, 1, 1, 1), font_size="12sp")
        b.bind(on_press=callback)
        return b

    def spinner(self, values, initial):
        return Spinner(text=initial, values=values, size_hint_y=None, height=dp(42),
                       background_normal="", background_color=get_color_from_hex("#243247"),
                       color=(1, 1, 1, 1), font_size="14sp")

    def new_game(self, *_):
        self.player = self.player_input.text.strip() or "بازیکن"
        self.player_input.text = self.player
        m = re.search(r"\d+", latin(self.length_spinner.text))
        length = int(m.group()) if m else 4
        self.difficulty = self.level_spinner.text
        self.max_attempts = {"آسان": 20, "معمولی": 10, "سخت": 5}.get(self.difficulty, 10)
        self.left = self.max_attempts
        self.guess_no = 0
        self.secret = "".join(map(str, random.sample(range(1, 10), length)))
        self.finished = False
        self.history_box.clear_widgets()
        self.guess_input.text = ""
        self.guess_input.hint_text = f"عدد {fa(length)} رقمی"
        self.guess_btn.disabled = False
        self.status.text = f"{self.player} | فرصت باقی‌مانده: {fa(self.left)}"
        self.feedback.text = f"بازی {self.difficulty} شروع شد. موفق باشی!"
        self.guess_input.focus = True

    def submit_guess(self, *_):
        if self.finished:
            self.feedback.text = "ابتدا بازی جدید را شروع کن."
            return
        guess = latin(self.guess_input.text.strip())
        length = len(self.secret)
        if len(guess) != length:
            self.feedback.text = f"باید دقیقاً {fa(length)} رقم وارد کنی."
            return
        if not guess.isdigit() or "0" in guess:
            self.feedback.text = "عدد نباید صفر داشته باشد."
            return
        if len(set(guess)) != length:
            self.feedback.text = "رقم تکراری مجاز نیست."
            return

        common = len(set(guess) & set(self.secret))
        exact = sum(guess[i] == self.secret[i] for i in range(length))
        self.guess_no += 1
        self.left -= 1
        self.status.text = f"{self.player} | حدس {fa(self.guess_no)} | فرصت: {fa(self.left)}"
        self.add_history(guess, common, exact)

        if exact == length:
            self.feedback.text = f"🎉 عالی بود {self.player}!\nپاسخ درست: {fa(self.secret)}"
            self.animate_feedback("#14532D")
            self.play_sound("win")
            self.finish("برد")
        elif self.left == 0:
            self.feedback.text = f"فرصت‌ها تمام شد!\nعدد مخفی: {fa(self.secret)}"
            self.animate_feedback("#7F1D1D")
            self.play_sound("lose")
            self.finish("باخت")
        else:
            self.feedback.text = f"نتیجه: {fa(common)}/{fa(exact)}\nصورت: مشترک‌ها | مخرج: جایگاه درست"
            self.animate_feedback("#1E3A5F")

        self.guess_input.text = ""
        self.guess_input.focus = True

    def animate_feedback(self, color_hex):
        target = get_color_from_hex(color_hex)
        original = self.feedback.color
        self.feedback.color = target
        Animation(color=original, duration=0.65, transition="out_quad").start(self.feedback)

    def play_sound(self, kind):
        # صدا اختیاری است؛ در صورت اضافه‌شدن فایل صوتی در پوشه assets پخش می‌شود.
        filename = "win.wav" if kind == "win" else "lose.wav"
        path = os.path.join(os.path.dirname(__file__), "assets", filename)
        if os.path.exists(path):
            sound = SoundLoader.load(path)
            if sound:
                sound.play()

    def add_history(self, guess, common, exact):
        line = f"#{fa(self.guess_no)}   {fa(guess)}       {fa(common)}/{fa(exact)}"
        row = Label(text=line, size_hint_y=None, height=dp(32), font_size="14sp",
                    color=get_color_from_hex("#DCE7F5"), halign="center",
                    text_size=(Window.width - dp(30), None))
        self.history_box.add_widget(row)

    def finish(self, outcome):
        self.finished = True
        self.guess_btn.disabled = True
        self.records.append({
            "name": self.player,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "length": len(self.secret),
            "difficulty": self.difficulty,
            "attempts": self.guess_no,
            "outcome": outcome
        })
        self.records = self.records[-200:]
        self.save_data()

    def clear_history(self, *_):
        self.history_box.clear_widgets()

    def data_path(self):
        return os.path.join(self.user_data_dir, "records_v3.json")

    def load_data(self):
        try:
            with open(self.data_path(), "r", encoding="utf-8") as f:
                self.records = json.load(f)
        except Exception:
            self.records = []

    def save_data(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self.data_path(), "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def show_leaderboard(self, *_):
        # رتبه‌بندی محلی: بردها بیشتر، سپس میانگین حدس کمتر
        stats = {}
        for r in self.records:
            name = r.get("name", "بازیکن")
            s = stats.setdefault(name, {"wins": 0, "games": 0, "tries": 0})
            s["games"] += 1
            if r.get("outcome") == "برد":
                s["wins"] += 1
                s["tries"] += int(r.get("attempts", 0))

        ranked = sorted(stats.items(), key=lambda item: (-item[1]["wins"],
                         (item[1]["tries"] / item[1]["wins"]) if item[1]["wins"] else 9999,
                         -item[1]["games"]))

        content = BoxLayout(orientation="vertical", spacing=dp(7), padding=dp(10))
        if not ranked:
            content.add_widget(Label(text="هنوز نتیجه‌ای ثبت نشده است.", color=(1, 1, 1, 1)))
        else:
            sc = ScrollView()
            listing = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(5))
            listing.bind(minimum_height=listing.setter("height"))
            for rank, (name, s) in enumerate(ranked, 1):
                avg = (s["tries"] / s["wins"]) if s["wins"] else 0
                line = f"{fa(rank)}. {name} | برد: {fa(s['wins'])} | بازی: {fa(s['games'])} | میانگین حدس: {fa(round(avg, 1)) if s['wins'] else '—'}"
                listing.add_widget(Label(text=line, size_hint_y=None, height=dp(38),
                                         color=(1, 1, 1, 1), font_size="12sp"))
            sc.add_widget(listing)
            content.add_widget(sc)

        recent = self.button("نمایش بازی‌های اخیر", self.show_recent, "#475569", 40)
        content.add_widget(recent)
        close = self.button("بستن", lambda *_: popup.dismiss(), "#2563EB", 40)
        content.add_widget(close)
        popup = Popup(title="جدول رتبه‌بندی دستگاه", content=content, size_hint=(0.94, 0.78))
        popup.open()

    def show_recent(self, *_):
        lines = []
        for r in reversed(self.records[-30:]):
            lines.append(f"{r.get('name','')} | {r.get('outcome','')} | {fa(r.get('attempts',0))} حدس | {r.get('date','')}")
        text = "\n".join(lines) if lines else "بازی ثبت‌شده‌ای وجود ندارد."
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        box.add_widget(Label(text=text, color=(1, 1, 1, 1), font_size="12sp"))
        pop = Popup(title="بازی‌های اخیر", content=box, size_hint=(0.92, 0.75))
        pop.open()


if __name__ == "__main__":
    GuessDigitsV3().run()
