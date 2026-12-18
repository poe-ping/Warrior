import math
import random
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import pygame


SOUND_FILES = {
    "Door Knock": "knock.wav",
    "ASMR": "asmr.wav",
    "ASMR Again": "asmr1.wav",
    "Mystery": "mystery.wav",
}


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
                    "Add at least one WAV sound to assets/sounds."
                )
            filename = random.choice(available)
        else:
            filename = SOUND_FILES[selection]

        path = self.sound_directory / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Sound file not found: assets/sounds/{filename}"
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


class Scheduler:
    def __init__(self, root, on_trigger):
        self.root = root
        self.on_trigger = on_trigger
        self.state = "Idle"
        self.timer_id = None
        self.test_id = None
        self.deadline = 0.0
        self.remaining = 0.0
        self.interval = (5.0, 5.0)

    def start(self, minimum, maximum):
        if self.state == "Timing":
            return

        if not (
            math.isfinite(minimum)
            and math.isfinite(maximum)
            and 0 < minimum <= maximum <= 86400
        ):
            raise ValueError(
                "Enter intervals greater than 0 seconds and at most 24 hours. "
                "The minimum must be less than or equal to the maximum."
            )

        if self.state == "Paused" and self.interval == (minimum, maximum):
            delay = self.remaining
        else:
            self.interval = (minimum, maximum)
            delay = random.uniform(*self.interval)

        self.state = "Timing"
        self._schedule(delay)

    def _schedule(self, delay):
        self.deadline = time.monotonic() + delay
        self.timer_id = self.root.after(
            max(1, math.ceil(delay * 1000)), self._trigger
        )

    def _trigger(self):
        self.timer_id = None
        self._schedule(random.uniform(*self.interval))
        self.on_trigger()

    def seconds_left(self):
        if self.state == "Timing":
            return max(0.0, self.deadline - time.monotonic())
        return self.remaining

    def pause(self):
        if self.timer_id is None:
            return

        self.remaining = self.seconds_left()
        self.root.after_cancel(self.timer_id)
        self.timer_id = None
        self.state = "Paused"

    def test_in_3s(self):
        self.cancel_test()
        self.test_id = self.root.after(3000, self._run_test)

    def _run_test(self):
        self.test_id = None
        self.on_trigger()

    def cancel_test(self):
        if self.test_id is not None:
            self.root.after_cancel(self.test_id)
            self.test_id = None

    def stop(self):
        self.pause()
        self.cancel_test()
        self.remaining = 0.0
        self.state = "Idle"


def main():
    root = tk.Tk()
    root.title("WakeSnap — Member A Test")

    sound_directory = Path(__file__).resolve().parent / "assets" / "sounds"
    audio = AudioPlayer(sound_directory)

    mode = tk.StringVar(value="Fixed")
    minimum = tk.StringVar(value="5")
    maximum = tk.StringVar(value="8")
    sound = tk.StringVar(value="Door Knock")
    status = tk.StringVar()
    feedback = tk.StringVar()

    def trigger():
        try:
            audio.play_sound(sound.get())
            feedback.set("Alert sound played.")
        except (OSError, pygame.error) as error:
            feedback.set(str(error))

    scheduler = Scheduler(root, trigger)

    def start():
        try:
            low = float(minimum.get())
            high = float(maximum.get()) if mode.get() == "Random" else low
        except ValueError:
            messagebox.showerror(
                "Invalid interval",
                "Enter a number for each required interval.",
                parent=root,
            )
            return

        try:
            scheduler.start(low, high)
        except ValueError as error:
            messagebox.showerror("Invalid interval", str(error), parent=root)

    def test():
        scheduler.test_in_3s()
        feedback.set("Test sound will play in 3 seconds.")

    def escape(event=None):
        scheduler.cancel_test()
        audio.stop_sound()
        feedback.set("Sound stopped. Any pending test was canceled.")

    def close():
        scheduler.stop()
        audio.stop_sound()
        root.destroy()

    def update_status():
        status.set(f"{scheduler.state}  |  {scheduler.seconds_left():.1f} s")
        root.after(100, update_status)

    panel = ttk.Frame(root, padding=12)
    panel.pack(fill="both", expand=True)

    ttk.Label(panel, textvariable=status).pack()
    ttk.Combobox(
        panel, textvariable=mode, values=("Fixed", "Random"), state="readonly"
    ).pack(fill="x")

    ttk.Label(panel, text="Fixed interval or random minimum (seconds)").pack(
        anchor="w"
    )
    ttk.Entry(panel, textvariable=minimum).pack(fill="x")

    ttk.Label(panel, text="Random maximum (seconds)").pack(anchor="w")
    ttk.Entry(panel, textvariable=maximum).pack(fill="x")

    ttk.Combobox(
        panel,
        textvariable=sound,
        values=(*SOUND_FILES, "Random Sound"),
        state="readonly",
    ).pack(fill="x")

    buttons = ttk.Frame(panel)
    buttons.pack(fill="x", pady=8)
    ttk.Button(buttons, text="Start / Resume", command=start).pack(side="left")
    ttk.Button(buttons, text="Pause", command=scheduler.pause).pack(side="left")
    ttk.Button(buttons, text="Test in 3s", command=test).pack(side="left")
    ttk.Label(panel, textvariable=feedback, wraplength=280).pack(anchor="w")

    root.bind("<Escape>", escape)
    root.protocol("WM_DELETE_WINDOW", close)
    update_status()
    root.mainloop()


if __name__ == "__main__":
    main()
