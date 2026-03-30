"""Pygame window for the new holographic Avi avatar."""

from __future__ import annotations

import json
from pathlib import Path

import pygame

from .avatar_3d import HologramAvatar


EMOTION_FILE = Path("/tmp/avi_emotion.json")


class ModernAvatarWidget:
    def __init__(self, width: int = 600, height: int = 800) -> None:
        pygame.init()
        pygame.display.set_caption("Avi Hologram")
        self.screen = pygame.display.set_mode((width, height))
        self.clock = pygame.time.Clock()
        self.avatar = HologramAvatar(width=width, height=height)
        self.current_emotion = "neutral"
        self.last_mtime = 0.0
        self.running = True

    def _load_emotion(self) -> str:
        try:
            if not EMOTION_FILE.exists():
                return self.current_emotion
            stat = EMOTION_FILE.stat()
            if stat.st_mtime <= self.last_mtime:
                return self.current_emotion
            self.last_mtime = stat.st_mtime
            payload = json.loads(EMOTION_FILE.read_text(encoding="utf-8"))
            return str(payload.get("emotion", self.current_emotion)).strip().lower() or self.current_emotion
        except (OSError, ValueError, json.JSONDecodeError):
            return self.current_emotion

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
                self.running = False

    def run(self) -> None:
        while self.running:
            delta_time = self.clock.tick(60) / 1000.0
            self._handle_events()
            self.current_emotion = self._load_emotion()
            self.avatar.update(self.current_emotion, delta_time=delta_time)
            frame = self.avatar.render()
            self.screen.blit(frame, (0, 0))
            pygame.display.flip()
        pygame.quit()


def main() -> None:
    ModernAvatarWidget(width=768, height=1280).run()


if __name__ == "__main__":
    main()
