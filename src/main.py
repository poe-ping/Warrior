import datetime, json, math, random, sys, time, tkinter as tk
from pathlib import Path
import customtkinter as ctk
import pygame
from bee_guide import BeeEyeGuide


ctk.set_appearance_mode("light")
PINK, LIGHT_PINK, PALE_PINK, DARK_PINK = "#FF599F", "#FFB5D5", "#FFF1F6", "#E84389"
BLUE, DARK_BLUE = "#A9DCFF", "#387CA8"
YELLOW, DARK_YELLOW = "#FFE58A", "#9B732A"
CREAM, TEXT, MUTED, TRACK, FONT = "#FFF9EE", "#A82D67", "#B95483", "#FFD5E7", "Arial"

SOUND_FILES = {
    "Door Knock": "knock.wav",
    "ASMR": "asmr.wav",
    "ASMR Again": "asmr1.wav",
    "Mystery": "mystery.wav",
    "PayPay": "paypay01020.mp3",
    "Ohayo": "ohayo-7tb.mp3",
    "Too Slow": "sonic-youre-too-slow.mp3",
    "Movie": "movie_1.mp3",
}
AUDIO_EXTS = {".wav", ".mp3", ".ogg"}

FOCUS_OPTIONS = {"5 min": 5, "10 min": 10, "15 min": 15, "25 min": 25, "30 min": 30, "45 min": 45, "1 hour": 60, "2 hours": 120}
BREAK_OPTIONS = {"5 min": 5, "10 min": 10, "15 min": 15, "20 min": 20, "30 min": 30}
REMINDER_MESSAGES = ["Feeling sleepy?", "Still awake?", "Time to stretch!", "Take a sip of water!", "Ready to focus?"]

STATS_FILE = Path.home() / ".wakesnap_stats.json"
DEFAULT_FRIENDS = [
    {"name": "Kita", "today": 95, "week": 420},
    {"name": "Nitta", "today": 70, "week": 360},
    {"name": "Yuta", "today": 50, "week": 290},
]
MODE_COLORS = [BLUE, YELLOW, PINK, "#C5B4FF", "#9EE6C8", "#FFB88C", "#A6E3E9", "#F7A8B8"]


class StatsStore:
    def __init__(self, path: Path = STATS_FILE):
        self.path = path
        self.data = self._load()

    def _today_key(self):
        return datetime.date.today().isoformat()

    def _week_key(self, dt: datetime.date | None = None):
        d = dt or datetime.date.today()
        y, w, _ = d.isocalendar()
        return f"{y}-W{w:02d}"

    def _load(self):
        base = {
            "days": {},
            "weeks": {},
            "daily_modes": {},
            "weekly_modes": {},
            "daily_events": {},
            "weekly_events": {},
            "skips": 0,
            "alerts": 0,
            "friends": list(DEFAULT_FRIENDS),
        }
        if self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                base.update({k: v for k, v in loaded.items() if k in base})
            except Exception:
                pass
        return base

    def save(self):
        try:
            self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _bump_event(self, field: str):
        dk, wk = self._today_key(), self._week_key()
        de = self.data["daily_events"].setdefault(dk, {"sessions": 0, "alerts": 0, "skips": 0})
        we = self.data["weekly_events"].setdefault(wk, {"sessions": 0, "alerts": 0, "skips": 0})
        de[field] = de.get(field, 0) + 1
        we[field] = we.get(field, 0) + 1

    def add_focus_minutes(self, minutes: int, mode_label: str | None = None):
        dk, wk = self._today_key(), self._week_key()
        self.data["days"][dk] = self.data["days"].get(dk, 0) + minutes
        self.data["weeks"][wk] = self.data["weeks"].get(wk, 0) + minutes
        label = mode_label or f"{minutes} min"
        day_modes = self.data["daily_modes"].setdefault(dk, {})
        day_modes[label] = day_modes.get(label, 0) + minutes
        week_modes = self.data["weekly_modes"].setdefault(wk, {})
        week_modes[label] = week_modes.get(label, 0) + minutes
        self._bump_event("sessions")
        self.save()

    def record_skip(self):
        self.data["skips"] = self.data.get("skips", 0) + 1
        self._bump_event("skips")
        self.save()

    def record_alert(self):
        self.data["alerts"] = self.data.get("alerts", 0) + 1
        self._bump_event("alerts")
        self.save()

    def today_minutes(self):
        return self.data["days"].get(self._today_key(), 0)

    def week_minutes(self):
        return self.data["weeks"].get(self._week_key(), 0)

    def feedback_tip(self):
        alerts = self.data.get("alerts", 0)
        skips = self.data.get("skips", 0)
        today = self.today_minutes()
        if alerts >= 3 and skips / alerts >= 0.5:
            return "Tip: High skip rate — try Random alerts 1–2."
        if today >= 100:
            return "Tip: Strong day! Check Week view for pacing."
        if alerts > 0 and skips == 0:
            return "Tip: Great rhythm — alerts aren't interrupting you."
        return "Tip: Finish a session to update modes & finish sound."

    def _collect_mode_labels(self, modes):
        labels = []
        for opt in FOCUS_OPTIONS:
            if any(opt in m for m in modes):
                labels.append(opt)
        for m in modes:
            for k in m:
                if k not in labels:
                    labels.append(k)
        return labels

    def chart_series(self, gran="day"):
        if gran == "week":
            today = datetime.date.today()
            keys, labels, modes, events = [], [], [], []
            seen = set()
            for offset in range(5 * 7, -1, -7):
                d = today - datetime.timedelta(days=offset)
                wk = self._week_key(d)
                if wk in seen:
                    continue
                seen.add(wk)
                keys.append(wk)
                labels.append(wk.split("-")[1])
                m = dict(self.data["weekly_modes"].get(wk, {}))
                if not m and self.data["weeks"].get(wk, 0) > 0:
                    m = {"Recorded": self.data["weeks"][wk]}
                modes.append(m)
                events.append(dict(self.data["weekly_events"].get(wk, {"sessions": 0, "alerts": 0, "skips": 0})))
            return labels, modes, self._collect_mode_labels(modes), events

        today = datetime.date.today()
        keys = [(today - datetime.timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
        labels = [datetime.date.fromisoformat(k).strftime("%a") for k in keys]
        modes, events = [], []
        for k in keys:
            m = dict(self.data["daily_modes"].get(k, {}))
            if not m and self.data["days"].get(k, 0) > 0:
                m = {"Recorded": self.data["days"][k]}
            modes.append(m)
            events.append(dict(self.data["daily_events"].get(k, {"sessions": 0, "alerts": 0, "skips": 0})))
        return labels, modes, self._collect_mode_labels(modes), events

    def leaderboard(self, mode="today"):
        me_val = self.today_minutes() if mode == "today" else self.week_minutes()
        rows = [{"name": "You", "mins": me_val, "is_me": True}]
        for f in self.data["friends"]:
            rows.append({"name": f["name"], "mins": f[mode], "is_me": False})
        rows.sort(key=lambda r: r["mins"], reverse=True)
        return rows


class AudioPlayer:
    def __init__(self, sound_dir: Path):
        self.sound_dir = sound_dir
        self.channel = None

    def _play_path(self, path: Path):
        if not path.is_file():
            raise FileNotFoundError(f"Sound file not found: {path.name}")
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        sound = pygame.mixer.Sound(str(path))
        sound.set_volume(0.45)
        self.stop_sound()
        self.channel = sound.play()

    def list_alert_names(self) -> list[str]:
        names = [k for k, fn in SOUND_FILES.items() if (self.sound_dir / fn).is_file()]
        if self.sound_dir.is_dir():
            known = set(SOUND_FILES.values())
            for p in sorted(self.sound_dir.iterdir(), key=lambda x: x.name.lower()):
                if p.is_file() and p.suffix.lower() in AUDIO_EXTS and p.name not in known:
                    names.append(p.stem)
        return [*names, "Random Sound"]

    def list_finish_map(self) -> dict[str, Path]:
        finish_dir = self.sound_dir / "finish"
        if not finish_dir.is_dir():
            return {}
        return {
            p.stem: p
            for p in sorted(finish_dir.iterdir(), key=lambda x: x.name.lower())
            if p.is_file() and p.suffix.lower() in AUDIO_EXTS
        }

    def preview_alert(self, sel: str):
        if sel == "Random Sound":
            return
        if sel in SOUND_FILES:
            p = self.sound_dir / SOUND_FILES[sel]
        else:
            p = next((x for x in self.sound_dir.iterdir() if x.is_file() and x.suffix.lower() in AUDIO_EXTS and x.stem == sel), None)
        if p:
            self._play_path(p)

    def preview_finish(self, sel: str):
        if sel == "Random Finish":
            return
        p = self.list_finish_map().get(sel)
        if p:
            self._play_path(p)

    def play_sound(self, sel):
        self.stop_sound()
        available = [f for f in SOUND_FILES.values() if (self.sound_dir / f).is_file()]
        if sel == "Random Sound":
            extras = [
                p.name for p in self.sound_dir.iterdir()
                if p.is_file() and p.suffix.lower() in AUDIO_EXTS and p.name not in {"knock.wav", "asmr.wav", "asmr1.wav", "mystery.wav"}
            ]
            pool = list(dict.fromkeys(available + extras))
            if not pool:
                raise FileNotFoundError("No sound files found.")
            fn = random.choice(pool)
        else:
            fn = SOUND_FILES.get(sel)
            if not fn:
                match = next((p.name for p in self.sound_dir.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS and p.stem == sel), None)
                if not match:
                    raise FileNotFoundError(f"Sound not found: {sel}")
                fn = match
        self._play_path(self.sound_dir / fn)

    def play_finish_sound(self, sel: str = "Random Finish"):
        self.stop_sound()
        fmap = self.list_finish_map()
        if not fmap:
            return
        if sel != "Random Finish" and sel in fmap:
            self._play_path(fmap[sel])
            return
        self._play_path(random.choice(list(fmap.values())))

    def stop_sound(self):
        if self.channel:
            try:
                self.channel.stop()
            except Exception:
                pass
            self.channel = None


class ReminderPopup:
    def __init__(self, root, on_dismiss):
        self.root, self.on_dismiss, self.window, self.last = root, on_dismiss, None, None
    def show(self, msgs=None):
        self.close()
        msgs = msgs or REMINDER_MESSAGES
        pool = [m for m in msgs if m != self.last] or msgs
        msg = random.choice(pool); self.last = msg
        w = self.window = ctk.CTkToplevel(self.root)
        w.title("WakeSnap"); w.configure(fg_color=LIGHT_PINK); w.resizable(False, False); w.attributes("-topmost", True)
        x = (self.root.winfo_screenwidth() - 400) // 2; y = (self.root.winfo_screenheight() - 210) // 2
        w.geometry(f"400x210+{x}+{y}")
        card = ctk.CTkFrame(w, fg_color=CREAM, corner_radius=20); card.pack(fill="both", expand=True, padx=14, pady=14)
        ctk.CTkLabel(card, text=msg, font=(FONT, 22, "bold"), text_color=TEXT, wraplength=340).pack(expand=True, padx=12)
        ctk.CTkButton(card, text="Esc to dismiss", fg_color=BLUE, text_color=DARK_BLUE, command=self.dismiss).pack(pady=(0, 12))
        w.bind("<Escape>", self.dismiss); w.protocol("WM_DELETE_WINDOW", self.dismiss); w.lift(); w.focus_force()
    def dismiss(self, _=None):
        self.close(); self.on_dismiss(); return "break"
    def close(self):
        if self.window and self.window.winfo_exists(): self.window.destroy()
        self.window = None


class Scheduler:
    def __init__(self, root, on_trigger, on_phase, on_session_complete=None):
        self.root, self.on_trigger, self.on_phase = root, on_trigger, on_phase
        self.on_session_complete = on_session_complete
        self.state, self.phase = "Idle", "Focus"
        self.focus_min, self.break_min, self.alert_cnt, self.repeat = 25, 5, 3, True
        self.duration, self.start_time, self.elapsed = 25 * 60, 0.0, 0.0
        self.completed, self.alert_times, self.played = 0, [], 0
        self.timer_id = self.test_id = None
    def preview(self, f, b, c, rep):
        self.focus_min, self.break_min, self.alert_cnt, self.repeat = f, b, c, rep
        if self.state in ("Idle", "Finished"):
            self.phase, self.duration, self.elapsed, self.alert_times, self.played = "Focus", f * 60, 0.0, [], 0
    def start(self, f, b, c, rep, reset=False):
        self.stop(); self.focus_min, self.break_min, self.alert_cnt, self.repeat = f, b, c, rep
        if reset: self.completed = 0
        self._start_phase("Focus")
    def _start_phase(self, phase):
        self.phase, self.elapsed, self.played = phase, 0.0, 0
        self.duration = (self.focus_min if phase == "Focus" else (15 if phase == "Long Break" else self.break_min)) * 60
        self.alert_times = []
        if phase == "Focus" and self.alert_cnt > 0:
            sec = self.duration / self.alert_cnt
            self.alert_times = [random.uniform(i * sec + sec * 0.2, (i + 1) * sec - sec * 0.2) for i in range(self.alert_cnt)]
        self.start_time, self.state = time.monotonic(), "Timing"
        self.timer_id = self.root.after(100, self._tick)
    def _tick(self):
        self.timer_id = None
        if self.state != "Timing": return
        el = time.monotonic() - self.start_time
        if el >= self.duration: self._finish(); return
        if self.phase == "Focus":
            due = False
            while self.played < self.alert_cnt and el >= self.alert_times[self.played]:
                self.played += 1; due = True
            if due: self.on_trigger()
        self.timer_id = self.root.after(100, self._tick)
    def _finish(self, ok=True):
        self.cancel_test()
        if self.phase == "Focus":
            if ok:
                self.completed += 1
                if self.on_session_complete:
                    self.on_session_complete(self.focus_min)
            nxt = "Long Break" if (ok and self.completed > 0 and self.completed % 4 == 0) else "Break"
            self._start_phase(nxt); self.on_phase(nxt)
        elif self.repeat:
            self._start_phase("Focus"); self.on_phase("Focus")
        else:
            self.state, self.elapsed = "Finished", self.duration; self.on_phase("Finished")
    def left(self):
        if self.state == "Timing": return max(0, self.duration - (time.monotonic() - self.start_time))
        if self.state == "Paused": return max(0, self.duration - self.elapsed)
        return float(self.duration)
    def progress(self):
        return max(0, min(1, self.left() / self.duration)) if self.duration > 0 else 0
    def pause(self):
        if self.state == "Timing":
            self.elapsed = time.monotonic() - self.start_time
            if self.timer_id: self.root.after_cancel(self.timer_id); self.timer_id = None
            self.state = "Paused"
    def resume(self):
        if self.state == "Paused":
            self.start_time = time.monotonic() - self.elapsed; self.state = "Timing"; self._tick()
    def skip(self):
        if self.state in ("Timing", "Paused"):
            if self.timer_id: self.root.after_cancel(self.timer_id); self.timer_id = None
            self.cancel_test(); self._finish(False)
    def test_3s(self):
        self.cancel_test(); self.test_id = self.root.after(3000, self._run_test)
    def _run_test(self): self.test_id = None; self.on_trigger()
    def cancel_test(self):
        if self.test_id: self.root.after_cancel(self.test_id); self.test_id = None
    def stop(self):
        if self.timer_id: self.root.after_cancel(self.timer_id); self.timer_id = None
        self.cancel_test(); self.state, self.phase, self.elapsed, self.played = "Idle", "Focus", 0.0, 0
        self.duration = self.focus_min * 60


class WakeSnap(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("WakeSnap"); self.geometry("360x620"); self.resizable(True, True); self.minsize(340, 560)
        self.configure(fg_color=LIGHT_PINK); self.attributes("-topmost", True)
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        sdir = base / "assets" / "sounds"
        if not sdir.is_dir(): sdir = Path(__file__).resolve().parent / "assets" / "sounds"
        pdir = base / "assets" / "photos"
        if not pdir.is_dir(): pdir = Path(__file__).resolve().parent / "assets" / "photos"
        bee_icon = pdir / "bee.png"
        self.stats = StatsStore()
        self.audio = AudioPlayer(sdir)
        self.popup = ReminderPopup(self, self.dismiss_reminder)
        self.bee_guide = BeeEyeGuide(self, icon_path=bee_icon if bee_icon.exists() else None)
        self.scheduler = Scheduler(self, self.trigger, self.phase_changed, on_session_complete=self.on_session_complete)
        self.focus_var, self.break_var, self.count_var = tk.StringVar(value="25 min"), tk.StringVar(value="5 min"), tk.StringVar(value="3")
        self.sound_var = tk.StringVar(value="Random Sound")
        self.finish_var = tk.StringVar(value="Random Finish")
        self.repeat_var, self.popup_var = tk.BooleanVar(value=True), tk.BooleanVar(value=True)
        self.feedback_var = tk.StringVar(value="Choose options and press ▶ to start.")
        self.board_mode = "today"
        self.chart_gran = "day"
        self._bar_hitboxes = []
        self.update_id = None
        self.build_ui()
        self.bind("<Escape>", self.escape); self.protocol("WM_DELETE_WINDOW", self.close)
        self.apply_settings(auto_start=False); self.update_status()

    def build_ui(self):
        p = ctk.CTkFrame(self, fg_color=LIGHT_PINK, corner_radius=0); p.pack(fill="both", expand=True)
        hdr = ctk.CTkFrame(p, fg_color="transparent"); hdr.pack(fill="x", padx=12, pady=(8, 2))
        logo = ctk.CTkFrame(hdr, width=32, height=32, corner_radius=10, fg_color=PINK); logo.pack(side="left"); logo.pack_propagate(False)
        ctk.CTkLabel(logo, text="W", font=(FONT, 18, "bold"), text_color="white").pack(expand=True)
        tf = ctk.CTkFrame(hdr, fg_color="transparent"); tf.pack(side="left", padx=8)
        ctk.CTkLabel(tf, text="WakeSnap", font=(FONT, 18, "bold"), text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(tf, text="Focus + local stats & friends.", font=(FONT, 9), text_color=MUTED).pack(anchor="w")

        tabs = ctk.CTkFrame(p, fg_color="transparent"); tabs.pack(fill="x", padx=10, pady=(2, 4))
        self.tab_timer_btn = ctk.CTkButton(tabs, text="Timer", height=26, corner_radius=10, command=lambda: self.switch_tab("timer"))
        self.tab_timer_btn.pack(side="left", fill="x", expand=True, padx=(0, 3))
        self.tab_stats_btn = ctk.CTkButton(tabs, text="Stats & Friends", height=26, corner_radius=10, command=lambda: self.switch_tab("stats"))
        self.tab_stats_btn.pack(side="left", fill="x", expand=True, padx=(3, 0))

        self.timer_page = ctk.CTkFrame(p, fg_color="transparent")
        self.stats_page = ctk.CTkFrame(p, fg_color="transparent")
        self.build_timer_page(self.timer_page)
        self.build_stats_page(self.stats_page)
        self.switch_tab("timer")

    def switch_tab(self, name):
        if name == "timer":
            self.stats_page.pack_forget()
            self.timer_page.pack(fill="both", expand=True)
            self.tab_timer_btn.configure(fg_color=PINK, text_color="white")
            self.tab_stats_btn.configure(fg_color=CREAM, text_color=TEXT)
        else:
            self.timer_page.pack_forget()
            self.stats_page.pack(fill="both", expand=True)
            self.tab_stats_btn.configure(fg_color=PINK, text_color="white")
            self.tab_timer_btn.configure(fg_color=CREAM, text_color=TEXT)
            self.refresh_stats_ui()

    def build_timer_page(self, p):
        card = ctk.CTkFrame(p, fg_color=CREAM, corner_radius=18); card.pack(fill="x", padx=10, pady=2)
        self.phase_label = ctk.CTkLabel(card, text="✦  TIME TO FOCUS  ✦", font=(FONT, 10, "bold"), fg_color=YELLOW, text_color=TEXT, corner_radius=12, width=150, height=22)
        self.phase_label.pack(pady=(7, 0))
        self.canvas = tk.Canvas(card, width=156, height=140, bg=CREAM, highlightthickness=0, bd=0); self.canvas.pack(pady=(2, 0))
        hf = ctk.CTkFrame(card, fg_color="transparent"); hf.pack()
        self.hearts = [ctk.CTkLabel(hf, text="♥", font=(FONT, 14), text_color=TRACK, width=18) for _ in range(4)]
        for h in self.hearts: h.pack(side="left", padx=2)
        sr = ctk.CTkFrame(card, fg_color="transparent"); sr.pack()
        self.completed_label = ctk.CTkLabel(sr, text="0 sessions", font=(FONT, 9), text_color=MUTED); self.completed_label.pack(side="left", padx=4)
        self.alert_progress = ctk.CTkLabel(sr, text="• Alerts 0/3", font=(FONT, 9), text_color=MUTED); self.alert_progress.pack(side="left", padx=4)
        ctrl = ctk.CTkFrame(card, fg_color="transparent"); ctrl.pack(pady=(4, 7))
        ctk.CTkButton(ctrl, text="↻", width=36, height=36, corner_radius=18, fg_color=BLUE, text_color=DARK_BLUE, command=self.reset).pack(side="left", padx=8)
        self.pause_button = ctk.CTkButton(ctrl, text="▶", width=50, height=50, corner_radius=25, fg_color=PINK, hover_color=DARK_PINK, text_color="white", font=(FONT, 20, "bold"), command=self.toggle_pause)
        self.pause_button.pack(side="left", padx=8)
        ctk.CTkButton(ctrl, text="»", width=36, height=36, corner_radius=18, fg_color=YELLOW, text_color=DARK_YELLOW, command=self.skip).pack(side="left", padx=8)

        df = ctk.CTkFrame(p, fg_color="transparent"); df.pack(fill="x", padx=10, pady=3); df.grid_columnconfigure((0, 1), weight=1)
        fc = ctk.CTkFrame(df, fg_color=BLUE, corner_radius=12); fc.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        ctk.CTkLabel(fc, text="Focus time", font=(FONT, 10, "bold"), text_color=DARK_BLUE).pack(anchor="w", padx=8, pady=(5, 1))
        ctk.CTkOptionMenu(fc, values=list(FOCUS_OPTIONS), variable=self.focus_var, command=self.on_opt, fg_color=CREAM, button_color="#78C6FA", text_color=DARK_BLUE, height=24).pack(fill="x", padx=6, pady=(0, 6))
        bc = ctk.CTkFrame(df, fg_color=YELLOW, corner_radius=12); bc.grid(row=0, column=1, sticky="nsew", padx=(4, 0))
        ctk.CTkLabel(bc, text="Break time", font=(FONT, 10, "bold"), text_color=DARK_YELLOW).pack(anchor="w", padx=8, pady=(5, 1))
        ctk.CTkOptionMenu(bc, values=list(BREAK_OPTIONS), variable=self.break_var, command=self.on_opt, fg_color=CREAM, button_color="#F4C94F", text_color=DARK_YELLOW, height=24).pack(fill="x", padx=6, pady=(0, 6))

        st = ctk.CTkFrame(p, fg_color=CREAM, corner_radius=14); st.pack(fill="x", padx=10, pady=3)
        r1 = ctk.CTkFrame(st, fg_color="transparent"); r1.pack(fill="x", padx=10, pady=(6, 2))
        ctk.CTkLabel(r1, text="Random alerts", font=(FONT, 10, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkOptionMenu(r1, values=["1", "2", "3", "4"], variable=self.count_var, command=self.on_opt, fg_color=PALE_PINK, button_color=PINK, text_color=TEXT, width=74, height=23).pack(side="right")

        # 两栏音频选择：左=提示音，右=完成音，点击即试听
        r2 = ctk.CTkFrame(st, fg_color="transparent"); r2.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(r2, text="Sound", font=(FONT, 10, "bold"), text_color=TEXT).pack(side="left")
        finish_vals = ["Random Finish", *self.audio.list_finish_map().keys()]
        ctk.CTkOptionMenu(
            r2, values=finish_vals, variable=self.finish_var, command=self.on_finish_select,
            fg_color="#EAF7FF", button_color=BLUE, text_color=DARK_BLUE, width=106, height=23,
        ).pack(side="right", padx=(4, 0))
        ctk.CTkOptionMenu(
            r2, values=self.audio.list_alert_names(), variable=self.sound_var, command=self.on_alert_select,
            fg_color=PALE_PINK, button_color=PINK, text_color=TEXT, width=106, height=23,
        ).pack(side="right")

        ctk.CTkSwitch(st, text="Friendly reminders", variable=self.popup_var, command=self.upd_pop, progress_color=PINK, text_color=TEXT, font=(FONT, 10), switch_width=30, switch_height=15).pack(anchor="w", padx=10, pady=2)
        ctk.CTkSwitch(st, text="Auto repeat", variable=self.repeat_var, command=self.upd_rep, progress_color=PINK, text_color=TEXT, font=(FONT, 10), switch_width=30, switch_height=15).pack(anchor="w", padx=10, pady=(2, 6))

        bb = ctk.CTkFrame(p, fg_color="transparent"); bb.pack(fill="x", padx=10, pady=(3, 0))
        ctk.CTkButton(bb, text="Test in 3s", fg_color=BLUE, text_color=DARK_BLUE, height=26, command=self.test).pack(side="left", fill="x", expand=True, padx=(0, 3))
        ctk.CTkButton(bb, text="Eye-Bee", fg_color=YELLOW, text_color=DARK_YELLOW, height=26, command=self.start_bee_guide).pack(side="left", fill="x", expand=True, padx=(3, 3))
        ctk.CTkButton(bb, text="Stop", fg_color=PINK, text_color="white", height=26, command=self.stop).pack(side="left", fill="x", expand=True, padx=(3, 0))
        ctk.CTkLabel(p, textvariable=self.feedback_var, font=(FONT, 9), text_color=TEXT).pack(pady=(2, 0))
        ctk.CTkLabel(p, text="✦ Make today a little sweeter. ✦", font=(FONT, 9, "italic"), text_color=MUTED).pack(pady=(0, 4))

    def on_alert_select(self, choice: str):
        try:
            self.audio.preview_alert(choice)
            self.feedback_var.set(f"Alert: {choice}")
        except Exception as e:
            self.feedback_var.set(str(e))

    def on_finish_select(self, choice: str):
        try:
            self.audio.preview_finish(choice)
            self.feedback_var.set(f"Finish: {choice}")
        except Exception as e:
            self.feedback_var.set(str(e))

    def build_stats_page(self, p):
        summary = ctk.CTkFrame(p, fg_color="transparent"); summary.pack(fill="x", padx=10, pady=2)
        summary.grid_columnconfigure((0, 1), weight=1)
        c1 = ctk.CTkFrame(summary, fg_color=BLUE, corner_radius=14); c1.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        ctk.CTkLabel(c1, text="Today Focus", font=(FONT, 10, "bold"), text_color=DARK_BLUE).pack(pady=(6, 0))
        self.today_lbl = ctk.CTkLabel(c1, text="0 min", font=(FONT, 18, "bold"), text_color=DARK_BLUE); self.today_lbl.pack(pady=(0, 6))

        c2 = ctk.CTkFrame(summary, fg_color=YELLOW, corner_radius=14); c2.grid(row=0, column=1, sticky="nsew", padx=(4, 0))
        ctk.CTkLabel(c2, text="This Week", font=(FONT, 10, "bold"), text_color=DARK_YELLOW).pack(pady=(6, 0))
        self.week_lbl = ctk.CTkLabel(c2, text="0 min", font=(FONT, 18, "bold"), text_color=DARK_YELLOW); self.week_lbl.pack(pady=(0, 6))

        chart_card = ctk.CTkFrame(p, fg_color=CREAM, corner_radius=16); chart_card.pack(fill="x", padx=10, pady=3)
        ctop = ctk.CTkFrame(chart_card, fg_color="transparent"); ctop.pack(fill="x", padx=10, pady=(7, 2))
        self.chart_title_lbl = ctk.CTkLabel(ctop, text="Focus by Mode (7d)", font=(FONT, 11, "bold"), text_color=TEXT)
        self.chart_title_lbl.pack(side="left")

        seg = ctk.CTkFrame(ctop, fg_color="#E8E3E6", corner_radius=9)
        seg.pack(side="right")
        self.day_btn = ctk.CTkButton(seg, text="Day", width=44, height=22, corner_radius=8, font=(FONT, 9, "bold"), command=lambda: self.set_chart_gran("day"))
        self.day_btn.pack(side="left", padx=1, pady=1)
        self.week_btn = ctk.CTkButton(seg, text="Week", width=46, height=22, corner_radius=8, font=(FONT, 9, "bold"), command=lambda: self.set_chart_gran("week"))
        self.week_btn.pack(side="left", padx=(0, 1), pady=1)
        self._sync_gran_buttons()

        self.mode_chart = tk.Canvas(chart_card, width=316, height=136, bg=CREAM, highlightthickness=0, bd=0)
        self.mode_chart.pack(padx=8, pady=(0, 2))
        self.mode_chart.bind("<Motion>", self._on_chart_hover)
        self.mode_chart.bind("<Leave>", self._on_chart_leave)
        self.legend_frame = ctk.CTkFrame(chart_card, fg_color="transparent")
        self.legend_frame.pack(fill="x", padx=10, pady=(0, 6))

        board_card = ctk.CTkFrame(p, fg_color=CREAM, corner_radius=16); board_card.pack(fill="both", expand=True, padx=10, pady=(2, 8))
        top = ctk.CTkFrame(board_card, fg_color="transparent"); top.pack(fill="x", padx=10, pady=(7, 3))
        ctk.CTkLabel(top, text="Friends Leaderboard", font=(FONT, 11, "bold"), text_color=TEXT).pack(side="left")
        self.mode_btn = ctk.CTkButton(top, text="Today", width=66, height=22, corner_radius=8, fg_color=PALE_PINK, text_color=TEXT, command=self.toggle_board_mode)
        self.mode_btn.pack(side="right")

        self.rows_frame = ctk.CTkFrame(board_card, fg_color="transparent"); self.rows_frame.pack(fill="both", expand=True, padx=10, pady=1)
        self.meta_lbl = ctk.CTkLabel(board_card, text="", font=(FONT, 9), text_color=MUTED); self.meta_lbl.pack(pady=(2, 1))
        self.tip_lbl = ctk.CTkLabel(board_card, text="", font=(FONT, 9, "italic"), text_color=TEXT, wraplength=300); self.tip_lbl.pack(pady=(0, 6))

    def _sync_gran_buttons(self):
        is_day = self.chart_gran == "day"
        self.day_btn.configure(
            fg_color=PINK if is_day else "transparent",
            hover_color=DARK_PINK if is_day else "#DCD6DA",
            text_color="white" if is_day else "#8C8288",
        )
        self.week_btn.configure(
            fg_color="transparent" if is_day else PINK,
            hover_color="#DCD6DA" if is_day else DARK_PINK,
            text_color="#8C8288" if is_day else "white",
        )

    def set_chart_gran(self, gran):
        self.chart_gran = gran
        self._sync_gran_buttons()
        self.chart_title_lbl.configure(text="Focus by Mode (6w)" if gran == "week" else "Focus by Mode (7d)")
        self.draw_daily_mode_chart()

    def _on_chart_hover(self, event):
        c = self.mode_chart
        c.delete("tooltip")
        hit = None
        for x0, y0, x1, y1, cx, top_y, info in self._bar_hitboxes:
            if x0 - 4 <= event.x <= x1 + 4 and y0 - 8 <= event.y <= y1 + 8:
                hit = (cx, top_y, info)
                break
        if not hit:
            return
        cx, top_y, info = hit
        text = f"sessions {info.get('sessions', 0)} · alert {info.get('alerts', 0)} · skip {info.get('skips', 0)}"
        tw = max(136, len(text) * 6 + 14)
        th = 22
        bx0 = max(6, min(316 - tw - 6, cx - tw / 2))
        bx1 = bx0 + tw
        by0 = max(2, top_y - th - 6)
        by1 = by0 + th
        c.create_rectangle(bx0, by0, bx1, by1, fill=TEXT, outline=CREAM, width=1, tags="tooltip")
        c.create_text((bx0 + bx1) / 2, (by0 + by1) / 2, text=text, fill="white", font=(FONT, 8, "bold"), tags="tooltip")

    def _on_chart_leave(self, _=None):
        self.mode_chart.delete("tooltip")

    def draw_daily_mode_chart(self):
        c = self.mode_chart
        c.delete("all")
        self._bar_hitboxes = []
        days, day_modes, mode_labels, events = self.stats.chart_series(self.chart_gran)
        w, h = 316, 136
        pad_l, pad_r, pad_t, pad_b = 12, 10, 26, 22
        plot_h = h - pad_t - pad_b
        totals = [sum(m.values()) for m in day_modes]
        max_val = max(totals) if totals and max(totals) > 0 else 60

        c.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill=TRACK, width=1.5)
        slot_w = (w - pad_l - pad_r) / len(days)
        bar_w = min(24, slot_w * 0.62)

        color_map = {lbl: MODE_COLORS[i % len(MODE_COLORS)] for i, lbl in enumerate(mode_labels)}
        for i, (day_lbl, m_dict, total, ev) in enumerate(zip(days, day_modes, totals, events)):
            cx = pad_l + (i + 0.5) * slot_w
            x0, x1 = cx - bar_w / 2, cx + bar_w / 2
            cur_y = h - pad_b
            bar_top = cur_y
            for lbl in mode_labels:
                mins = m_dict.get(lbl, 0)
                if mins <= 0:
                    continue
                seg_h = max(2, (mins / max_val) * plot_h)
                y0 = cur_y - seg_h
                c.create_rectangle(x0, y0, x1, cur_y, fill=color_map[lbl], outline=CREAM, width=1)
                cur_y = y0
                bar_top = y0
            if total > 0:
                c.create_text(cx, max(pad_t - 4, cur_y - 7), text=str(total), fill=TEXT, font=(FONT, 7, "bold"))
                self._bar_hitboxes.append((x0, bar_top, x1, h - pad_b, cx, bar_top, ev))
            c.create_text(cx, h - 10, text=day_lbl, fill=MUTED, font=(FONT, 8))

        for widget in self.legend_frame.winfo_children():
            widget.destroy()
        if not mode_labels:
            ctk.CTkLabel(self.legend_frame, text="Complete a focus session to record modes.", font=(FONT, 8), text_color=MUTED).pack(anchor="w")
            return
        for lbl in mode_labels[:4]:
            chip = ctk.CTkFrame(self.legend_frame, fg_color="transparent")
            chip.pack(side="left", padx=(0, 8))
            dot = tk.Canvas(chip, width=8, height=8, bg=CREAM, highlightthickness=0)
            dot.pack(side="left", padx=(0, 3))
            dot.create_oval(1, 1, 7, 7, fill=color_map[lbl], outline="")
            ctk.CTkLabel(chip, text=lbl, font=(FONT, 8), text_color=TEXT).pack(side="left")

    def toggle_board_mode(self):
        self.board_mode = "week" if self.board_mode == "today" else "today"
        self.mode_btn.configure(text="This Week" if self.board_mode == "week" else "Today")
        self.refresh_stats_ui()

    def refresh_stats_ui(self):
        t_min, w_min = self.stats.today_minutes(), self.stats.week_minutes()
        self.today_lbl.configure(text=f"{t_min} min")
        self.week_lbl.configure(text=f"{w_min} min")
        self.draw_daily_mode_chart()
        for w in self.rows_frame.winfo_children():
            w.destroy()
        rows = self.stats.leaderboard(self.board_mode)
        for idx, r in enumerate(rows, start=1):
            row = ctk.CTkFrame(self.rows_frame, fg_color=PALE_PINK if r["is_me"] else "#FFFFFF", corner_radius=9)
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=f"#{idx}  {r['name']}", font=(FONT, 10, "bold" if r["is_me"] else "normal"), text_color=TEXT).pack(side="left", padx=9, pady=4)
            ctk.CTkLabel(row, text=f"{r['mins']} min", font=(FONT, 10, "bold"), text_color=DARK_BLUE if not r["is_me"] else PINK).pack(side="right", padx=9, pady=4)
        skips = self.stats.data.get("skips", 0)
        alerts = self.stats.data.get("alerts", 0)
        self.meta_lbl.configure(text=f"Local only • Alerts: {alerts} • Skips: {skips}")
        self.tip_lbl.configure(text=self.stats.feedback_tip())

    def draw_timer(self):
        self.canvas.delete("all")
        cx, cy, r = 78, 70, 55
        rem = math.ceil(self.scheduler.left()); h, rem = divmod(rem, 3600); m, s = divmod(rem, 60)
        txt = f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
        foc = self.scheduler.phase == "Focus"
        ring, bg, tr = (PINK, PALE_PINK, TRACK) if foc else ("#78C6FA", "#EAF7FF", "#D4EDFF")
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill=bg, outline=tr, width=7)
        prog = self.scheduler.progress()
        if prog >= 0.999: self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline=ring, width=7)
        elif prog > 0: self.canvas.create_arc(cx-r, cy-r, cx+r, cy+r, start=90, extent=-360*prog, style="arc", outline=ring, width=7)
        if prog > 0:
            a = math.radians(-90 + 360*prog); dx, dy = cx + math.cos(a)*r, cy + math.sin(a)*r
            self.canvas.create_oval(dx-5, dy-5, dx+5, dy+5, fill=YELLOW, outline=CREAM, width=1.5)
        st = {"Paused": "Paused", "Idle": "Ready", "Finished": "Completed!"}.get(self.scheduler.state, "Stay focused!" if foc else "Take it easy.")
        self.canvas.create_text(cx, cy-21, text=st, fill=MUTED, font=(FONT, 9))
        self.canvas.create_text(cx, cy+2, text=txt, fill=TEXT, font=(FONT, 17 if h else 24, "bold"))
        self.canvas.create_text(cx, cy+23, text="Press ▶" if self.scheduler.state == "Idle" else ("Focused!" if foc else "Break"), fill=MUTED, font=(FONT, 8))

    def notify(self, msgs):
        self.stats.record_alert()
        try: self.audio.play_sound(self.sound_var.get()); self.feedback_var.set("Reminder triggered.")
        except Exception as e: self.feedback_var.set(str(e))
        if self.popup_var.get(): self.popup.show(msgs)
    def trigger(self): self.notify(REMINDER_MESSAGES)
    def on_session_complete(self, focus_minutes):
        mode_label = self.focus_var.get()
        self.stats.add_focus_minutes(focus_minutes, mode_label=mode_label)
        try: self.audio.play_finish_sound(self.finish_var.get()); self.feedback_var.set(f"+{focus_minutes}m ({mode_label}) saved!")
        except Exception as e: self.feedback_var.set(str(e))
        if self.popup_var.get(): self.popup.show(["Great job! Session completed."])
    def phase_changed(self, ph):
        if ph == "Focus":
            self.notify(["Ready for another focus session?", "Let's get back to it!"])
        elif ph == "Finished":
            self.notify(["Great work! Your session is complete."])
    def dismiss_reminder(self): self.audio.stop_sound(); self.feedback_var.set("Reminder dismissed.")
    def on_opt(self, _=None): self.apply_settings(auto_start=self.scheduler.state == "Timing")
    def apply_settings(self, _=None, auto_start=True):
        self.audio.stop_sound(); self.popup.close()
        f, b, c, rep = FOCUS_OPTIONS[self.focus_var.get()], BREAK_OPTIONS[self.break_var.get()], int(self.count_var.get()), self.repeat_var.get()
        if auto_start: self.scheduler.start(f, b, c, rep); self.feedback_var.set("Focus session started.")
        else: self.scheduler.preview(f, b, c, rep); self.feedback_var.set("Choose options and press ▶ to start.")
    def toggle_pause(self):
        if self.scheduler.state == "Timing": self.scheduler.pause(); self.audio.stop_sound(); self.popup.close(); self.feedback_var.set("Paused.")
        elif self.scheduler.state == "Paused": self.scheduler.resume(); self.feedback_var.set("Resumed.")
        else: self.apply_settings(auto_start=True)
    def skip(self):
        if self.scheduler.phase == "Focus" and self.scheduler.state in ("Timing", "Paused"):
            self.stats.record_skip()
        self.audio.stop_sound(); self.popup.close(); self.scheduler.skip()
    def reset(self): self.audio.stop_sound(); self.popup.close(); self.scheduler.start(FOCUS_OPTIONS[self.focus_var.get()], BREAK_OPTIONS[self.break_var.get()], int(self.count_var.get()), self.repeat_var.get(), True); self.feedback_var.set("Reset.")
    def stop(self): self.scheduler.stop(); self.audio.stop_sound(); self.popup.close(); self.feedback_var.set("Stopped.")
    def test(self): self.scheduler.test_3s(); self.feedback_var.set("Test reminder in 3s.")
    def start_bee_guide(self): self.bee_guide.start(); self.feedback_var.set("Eye-Bee guide started.")
    def upd_rep(self): self.scheduler.repeat = self.repeat_var.get()
    def upd_pop(self):
        if not self.popup_var.get(): self.popup.close()
    def escape(self, _=None): self.scheduler.cancel_test(); self.audio.stop_sound(); self.popup.close(); self.bee_guide.close(); return "break"
    def update_status(self):
        if self.timer_page.winfo_ismapped():
            self.draw_timer()
            foc = self.scheduler.phase == "Focus"
            self.phase_label.configure(text="✦  TIME TO FOCUS  ✦" if foc else "✦  TAKE A BREAK  ✦", fg_color=YELLOW if foc else BLUE, text_color=TEXT if foc else DARK_BLUE)
            self.alert_progress.configure(text=f"• Alerts {self.scheduler.played}/{self.scheduler.alert_cnt}" if foc else "• Alerts off")
            self.pause_button.configure(text="Ⅱ" if self.scheduler.state == "Timing" else "▶")
            c = self.scheduler.completed; self.completed_label.configure(text=f"{c} sessions")
            hc = 4 if (not foc and c > 0 and c % 4 == 0) else (c % 4)
            for i, h in enumerate(self.hearts): h.configure(text_color=PINK if i < hc else TRACK)
        self.update_id = self.after(100, self.update_status)
    def close(self):
        if self.update_id: self.after_cancel(self.update_id)
        self.scheduler.stop(); self.audio.stop_sound(); self.popup.close(); self.bee_guide.close()
        if pygame.mixer.get_init(): pygame.mixer.quit()
        self.destroy()


if __name__ == "__main__":
    WakeSnap().mainloop()
