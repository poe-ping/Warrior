
import math
import random
import time
import tkinter as tk
from pathlib import Path

import customtkinter as ctk
import pygame


# ========================================
# Appearance
# ========================================

ctk.set_appearance_mode("light")

PINK = "#FF599F"
LIGHT_PINK = "#FFB5D5"
PALE_PINK = "#FFF1F6"
DARK_PINK = "#E84389"

BLUE = "#A9DCFF"
DARK_BLUE = "#387CA8"

YELLOW = "#FFE58A"
DARK_YELLOW = "#9B732A"

CREAM = "#FFF9EE"
TEXT = "#A82D67"
MUTED = "#B95483"
TRACK = "#FFD5E7"

FONT = "Arial"


# ========================================
# Settings
# ========================================

SOUND_FILES = {
    "Door Knock": "knock.wav",
    "ASMR": "asmr.wav",
    "ASMR Again": "asmr1.wav",
    "Mystery": "mystery.wav",
}

FOCUS_OPTIONS = {
    "5 min": 5,
    "10 min": 10,
    "15 min": 15,
    "25 min": 25,
    "30 min": 30,
    "45 min": 45,
    "1 hour": 60,
    "2 hours": 120,
}

BREAK_OPTIONS = {
    "5 min": 5,
    "10 min": 10,
    "15 min": 15,
    "20 min": 20,
    "30 min": 30,
}

LONG_BREAK_MINUTES = 15
POMODOROS_BEFORE_LONG_BREAK = 4


# ========================================
# Reminder Messages
# ========================================

REMINDER_MESSAGES = [
    "Feeling sleepy?",
    "Still awake?",
    "Are you getting tired?",
    "Getting a little drowsy?",
    "Hello? Still with me?",
    "Need a little stretch?",
    "Time for a tiny break?",
    "How's your focus?",
    "Dreaming already?",
    "A little sleepy, perhaps?",
    "How are you holding up?",
    "Is your brain taking a nap?",
    "Don't forget to blink!",
    "Take a sip of water!",
    "Are your eyes getting heavy?",
    "Still concentrating?",
    "Need a moment to recharge?",
    "Sleepy again?",
    "How's your energy?",
    "Ready to focus again?",
]

BREAK_MESSAGES = [
    "Great job! Time for a break.",
    "You've earned a little rest!",
    "Take a moment for yourself.",
    "Time to stretch and relax.",
    "Well done! Let's take a break.",
    "Rest your eyes for a little while.",
]

FOCUS_MESSAGES = [
    "Ready for another focus session?",
    "Let's get back to it!",
    "Feeling refreshed?",
    "Ready when you are!",
    "Let's make a little more progress.",
]

LONG_BREAK_MESSAGES = [
    "Four sessions completed! Great job!",
    "Time for a longer, well-deserved break.",
    "You've done well. Take some time to relax.",
]


# ========================================
# Audio Player
# ========================================

class AudioPlayer:

    def __init__(self, sound_directory):
        self.sound_directory = sound_directory
        self.channel = None

    def play_sound(self, selection):
        self.stop_sound()

        if selection == "Random Sound":

            available = [
                filename
                for filename in SOUND_FILES.values()
                if (self.sound_directory / filename).is_file()
            ]

            if not available:
                raise FileNotFoundError(
                    "No WAV sound files found."
                )

            filename = random.choice(available)

        else:
            filename = SOUND_FILES[selection]

        path = self.sound_directory / filename

        if not path.is_file():
            raise FileNotFoundError(
                f"Sound file not found: {filename}"
            )

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        sound = pygame.mixer.Sound(str(path))
        sound.set_volume(0.40)

        self.channel = sound.play()

    def stop_sound(self):

        if self.channel is not None:
            self.channel.stop()
            self.channel = None


# ========================================
# Candy Pink Reminder Popup
# ========================================

class ReminderPopup:

    def __init__(self, root, on_dismiss):
        self.root = root
        self.on_dismiss = on_dismiss

        self.window = None
        self.last_message = None

    def show(self, messages=None):

        self.close()

        if messages is None:
            messages = REMINDER_MESSAGES

        available = [
            message
            for message in messages
            if message != self.last_message
        ]

        message = random.choice(
            available or messages
        )

        self.last_message = message

        self.window = ctk.CTkToplevel(self.root)

        self.window.title("WakeSnap")
        self.window.configure(fg_color=LIGHT_PINK)
        self.window.resizable(False, False)
        self.window.attributes("-topmost", True)

        width = 420
        height = 230

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

        self.window.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        # Decorative color dots

        header = ctk.CTkFrame(
            self.window,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=16,
            pady=(12, 4)
        )

        for color in [PINK, YELLOW, BLUE]:

            dot = ctk.CTkFrame(
                header,
                width=11,
                height=11,
                corner_radius=6,
                fg_color=color
            )

            dot.pack(
                side="left",
                padx=(0, 5)
            )

        ctk.CTkLabel(
            header,
            text="WakeSnap",
            font=(FONT, 12, "bold"),
            text_color=TEXT
        ).pack(side="right")

        # Main reminder card

        card = ctk.CTkFrame(
            self.window,
            fg_color=CREAM,
            corner_radius=22
        )

        card.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(4, 8)
        )

        ctk.CTkLabel(
            card,
            text="✦  A LITTLE REMINDER  ✦",
            font=(FONT, 11, "bold"),
            text_color=PINK
        ).pack(pady=(14, 4))

        ctk.CTkLabel(
            card,
            text=message,
            font=(FONT, 24, "bold"),
            text_color=TEXT,
            wraplength=350,
            justify="center"
        ).pack(
            expand=True,
            padx=16,
            pady=6
        )

        ctk.CTkButton(
            card,
            text="Press Esc to dismiss",
            font=(FONT, 11),
            text_color=DARK_BLUE,
            fg_color=BLUE,
            hover_color="#8ACDFA",
            corner_radius=18,
            height=30,
            width=160,
            command=self.dismiss
        ).pack(pady=(4, 14))

        # Yellow decorative line

        ctk.CTkFrame(
            self.window,
            fg_color=YELLOW,
            height=5,
            corner_radius=3
        ).pack(
            fill="x",
            padx=16,
            pady=(0, 12)
        )

        self.window.bind(
            "<Escape>",
            self.dismiss
        )

        self.window.protocol(
            "WM_DELETE_WINDOW",
            self.dismiss
        )

        self.window.lift()
        self.window.focus_force()

    def dismiss(self, event=None):

        self.close()
        self.on_dismiss()

        return "break"

    def close(self):

        if self.window is not None:

            if self.window.winfo_exists():
                self.window.destroy()

            self.window = None


# ========================================
# Pomodoro Scheduler
# ========================================

class Scheduler:

    def __init__(
        self,
        root,
        on_trigger,
        on_phase_change
    ):

        self.root = root
        self.on_trigger = on_trigger
        self.on_phase_change = on_phase_change

        self.state = "Idle"
        self.phase = "Focus"

        self.timer_id = None
        self.test_id = None

        self.focus_minutes = 25
        self.break_minutes = 5
        self.alert_count = 3
        self.repeat = True

        self.completed_pomodoros = 0

        self.duration = 0
        self.start_time = 0.0
        self.elapsed = 0.0

        self.alert_times = []
        self.played_count = 0

    def start(
        self,
        focus_minutes,
        break_minutes,
        alert_count,
        repeat=True,
        reset_count=False
    ):

        self.stop()

        self.focus_minutes = focus_minutes
        self.break_minutes = break_minutes
        self.alert_count = alert_count
        self.repeat = repeat

        if reset_count:
            self.completed_pomodoros = 0

        self._start_phase("Focus")

    def _start_phase(self, phase):

        self.phase = phase
        self.elapsed = 0.0
        self.played_count = 0

        if phase == "Focus":

            self.duration = self.focus_minutes * 60
            self.alert_times = []

            if self.alert_count > 0:

                section = (
                    self.duration / self.alert_count
                )

                for index in range(self.alert_count):

                    start = index * section
                    end = (index + 1) * section

                    alert_time = random.uniform(
                        start + section * 0.2,
                        end - section * 0.2
                    )

                    self.alert_times.append(
                        alert_time
                    )

        elif phase == "Long Break":

            self.duration = LONG_BREAK_MINUTES * 60
            self.alert_times = []

        else:

            self.duration = self.break_minutes * 60
            self.alert_times = []

        self.start_time = time.monotonic()
        self.state = "Timing"

        self.timer_id = self.root.after(
            100,
            self._tick
        )

    def _tick(self):

        self.timer_id = None

        if self.state != "Timing":
            return

        elapsed = (
            time.monotonic() - self.start_time
        )

        if elapsed >= self.duration:

            self._finish_phase()
            return

        if self.phase == "Focus":

            due = False

            while (
                self.played_count < self.alert_count
                and elapsed >= self.alert_times[
                    self.played_count
                ]
            ):

                self.played_count += 1
                due = True

            if due:
                self.on_trigger()

        self.timer_id = self.root.after(
            100,
            self._tick
        )

    def _finish_phase(self, completed=True):

        self.cancel_test()

        if self.phase == "Focus":

            if completed:
                self.completed_pomodoros += 1

            if (
                completed
                and self.completed_pomodoros > 0
                and self.completed_pomodoros
                % POMODOROS_BEFORE_LONG_BREAK == 0
            ):

                next_phase = "Long Break"

            else:

                next_phase = "Break"

            self._start_phase(next_phase)
            self.on_phase_change(next_phase)

        else:

            if self.repeat:

                self._start_phase("Focus")
                self.on_phase_change("Focus")

            else:

                self.state = "Finished"
                self.elapsed = self.duration

                self.on_phase_change("Finished")

    def seconds_left(self):

        if self.state == "Timing":

            elapsed = (
                time.monotonic() - self.start_time
            )

        elif self.state == "Paused":

            elapsed = self.elapsed

        else:

            return 0

        return max(
            0,
            self.duration - elapsed
        )

    def progress(self):

        if self.duration <= 0:
            return 0

        return max(
            0,
            min(
                1,
                self.seconds_left() / self.duration
            )
        )

    def pause(self):

        if self.state != "Timing":
            return

        self.elapsed = (
            time.monotonic() - self.start_time
        )

        if self.timer_id is not None:

            self.root.after_cancel(
                self.timer_id
            )

            self.timer_id = None

        self.state = "Paused"

    def resume(self):

        if self.state != "Paused":
            return

        self.start_time = (
            time.monotonic() - self.elapsed
        )

        self.state = "Timing"

        self._tick()

    def skip(self):

        if self.state not in (
            "Timing",
            "Paused"
        ):
            return

        if self.timer_id is not None:

            self.root.after_cancel(
                self.timer_id
            )

            self.timer_id = None

        self.cancel_test()

        self._finish_phase(
            completed=False
        )

    def test_in_3s(self):

        self.cancel_test()

        self.test_id = self.root.after(
            3000,
            self._run_test
        )

    def _run_test(self):

        self.test_id = None

        self.on_trigger()

    def cancel_test(self):

        if self.test_id is not None:

            self.root.after_cancel(
                self.test_id
            )

            self.test_id = None

    def stop(self):

        if self.timer_id is not None:

            self.root.after_cancel(
                self.timer_id
            )

            self.timer_id = None

        self.cancel_test()

        self.state = "Idle"
        self.elapsed = 0.0
        self.played_count = 0


# ========================================
# Main Application
# ========================================

class WakeSnap(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("WakeSnap")

        # Resizable window

        self.geometry("360x600")
        self.resizable(True, True)
        self.minsize(340, 400)

        self.configure(
            fg_color=LIGHT_PINK
        )

        self.attributes(
            "-topmost",
            True
        )

        self.update_id = None

        sound_directory = (
            Path(__file__).resolve().parent
            / "assets"
            / "sounds"
        )

        self.audio = AudioPlayer(
            sound_directory
        )

        self.popup = ReminderPopup(
            self,
            self.dismiss_reminder
        )

        self.scheduler = Scheduler(
            self,
            self.trigger,
            self.phase_changed
        )

        # Default settings

        self.focus_var = tk.StringVar(
            value="25 min"
        )

        self.break_var = tk.StringVar(
            value="5 min"
        )

        self.count_var = tk.StringVar(
            value="3"
        )

        self.sound_var = tk.StringVar(
            value="Random Sound"
        )

        self.repeat_var = tk.BooleanVar(
            value=True
        )

        self.popup_var = tk.BooleanVar(
            value=True
        )

        self.feedback_var = tk.StringVar(
            value="Ready to focus!"
        )

        self.build_ui()

        self.bind(
            "<Escape>",
            self.escape
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.close
        )

        # Automatically start Pomodoro

        self.apply_settings()
        self.update_status()


    # ====================================
    # User Interface
    # ====================================

    def build_ui(self):

        # ---------- Scrollable Container ----------

        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=LIGHT_PINK,
            corner_radius=0,
            scrollbar_fg_color=LIGHT_PINK,
            scrollbar_button_color=PINK,
            scrollbar_button_hover_color=DARK_PINK
        )

        self.scroll_frame.pack(
            fill="both",
            expand=True,
            padx=0,
            pady=0
        )

        # All main widgets use the scrollable container.

        parent = self.scroll_frame


        # ---------- Header ----------

        header = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=12,
            pady=(14, 8)
        )

        logo = ctk.CTkFrame(
            header,
            width=44,
            height=44,
            corner_radius=14,
            fg_color=PINK
        )

        logo.pack(side="left")
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="W",
            font=(FONT, 25, "bold"),
            text_color="white"
        ).pack(expand=True)

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        title_frame.pack(
            side="left",
            padx=10
        )

        ctk.CTkLabel(
            title_frame,
            text="WakeSnap",
            font=(FONT, 25, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="Your little focus companion.",
            font=(FONT, 10),
            text_color=MUTED
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="✦",
            font=(FONT, 34),
            text_color=YELLOW
        ).pack(side="right")


        # ---------- Timer Card ----------

        timer_card = ctk.CTkFrame(
            parent,
            fg_color=CREAM,
            corner_radius=24
        )

        timer_card.pack(
            fill="x",
            padx=10,
            pady=5
        )

        self.phase_label = ctk.CTkLabel(
            timer_card,
            text="✦  TIME TO FOCUS  ✦",
            font=(FONT, 11, "bold"),
            fg_color=YELLOW,
            text_color=TEXT,
            corner_radius=16,
            width=170,
            height=28
        )

        self.phase_label.pack(
            pady=(12, 0)
        )


        # ---------- Circular Timer ----------

        self.canvas = tk.Canvas(
            timer_card,
            width=250,
            height=240,
            bg=CREAM,
            highlightthickness=0,
            bd=0
        )

        self.canvas.pack(
            pady=(2, 0)
        )


        # ---------- Pomodoro Hearts ----------

        hearts_frame = ctk.CTkFrame(
            timer_card,
            fg_color="transparent"
        )

        hearts_frame.pack()

        self.hearts = []

        for _ in range(4):

            heart = ctk.CTkLabel(
                hearts_frame,
                text="♥",
                font=(FONT, 22),
                text_color=TRACK,
                width=24
            )

            heart.pack(
                side="left",
                padx=3
            )

            self.hearts.append(heart)

        self.completed_label = ctk.CTkLabel(
            timer_card,
            text="0 sessions completed",
            font=(FONT, 11),
            text_color=MUTED
        )

        self.completed_label.pack()

        self.alert_progress = ctk.CTkLabel(
            timer_card,
            text="Alerts: 0 / 3",
            font=(FONT, 10),
            text_color=MUTED
        )

        self.alert_progress.pack()


        # ---------- Timer Buttons ----------

        controls = ctk.CTkFrame(
            timer_card,
            fg_color="transparent"
        )

        controls.pack(
            pady=(5, 12)
        )

        ctk.CTkButton(
            controls,
            text="↻",
            width=44,
            height=44,
            corner_radius=22,
            fg_color=BLUE,
            hover_color="#8ACDFA",
            text_color=DARK_BLUE,
            font=(FONT, 25, "bold"),
            command=self.reset
        ).pack(
            side="left",
            padx=10
        )

        self.pause_button = ctk.CTkButton(
            controls,
            text="Ⅱ",
            width=60,
            height=60,
            corner_radius=30,
            fg_color=PINK,
            hover_color=DARK_PINK,
            text_color="white",
            font=(FONT, 26, "bold"),
            command=self.toggle_pause
        )

        self.pause_button.pack(
            side="left",
            padx=10
        )

        ctk.CTkButton(
            controls,
            text="»",
            width=44,
            height=44,
            corner_radius=22,
            fg_color=YELLOW,
            hover_color="#FFD967",
            text_color=DARK_YELLOW,
            font=(FONT, 25, "bold"),
            command=self.skip
        ).pack(
            side="left",
            padx=10
        )


        # ---------- Focus and Break Cards ----------

        duration_frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        duration_frame.pack(
            fill="x",
            padx=10,
            pady=5
        )

        duration_frame.grid_columnconfigure(
            0,
            weight=1
        )

        duration_frame.grid_columnconfigure(
            1,
            weight=1
        )

        focus_card = ctk.CTkFrame(
            duration_frame,
            fg_color=BLUE,
            corner_radius=16
        )

        focus_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 4)
        )

        ctk.CTkLabel(
            focus_card,
            text="Focus time",
            font=(FONT, 12, "bold"),
            text_color=DARK_BLUE
        ).pack(
            anchor="w",
            padx=12,
            pady=(8, 2)
        )

        ctk.CTkOptionMenu(
            focus_card,
            values=list(FOCUS_OPTIONS.keys()),
            variable=self.focus_var,
            command=self.apply_settings,
            fg_color=CREAM,
            button_color="#78C6FA",
            button_hover_color="#59B5F2",
            text_color=DARK_BLUE,
            dropdown_fg_color=CREAM,
            dropdown_text_color=DARK_BLUE,
            dropdown_hover_color=BLUE,
            corner_radius=10,
            width=110,
            height=28,
            font=(FONT, 12)
        ).pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        break_card = ctk.CTkFrame(
            duration_frame,
            fg_color=YELLOW,
            corner_radius=16
        )

        break_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(4, 0)
        )

        ctk.CTkLabel(
            break_card,
            text="Break time",
            font=(FONT, 12, "bold"),
            text_color=DARK_YELLOW
        ).pack(
            anchor="w",
            padx=12,
            pady=(8, 2)
        )

        ctk.CTkOptionMenu(
            break_card,
            values=list(BREAK_OPTIONS.keys()),
            variable=self.break_var,
            command=self.apply_settings,
            fg_color=CREAM,
            button_color="#F4C94F",
            button_hover_color="#E9B936",
            text_color=DARK_YELLOW,
            dropdown_fg_color=CREAM,
            dropdown_text_color=DARK_YELLOW,
            dropdown_hover_color=YELLOW,
            corner_radius=10,
            width=110,
            height=28,
            font=(FONT, 12)
        ).pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )


        # ---------- Settings Card ----------

        settings = ctk.CTkFrame(
            parent,
            fg_color=CREAM,
            corner_radius=18
        )

        settings.pack(
            fill="x",
            padx=10,
            pady=5
        )

        # Random alerts

        alert_row = ctk.CTkFrame(
            settings,
            fg_color="transparent"
        )

        alert_row.pack(
            fill="x",
            padx=12,
            pady=(10, 4)
        )

        ctk.CTkLabel(
            alert_row,
            text="Random alerts",
            font=(FONT, 12, "bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkOptionMenu(
            alert_row,
            values=[
                "0", "1", "2", "3", "4",
                "5", "6", "8", "10",
                "15", "20"
            ],
            variable=self.count_var,
            command=self.apply_settings,
            fg_color=PALE_PINK,
            button_color=PINK,
            button_hover_color=DARK_PINK,
            text_color=TEXT,
            dropdown_fg_color=CREAM,
            dropdown_text_color=TEXT,
            dropdown_hover_color=LIGHT_PINK,
            width=85,
            height=27,
            corner_radius=9
        ).pack(side="right")

        self.add_divider(settings)

        # Sound selection

        sound_row = ctk.CTkFrame(
            settings,
            fg_color="transparent"
        )

        sound_row.pack(
            fill="x",
            padx=12,
            pady=4
        )

        ctk.CTkLabel(
            sound_row,
            text="Sound",
            font=(FONT, 12, "bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkOptionMenu(
            sound_row,
            values=[
                *SOUND_FILES.keys(),
                "Random Sound"
            ],
            variable=self.sound_var,
            fg_color=PALE_PINK,
            button_color=PINK,
            button_hover_color=DARK_PINK,
            text_color=TEXT,
            dropdown_fg_color=CREAM,
            dropdown_text_color=TEXT,
            dropdown_hover_color=LIGHT_PINK,
            width=145,
            height=27,
            corner_radius=9
        ).pack(side="right")

        self.add_divider(settings)

        # Reminder popup switch

        ctk.CTkSwitch(
            settings,
            text="Friendly reminders",
            variable=self.popup_var,
            command=self.update_popup,
            progress_color=PINK,
            button_color="white",
            button_hover_color=PALE_PINK,
            fg_color=TRACK,
            text_color=TEXT,
            font=(FONT, 12),
            switch_width=34,
            switch_height=18
        ).pack(
            anchor="w",
            padx=12,
            pady=5
        )

        # Auto repeat switch

        ctk.CTkSwitch(
            settings,
            text="Auto repeat",
            variable=self.repeat_var,
            command=self.update_repeat,
            progress_color=PINK,
            button_color="white",
            button_hover_color=PALE_PINK,
            fg_color=TRACK,
            text_color=TEXT,
            font=(FONT, 12),
            switch_width=34,
            switch_height=18
        ).pack(
            anchor="w",
            padx=12,
            pady=(4, 10)
        )


        # ---------- Test and Stop Buttons ----------

        bottom_buttons = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        bottom_buttons.pack(
            fill="x",
            padx=10,
            pady=(5, 0)
        )

        ctk.CTkButton(
            bottom_buttons,
            text="Test in 3s",
            fg_color=BLUE,
            hover_color="#8ACDFA",
            text_color=DARK_BLUE,
            font=(FONT, 12, "bold"),
            corner_radius=12,
            width=110,
            height=30,
            command=self.test
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 4)
        )

        ctk.CTkButton(
            bottom_buttons,
            text="Stop",
            fg_color=PINK,
            hover_color=DARK_PINK,
            text_color="white",
            font=(FONT, 12, "bold"),
            corner_radius=12,
            width=110,
            height=30,
            command=self.stop
        ).pack(
            side="left",
            fill="x",
            expand=True,
            padx=(4, 0)
        )


        # ---------- Feedback ----------

        ctk.CTkLabel(
            parent,
            textvariable=self.feedback_var,
            font=(FONT, 10),
            text_color=TEXT,
            wraplength=280
        ).pack(
            pady=(4, 0)
        )

        ctk.CTkLabel(
            parent,
            text="✦ Make today a little sweeter. ✦",
            font=(FONT, 10, "italic"),
            text_color=MUTED
        ).pack(
            pady=(0, 14)
        )


    # ====================================
    # Divider
    # ====================================

    def add_divider(self, parent):

        ctk.CTkFrame(
            parent,
            height=1,
            fg_color=TRACK
        ).pack(
            fill="x",
            padx=12,
            pady=3
        )


    # ====================================
    # Circular Timer Drawing
    # ====================================

    def draw_timer(self):

        self.canvas.delete("all")

        cx = 125
        cy = 120
        radius = 100

        remaining = math.ceil(
            self.scheduler.seconds_left()
        )

        hours, remainder = divmod(
            remaining,
            3600
        )

        minutes, seconds = divmod(
            remainder,
            60
        )

        if hours > 0:

            timer_text = (
                f"{hours:02d}:"
                f"{minutes:02d}:"
                f"{seconds:02d}"
            )

            timer_font = 30

        else:

            timer_text = (
                f"{minutes:02d}:"
                f"{seconds:02d}"
            )

            timer_font = 43

        is_focus = (
            self.scheduler.phase == "Focus"
        )

        ring_color = (
            PINK if is_focus else "#78C6FA"
        )

        background = (
            PALE_PINK if is_focus else "#EAF7FF"
        )

        track_color = (
            TRACK if is_focus else "#D4EDFF"
        )

        # Circle background

        self.canvas.create_oval(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            fill=background,
            outline=track_color,
            width=10
        )

        # Circular progress ring

        progress = self.scheduler.progress()

        extent = -360 * progress

        if progress >= 0.999:

            self.canvas.create_oval(
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius,
                outline=ring_color,
                width=10
            )

        elif progress > 0:

            self.canvas.create_arc(
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius,
                start=90,
                extent=extent,
                style="arc",
                outline=ring_color,
                width=10
            )

        # Clock tick marks

        for index in range(60):

            angle = math.radians(
                index * 6 - 90
            )

            outer_radius = 82

            inner_radius = (
                74 if index % 5 == 0 else 78
            )

            x1 = cx + math.cos(angle) * outer_radius
            y1 = cy + math.sin(angle) * outer_radius

            x2 = cx + math.cos(angle) * inner_radius
            y2 = cy + math.sin(angle) * inner_radius

            self.canvas.create_line(
                x1,
                y1,
                x2,
                y2,
                fill=(
                    "#F3A8C9"
                    if is_focus
                    else "#9ACFEE"
                ),
                width=(
                    2 if index % 5 == 0 else 1
                )
            )

        # Yellow progress indicator

        if progress > 0:

            angle = math.radians(
                -90 + 360 * progress
            )

            dot_x = (
                cx + math.cos(angle) * radius
            )

            dot_y = (
                cy + math.sin(angle) * radius
            )

            self.canvas.create_oval(
                dot_x - 7,
                dot_y - 7,
                dot_x + 7,
                dot_y + 7,
                fill=YELLOW,
                outline=CREAM,
                width=2
            )

        # Status message

        if self.scheduler.state == "Paused":

            status_text = "Paused"

        elif self.scheduler.state == "Idle":

            status_text = "Stopped"

        elif self.scheduler.state == "Finished":

            status_text = "Completed!"

        elif is_focus:

            status_text = "Stay focused!"

        else:

            status_text = "Take it easy."

        self.canvas.create_text(
            cx,
            cy - 38,
            text=status_text,
            fill=MUTED,
            font=(FONT, 12)
        )

        # Countdown text

        self.canvas.create_text(
            cx,
            cy + 2,
            text=timer_text,
            fill=TEXT,
            font=(FONT, timer_font, "bold")
        )

        self.canvas.create_text(
            cx,
            cy + 40,
            text=(
                "You've got this!"
                if is_focus
                else "Enjoy your break."
            ),
            fill=MUTED,
            font=(FONT, 11)
        )


    # ====================================
    # Reminder Functions
    # ====================================

    def notify(self, messages):

        try:

            self.audio.play_sound(
                self.sound_var.get()
            )

            self.feedback_var.set(
                "Reminder triggered."
            )

        except (OSError, pygame.error) as error:

            self.feedback_var.set(
                str(error)
            )

        if self.popup_var.get():

            self.popup.show(messages)

    def trigger(self):

        self.notify(
            REMINDER_MESSAGES
        )

    def phase_changed(self, phase):

        if phase == "Focus":

            self.notify(
                FOCUS_MESSAGES
            )

        elif phase == "Break":

            self.notify(
                BREAK_MESSAGES
            )

        elif phase == "Long Break":

            self.notify(
                LONG_BREAK_MESSAGES
            )

        elif phase == "Finished":

            self.notify([
                "Great work! Your session is complete."
            ])

    def dismiss_reminder(self):

        self.audio.stop_sound()

        self.feedback_var.set(
            "Reminder dismissed."
        )


    # ====================================
    # Timer Controls
    # ====================================

    def apply_settings(self, event=None):

        self.audio.stop_sound()
        self.popup.close()

        self.scheduler.start(
            FOCUS_OPTIONS[
                self.focus_var.get()
            ],
            BREAK_OPTIONS[
                self.break_var.get()
            ],
            int(self.count_var.get()),
            self.repeat_var.get()
        )

        self.feedback_var.set(
            "Focus session started."
        )

    def toggle_pause(self):

        if self.scheduler.state == "Timing":

            self.scheduler.pause()
            self.scheduler.cancel_test()

            self.audio.stop_sound()
            self.popup.close()

            self.feedback_var.set(
                "Paused."
            )

        elif self.scheduler.state == "Paused":

            self.scheduler.resume()

            self.feedback_var.set(
                "Resumed."
            )

        else:

            self.apply_settings()

    def skip(self):

        self.audio.stop_sound()
        self.popup.close()

        self.scheduler.skip()

    def reset(self):

        self.audio.stop_sound()
        self.popup.close()

        self.scheduler.start(
            FOCUS_OPTIONS[
                self.focus_var.get()
            ],
            BREAK_OPTIONS[
                self.break_var.get()
            ],
            int(self.count_var.get()),
            self.repeat_var.get(),
            reset_count=True
        )

        self.feedback_var.set(
            "Pomodoro timer reset."
        )

    def stop(self):

        self.scheduler.stop()

        self.audio.stop_sound()
        self.popup.close()

        self.feedback_var.set(
            "Pomodoro timer stopped."
        )

    def test(self):

        self.scheduler.test_in_3s()

        self.feedback_var.set(
            "Test reminder in 3 seconds."
        )

    def update_repeat(self):

        self.scheduler.repeat = (
            self.repeat_var.get()
        )

    def update_popup(self):

        if not self.popup_var.get():

            self.popup.close()

    def escape(self, event=None):

        self.scheduler.cancel_test()

        self.audio.stop_sound()
        self.popup.close()

        self.feedback_var.set(
            "Reminder dismissed."
        )

        return "break"


    # ====================================
    # Update Interface
    # ====================================

    def update_status(self):

        self.draw_timer()

        phase = self.scheduler.phase

        if phase == "Focus":

            self.phase_label.configure(
                text="✦  TIME TO FOCUS  ✦",
                fg_color=YELLOW,
                text_color=TEXT
            )

            self.alert_progress.configure(
                text=(
                    f"Alerts: "
                    f"{self.scheduler.played_count}"
                    f" / {self.scheduler.alert_count}"
                )
            )

        elif phase == "Long Break":

            self.phase_label.configure(
                text="✦  LONG BREAK  ✦",
                fg_color=BLUE,
                text_color=DARK_BLUE
            )

            self.alert_progress.configure(
                text="Enjoy your long break!"
            )

        else:

            self.phase_label.configure(
                text="✦  TAKE A BREAK  ✦",
                fg_color=BLUE,
                text_color=DARK_BLUE
            )

            self.alert_progress.configure(
                text="Random alerts paused."
            )

        # Update play / pause button

        if self.scheduler.state == "Timing":

            self.pause_button.configure(
                text="Ⅱ"
            )

        else:

            self.pause_button.configure(
                text="▶"
            )

        # Completed Pomodoros

        completed = (
            self.scheduler.completed_pomodoros
        )

        self.completed_label.configure(
            text=f"{completed} sessions completed"
        )

        heart_count = (
            completed
            % POMODOROS_BEFORE_LONG_BREAK
        )

        if (
            phase == "Long Break"
            and completed > 0
        ):

            heart_count = 4

        for index, heart in enumerate(self.hearts):

            heart.configure(
                text_color=(
                    PINK
                    if index < heart_count
                    else TRACK
                )
            )

        self.update_id = self.after(
            100,
            self.update_status
        )


    # ====================================
    # Close Application
    # ====================================

    def close(self):

        if self.update_id is not None:

            self.after_cancel(
                self.update_id
            )

            self.update_id = None

        self.scheduler.stop()

        self.audio.stop_sound()
        self.popup.close()

        if pygame.mixer.get_init():

            pygame.mixer.quit()

        self.destroy()


# ========================================
# Run Application
# ========================================

if __name__ == "__main__":

    app = WakeSnap()

    app.mainloop()
