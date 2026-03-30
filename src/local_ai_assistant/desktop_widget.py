"""Always-on-top draggable hologram widget with animated emotions.

Run:
    python -m src.local_ai_assistant.desktop_widget
"""

from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import dataclass
from pathlib import Path
import tkinter as tk


EMOTION_FILE = Path("/tmp/avi_emotion.json")
EMOTIONS = {
    "neutral",
    "happy",
    "thinking",
    "excited",
    "concerned",
    "listening",
    "speaking",
}


@dataclass
class Pose:
    arm_wave: float
    body_bob: float
    eye_open: float
    mouth_curve: float
    brow_tilt: float
    aura: float


class AvatarWidget:
    def __init__(self, emotion: str = "neutral", scale: float = 1.0, debug_label: bool = False) -> None:
        self.root = tk.Tk()
        self.root.title("AVI Widget")
        self.root.geometry(f"{int(360 * scale)}x{int(430 * scale)}+80+80")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.96)

        # Прозрачный режим Tk на части сборок macOS нестабилен, поэтому используем
        # безопасный темный фон, чтобы окно гарантированно открывалось.
        self.root.configure(bg="#06111d")
        canvas_bg = "#06111d"

        self.scale = scale
        self.debug_label = debug_label
        self.canvas = tk.Canvas(
            self.root,
            width=int(360 * scale),
            height=int(430 * scale),
            bg=canvas_bg,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.emotion = emotion if emotion in EMOTIONS else "neutral"
        self._tick = 0.0
        self._drag_x = 0
        self._drag_y = 0
        self._last_file_mtime = 0.0

        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.root.bind("<Button-3>", self._next_emotion)
        self.root.bind("<Escape>", lambda _: self.root.destroy())
        self.root.bind("q", lambda _: self.root.destroy())

        self._render_loop()
        self._emotion_poll_loop()

    def _on_press(self, event: tk.Event) -> None:
        self._drag_x = event.x
        self._drag_y = event.y

    def _on_drag(self, event: tk.Event) -> None:
        x = self.root.winfo_pointerx() - self._drag_x
        y = self.root.winfo_pointery() - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    def _next_emotion(self, _: tk.Event) -> None:
        sequence = ["neutral", "listening", "thinking", "speaking", "happy", "excited", "concerned"]
        current = sequence.index(self.emotion) if self.emotion in sequence else 0
        self._set_emotion(sequence[(current + 1) % len(sequence)])

    def _set_emotion(self, emotion: str) -> None:
        normalized = emotion if emotion in EMOTIONS else "neutral"
        self.emotion = normalized
        try:
            EMOTION_FILE.write_text(json.dumps({"emotion": normalized}, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

    def _read_external_emotion(self) -> str | None:
        if not EMOTION_FILE.exists():
            return None
        try:
            stat = EMOTION_FILE.stat()
            if stat.st_mtime <= self._last_file_mtime:
                return None
            self._last_file_mtime = stat.st_mtime
            payload = json.loads(EMOTION_FILE.read_text(encoding="utf-8"))
            emotion = str(payload.get("emotion", "")).strip().lower()
            return emotion if emotion in EMOTIONS else None
        except (OSError, json.JSONDecodeError, ValueError):
            return None

    def _emotion_poll_loop(self) -> None:
        updated = self._read_external_emotion()
        if updated:
            self.emotion = updated
        self.root.after(500, self._emotion_poll_loop)

    def _pose(self) -> Pose:
        t = self._tick
        wave = math.sin(t * 2.6)
        bob = math.sin(t * 1.7)

        if self.emotion == "happy":
            return Pose(arm_wave=0.7 * wave, body_bob=2.0 + bob * 2.0, eye_open=1.0, mouth_curve=10.0, brow_tilt=0.0, aura=0.95)
        if self.emotion == "thinking":
            return Pose(arm_wave=0.25 * wave, body_bob=1.0 + bob * 1.0, eye_open=0.6, mouth_curve=-1.0, brow_tilt=5.0, aura=0.6)
        if self.emotion == "excited":
            return Pose(arm_wave=1.2 * wave, body_bob=3.0 + bob * 3.0, eye_open=1.1, mouth_curve=13.0, brow_tilt=-3.0, aura=1.0)
        if self.emotion == "concerned":
            return Pose(arm_wave=0.15 * wave, body_bob=0.5 + bob * 0.6, eye_open=0.7, mouth_curve=-8.0, brow_tilt=7.0, aura=0.5)
        if self.emotion == "listening":
            return Pose(arm_wave=0.2 * wave, body_bob=1.2 + bob * 0.9, eye_open=0.95, mouth_curve=2.0, brow_tilt=-2.0, aura=0.85)
        if self.emotion == "speaking":
            return Pose(arm_wave=0.35 * wave, body_bob=1.6 + bob * 1.2, eye_open=0.95, mouth_curve=math.sin(t * 12.0) * 7.0, brow_tilt=-1.0, aura=0.9)
        return Pose(arm_wave=0.2 * wave, body_bob=1.2 + bob * 0.8, eye_open=0.9, mouth_curve=1.0, brow_tilt=0.0, aura=0.7)

    def _draw_avatar(self, p: Pose) -> None:
        s = self.scale
        cx = 180 * s
        top = 56 * s + p.body_bob

        self.canvas.delete("all")

        aura_r = (130 + 8 * math.sin(self._tick * 2.0)) * s
        aura_color = "#4df3ff"
        self.canvas.create_oval(
            cx - aura_r,
            168 * s - aura_r,
            cx + aura_r,
            168 * s + aura_r,
            outline=aura_color,
            width=1,
            stipple="gray50",
        )

        self.canvas.create_oval(
            cx - (96 + 8 * p.aura) * s,
            86 * s,
            cx + (96 + 8 * p.aura) * s,
            364 * s,
            outline="#2adfff",
            width=1,
            stipple="gray25",
        )

        head_left = cx - 36 * s
        head_right = cx + 36 * s
        head_top = top
        head_bottom = top + 86 * s
        self.canvas.create_oval(head_left, head_top, head_right, head_bottom, fill="#78f1ff", outline="#b9feff", width=2)

        neck_top = head_bottom - 2 * s
        self.canvas.create_rectangle(cx - 12 * s, neck_top, cx + 12 * s, neck_top + 24 * s, fill="#6ee8ff", outline="#a7fbff", width=1)

        torso_top = neck_top + 22 * s
        torso_bottom = torso_top + 140 * s
        self.canvas.create_polygon(
            cx - 62 * s,
            torso_top + 6 * s,
            cx - 54 * s,
            torso_top + 42 * s,
            cx - 44 * s,
            torso_top + 90 * s,
            cx - 34 * s,
            torso_bottom - 10 * s,
            cx,
            torso_bottom + 6 * s,
            cx + 34 * s,
            torso_bottom - 10 * s,
            cx + 44 * s,
            torso_top + 90 * s,
            cx + 54 * s,
            torso_top + 42 * s,
            cx + 62 * s,
            torso_top + 6 * s,
            fill="#44d0ff",
            outline="#9af8ff",
            width=2,
            smooth=True,
        )

        self.canvas.create_line(
            cx,
            torso_top + 10 * s,
            cx,
            torso_bottom - 4 * s,
            fill="#9ffcff",
            width=max(1, int(1 * s)),
            stipple="gray50",
        )

        self.canvas.create_arc(
            cx - 40 * s,
            torso_top + 26 * s,
            cx - 2 * s,
            torso_top + 68 * s,
            start=205,
            extent=110,
            style=tk.ARC,
            outline="#7beeff",
            width=2,
        )
        self.canvas.create_arc(
            cx + 2 * s,
            torso_top + 26 * s,
            cx + 40 * s,
            torso_top + 68 * s,
            start=225,
            extent=110,
            style=tk.ARC,
            outline="#7beeff",
            width=2,
        )

        arm_offset = p.arm_wave * 22 * s
        self.canvas.create_line(
            cx - 52 * s,
            torso_top + 18 * s,
            cx - 95 * s - arm_offset,
            torso_top + 72 * s,
            cx - 82 * s - arm_offset,
            torso_top + 130 * s,
            fill="#7cefff",
            width=int(11 * s),
            smooth=True,
            capstyle=tk.ROUND,
        )
        self.canvas.create_line(
            cx + 52 * s,
            torso_top + 18 * s,
            cx + 95 * s + arm_offset,
            torso_top + 72 * s,
            cx + 82 * s + arm_offset,
            torso_top + 130 * s,
            fill="#7cefff",
            width=int(11 * s),
            smooth=True,
            capstyle=tk.ROUND,
        )

        self.canvas.create_oval(
            cx - 88 * s - arm_offset,
            torso_top + 124 * s,
            cx - 72 * s - arm_offset,
            torso_top + 144 * s,
            fill="#7cefff",
            outline="#c8ffff",
            width=1,
        )
        self.canvas.create_oval(
            cx + 72 * s + arm_offset,
            torso_top + 124 * s,
            cx + 88 * s + arm_offset,
            torso_top + 144 * s,
            fill="#7cefff",
            outline="#c8ffff",
            width=1,
        )

        hip_y = torso_bottom - 4 * s
        leg_swing = math.sin(self._tick * 2.2) * 8 * s
        self.canvas.create_line(
            cx - 16 * s,
            hip_y,
            cx - 22 * s - leg_swing,
            hip_y + 76 * s,
            cx - 18 * s - leg_swing,
            hip_y + 152 * s,
            fill="#73e8ff",
            width=int(14 * s),
            smooth=True,
            capstyle=tk.ROUND,
        )
        self.canvas.create_line(
            cx + 16 * s,
            hip_y,
            cx + 22 * s + leg_swing,
            hip_y + 76 * s,
            cx + 18 * s + leg_swing,
            hip_y + 152 * s,
            fill="#73e8ff",
            width=int(14 * s),
            smooth=True,
            capstyle=tk.ROUND,
        )

        self.canvas.create_oval(
            cx - 30 * s - leg_swing,
            hip_y + 146 * s,
            cx - 6 * s - leg_swing,
            hip_y + 164 * s,
            fill="#73e8ff",
            outline="#d0ffff",
            width=1,
        )
        self.canvas.create_oval(
            cx + 6 * s + leg_swing,
            hip_y + 146 * s,
            cx + 30 * s + leg_swing,
            hip_y + 164 * s,
            fill="#73e8ff",
            outline="#d0ffff",
            width=1,
        )

        scan_top = head_top + 4 * s
        scan_bottom = hip_y + 154 * s
        y = scan_top
        while y < scan_bottom:
            half_width = max(10 * s, (56 * s) * math.sin((y - scan_top) / max(1, (scan_bottom - scan_top)) * math.pi))
            self.canvas.create_line(
                cx - half_width,
                y,
                cx + half_width,
                y,
                fill="#a6fbff",
                width=1,
                stipple="gray50",
            )
            y += 6 * s

        eye_open = 3 * s * max(0.35, p.eye_open)
        self.canvas.create_oval(cx - 20 * s, head_top + 34 * s - eye_open, cx - 8 * s, head_top + 34 * s + eye_open, fill="#d9ffff", outline="")
        self.canvas.create_oval(cx + 8 * s, head_top + 34 * s - eye_open, cx + 20 * s, head_top + 34 * s + eye_open, fill="#d9ffff", outline="")
        self.canvas.create_oval(cx - 16 * s, head_top + 32 * s, cx - 12 * s, head_top + 36 * s, fill="#083447", outline="")
        self.canvas.create_oval(cx + 12 * s, head_top + 32 * s, cx + 16 * s, head_top + 36 * s, fill="#083447", outline="")

        brow = p.brow_tilt * s
        self.canvas.create_line(cx - 24 * s, head_top + 24 * s + brow, cx - 6 * s, head_top + 21 * s, fill="#97f7ff", width=2)
        self.canvas.create_line(cx + 6 * s, head_top + 21 * s, cx + 24 * s, head_top + 24 * s + brow, fill="#97f7ff", width=2)

        mouth_y = head_top + 60 * s
        curve = p.mouth_curve * s
        self.canvas.create_line(
            cx - 14 * s,
            mouth_y,
            cx,
            mouth_y + curve,
            cx + 14 * s,
            mouth_y,
            fill="#b9feff",
            width=2,
            smooth=True,
        )

        if self.debug_label:
            label = f"AVI: {self.emotion}"
            self.canvas.create_text(cx, 395 * s, text=label, fill="#9fefff", font=("Helvetica", int(11 * s), "bold"))

        glow_alpha = max(0.35, min(1.0, p.aura))
        if glow_alpha > 0.8:
            self.canvas.create_oval(cx - 110 * s, 68 * s, cx + 110 * s, 348 * s, outline="#77e7ff", width=1, stipple="gray25")

    def _render_loop(self) -> None:
        self._tick = time.perf_counter()
        pose = self._pose()
        self._draw_avatar(pose)
        self.root.after(33, self._render_loop)

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="AVI local always-on-top avatar widget")
    parser.add_argument("--emotion", default="neutral", choices=sorted(EMOTIONS), help="initial emotion")
    parser.add_argument("--scale", default=1.0, type=float, help="widget scale factor")
    parser.add_argument("--debug-label", action="store_true", help="show current emotion label")
    args = parser.parse_args()

    widget = AvatarWidget(
        emotion=args.emotion,
        scale=max(0.65, min(1.8, args.scale)),
        debug_label=args.debug_label,
    )
    widget.run()


if __name__ == "__main__":
    main()
