import tkinter as tk
from tkinter import ttk


class WakeSnapUI:
    def __init__(self, root: tk.Tk, scheduler=None, popup=None):
        self.root = root
        self.scheduler = scheduler
        self.popup = popup

        self.root.title("WakeSnap")
        self.root.geometry("240x180")
        self.root.attributes("-topmost", True)

        self._default_bg = self.root.cget("bg")
        self._is_running = False
        self._build_widgets()
        self._bind_events()

    def _build_widgets(self):
        # 状態表示
        self.status_var = tk.StringVar(value="状態：待機中")
        ttk.Label(self.root, textvariable=self.status_var).pack(anchor="w", padx=8, pady=(6, 2))

        # 間隔モードと秒数入力
        mode_frame = ttk.Frame(self.root)
        mode_frame.pack(fill="x", padx=8, pady=2)

        self.interval_mode = tk.StringVar(value="fixed")
        ttk.Radiobutton(mode_frame, text="固定(秒)", variable=self.interval_mode, value="fixed").pack(side="left")
        ttk.Radiobutton(mode_frame, text="ランダム(秒)", variable=self.interval_mode, value="random").pack(side="left")

        self.duration_entry = ttk.Entry(mode_frame, width=6)
        self.duration_entry.insert(0, "10")
        self.duration_entry.pack(side="right")

        # 効果音選択とウイルス風ポップアップ切替
        opt_frame = ttk.Frame(self.root)
        opt_frame.pack(fill="x", padx=8, pady=2)

        self.sound_var = tk.StringVar(value="ランダム効果音")
        ttk.Combobox(
            opt_frame,
            textvariable=self.sound_var,
            values=["ランダム効果音", "teacher_hey", "payday", "cat_hiss", "mosquito", "knock"],
            width=12,
            state="readonly",
        ).pack(side="left")

        self.prank_mode = tk.StringVar(value="single")
        ttk.Checkbutton(
            opt_frame,
            text="大量ポップアップ",
            variable=self.prank_mode,
            onvalue="virus",
            offvalue="single",
        ).pack(side="right")

        # 操作ボタン
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=8, pady=(8, 4))

        ttk.Button(btn_frame, text="開始/一時停止", command=self.on_toggle_timer).pack(
            side="left", expand=True, fill="x", padx=(0, 2)
        )
        ttk.Button(btn_frame, text="3秒テスト", command=self.on_test_3s).pack(
            side="left", expand=True, fill="x", padx=2
        )
        ttk.Button(btn_frame, text="終了", command=self.on_close).pack(
            side="left", expand=True, fill="x", padx=(2, 0)
        )

    def _bind_events(self):
        self.root.bind_all("<Escape>", self.on_escape_press)

    def _parse_duration(self):
        raw = self.duration_entry.get().strip()
        try:
            parts = [float(x.strip()) for x in raw.split(",") if x.strip()]
            if not parts:
                return 10.0
            return parts if len(parts) > 1 else parts[0]
        except ValueError:
            return 10.0

    def on_toggle_timer(self):
        if self._is_running:
            self._is_running = False
            self.status_var.set("状態：一時停止中")
            if self.scheduler and hasattr(self.scheduler, "pause_timer"):
                self.scheduler.pause_timer()
        else:
            self._is_running = True
            duration = self._parse_duration()
            mode_label = "固定" if self.interval_mode.get() == "fixed" else "ランダム"
            self.status_var.set(f"状態：カウント中（{mode_label}）")
            if self.scheduler and hasattr(self.scheduler, "start_timer"):
                self.scheduler.start_timer(self.interval_mode.get(), duration)

    def on_test_3s(self):
        self.status_var.set("状態：3秒後にテスト再生")
        if self.scheduler and hasattr(self.scheduler, "test_in_3s"):
            self.scheduler.test_in_3s()
        else:
            self.root.after(3000, self.on_trigger)

    def on_trigger(self):
        self.root.after(0, self.trigger_flash)

    def trigger_flash(self):
        self.root.configure(bg="#FFD54F")
        self.root.after(180, lambda: self.root.configure(bg=self._default_bg))

        if self.prank_mode.get() == "virus":
            if self.scheduler and hasattr(self.scheduler, "play_virus_sound"):
                self.scheduler.play_virus_sound()
            if self.popup and hasattr(self.popup, "start_virus_popups"):
                self.popup.start_virus_popups(self.root, [])
        else:
            if self.scheduler and hasattr(self.scheduler, "play_sound"):
                self.scheduler.play_sound(self.sound_var.get())
            if self.popup and hasattr(self.popup, "show_single_photo"):
                self.popup.show_single_photo(self.root, None)

    def on_escape_press(self, event=None):
        self._is_running = False
        if self.scheduler and hasattr(self.scheduler, "stop_sound"):
            self.scheduler.stop_sound()
        if self.popup and hasattr(self.popup, "clear_all_popups"):
            self.popup.clear_all_popups()
        self.status_var.set("状態：緊急停止（Esc）")

    def on_close(self):
        self.on_escape_press()
        self.root.destroy()
