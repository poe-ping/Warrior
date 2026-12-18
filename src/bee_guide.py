import math
import tkinter as tk


class BeeEyeGuide:
    """护眼小蜜蜂：横8字2圈 + 竖8字2圈 -> 停在正中间 -> 点击消失"""

    def __init__(self, root: tk.Tk, icon_path=None):
        self.root = root
        self.icon_path = icon_path
        self.win: tk.Toplevel | None = None
        self.canvas: tk.Canvas | None = None
        self._after_id: str | None = None
        self._img: tk.PhotoImage | None = None
        self._bee_item = None
        self._label_item = None

    def _get_screen_size(self) -> tuple[int, int]:
        self.root.update_idletasks()
        sw = int(self.root.winfo_screenwidth() or 1280)
        sh = int(self.root.winfo_screenheight() or 800)
        return max(640, sw), max(480, sh)

    def start(self):
        self.close()

        sw, sh = self._get_screen_size()
        cx, cy = sw / 2, sh / 2

        # 按屏幕比例留极小边距，兼容笔记本、外接大屏与高分屏
        pad_x = max(24.0, min(48.0, sw * 0.025))
        pad_y = max(32.0, min(64.0, sh * 0.04))
        ax = max(0.0, sw / 2 - pad_x)
        ay = max(0.0, sh / 2 - pad_y)

        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.geometry(f"{sw}x{sh}+0+0")
        try:
            win.attributes("-fullscreen", True)
        except Exception:
            pass
        try:
            win.attributes("-alpha", 0.92)
        except Exception:
            pass

        canvas = tk.Canvas(win, width=sw, height=sh, bg="#141820", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        self._draw_hint_paths(canvas, cx, cy, ax, ay)

        bee_item, text_item = self._create_bee(canvas, cx, cy)
        canvas.tag_bind(bee_item, "<Button-1>", lambda _e: self.close())
        if text_item is not None:
            canvas.tag_bind(text_item, "<Button-1>", lambda _e: self.close())

        win.bind("<Escape>", lambda _e: self.close())
        win.lift()
        win.focus_force()

        self.win = win
        self.canvas = canvas
        self._bee_item = bee_item
        self._label_item = text_item

        total_steps = 600
        self._animate(phase=0, step=0, total_steps=total_steps, cx=cx, cy=cy, ax=ax, ay=ay)

    def _draw_hint_paths(self, canvas: tk.Canvas, cx: float, cy: float, ax: float, ay: float):
        h_pts = []
        v_pts = []
        for i in range(121):
            t = (2 * math.pi * i) / 120
            h_pts.extend([cx + ax * math.sin(t), cy + ay * math.sin(2 * t)])
            v_pts.extend([cx + ax * math.sin(2 * t), cy + ay * math.sin(t)])
        canvas.create_line(h_pts, fill="#334155", dash=(6, 6), width=2)
        canvas.create_line(v_pts, fill="#334155", dash=(4, 8), width=2)

    def _create_bee(self, canvas: tk.Canvas, x: float, y: float):
        if self.icon_path and self.icon_path.exists():
            try:
                self._img = tk.PhotoImage(file=str(self.icon_path))
                item = canvas.create_image(x, y, image=self._img)
                return item, None
            except Exception:
                pass

        body = canvas.create_oval(x - 26, y - 18, x + 26, y + 18, fill="#F59E0B", outline="#111827", width=2)
        stripe = canvas.create_line(x - 4, y - 16, x - 4, y + 16, fill="#111827", width=5)
        wing_l = canvas.create_oval(x - 18, y - 34, x - 2, y - 12, fill="#E0F2FE", outline="#94A3B8")
        wing_r = canvas.create_oval(x + 2, y - 34, x + 18, y - 12, fill="#E0F2FE", outline="#94A3B8")
        hint = canvas.create_text(
            x,
            y + 46,
            text="目で追ってね → 中央でクリックして終了",
            fill="#FDE68A",
            font=("Hiragino Sans", 13, "bold"),
        )

        group_tag = "bee_group"
        for it in (body, stripe, wing_l, wing_r):
            canvas.addtag_withtag(group_tag, it)
        return group_tag, hint

    def _move_bee_to(self, canvas: tk.Canvas, x: float, y: float):
        if isinstance(self._bee_item, str):
            bbox = canvas.bbox(self._bee_item)
            if bbox:
                cur_x = (bbox[0] + bbox[2]) / 2
                cur_y = (bbox[1] + bbox[3]) / 2
                canvas.move(self._bee_item, x - cur_x, y - cur_y)
        elif self._bee_item is not None:
            canvas.coords(self._bee_item, x, y)

        if self._label_item is not None:
            canvas.coords(self._label_item, x, y + 46)

    def _animate(self, phase: int, step: int, total_steps: int, cx: float, cy: float, ax: float, ay: float):
        if not self.win or not self.win.winfo_exists() or not self.canvas:
            return

        if phase in (0, 1):
            progress = step / total_steps
            angle = progress * 2 * math.pi * 2
            if phase == 0:
                x = cx + ax * math.sin(angle)
                y = cy + ay * math.sin(2 * angle)
            else:
                x = cx + ax * math.sin(2 * angle)
                y = cy + ay * math.sin(angle)

            self._move_bee_to(self.canvas, x, y)

            if step + 1 < total_steps:
                self._after_id = self.root.after(16, self._animate, phase, step + 1, total_steps, cx, cy, ax, ay)
            else:
                self._after_id = self.root.after(16, self._animate, phase + 1, 0, total_steps, cx, cy, ax, ay)
        else:
            self._move_bee_to(self.canvas, cx, cy)
            if self._label_item is not None:
                self.canvas.itemconfigure(self._label_item, text="お疲れさま！クリックで消えます", fill="#34D399")

    def close(self):
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if self.win is not None:
            try:
                if self.win.winfo_exists():
                    self.win.destroy()
            except Exception:
                pass
            self.win = None
            self.canvas = None
