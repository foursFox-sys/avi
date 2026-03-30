from __future__ import annotations

import math

try:
    import pygame

    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class HologramAvatar:
    """Geometric blueprint avatar based on the provided reference."""

    def __init__(self, width: int = 768, height: int = 1280) -> None:
        if not PYGAME_AVAILABLE:
            raise RuntimeError("Pygame не установлен. Установите: pip install pygame")

        self.width = width
        self.height = height
        self.surface = pygame.Surface((width, height))
        self.emotion = "neutral"
        self.time_offset = 0.0

        self.bg = (5, 13, 24)
        self.grid_minor = (7, 34, 62)
        self.grid_major = (10, 75, 140)
        self.cyan_fill = (36, 190, 245)
        self.cyan_line = (105, 245, 255)
        self.cyan_glow = (70, 220, 255)
        self.cyan_dim = (18, 120, 190)

        self._state: dict[str, float] = {}
        self._reset_state()

    def _reset_state(self) -> None:
        self._state = {
            "body_bob": 0.0,
            "head_bob": 0.0,
            "arm_spread": 0.0,
            "arm_lift": 0.0,
            "leg_spread": 0.0,
            "torso_pulse": 0.0,
            "arc_pulse": 0.0,
            "glow": 0.75,
            "head_scale": 1.0,
            "chevron_depth": 1.0,
        }

    def update(self, emotion: str = "neutral", delta_time: float = 0.016) -> None:
        self.emotion = emotion
        self.time_offset += delta_time
        self._reset_state()

        if emotion == "happy":
            self._animate_happy()
        elif emotion == "thinking":
            self._animate_thinking()
        elif emotion == "excited":
            self._animate_excited()
        elif emotion == "concerned":
            self._animate_concerned()
        elif emotion == "listening":
            self._animate_listening()
        elif emotion == "speaking":
            self._animate_speaking()
        else:
            self._animate_neutral()

    def _animate_neutral(self) -> None:
        pulse = math.sin(self.time_offset * 1.7)
        self._state["body_bob"] = pulse * 6.0
        self._state["head_bob"] = pulse * 4.0
        self._state["arc_pulse"] = pulse * 4.0
        self._state["glow"] = 0.78

    def _animate_happy(self) -> None:
        pulse = math.sin(self.time_offset * 3.0)
        self._state["body_bob"] = pulse * 10.0
        self._state["head_bob"] = pulse * 7.0
        self._state["arm_spread"] = 18 + pulse * 8.0
        self._state["arm_lift"] = 14 + pulse * 5.0
        self._state["glow"] = 0.95
        self._state["torso_pulse"] = 6.0

    def _animate_thinking(self) -> None:
        pulse = math.sin(self.time_offset * 1.2)
        self._state["body_bob"] = pulse * 3.0
        self._state["head_bob"] = pulse * 3.5
        self._state["arm_spread"] = -10 + pulse * 4.0
        self._state["arc_pulse"] = 10 + pulse * 4.0
        self._state["chevron_depth"] = 1.4
        self._state["glow"] = 0.72

    def _animate_excited(self) -> None:
        pulse = math.sin(self.time_offset * 4.8)
        self._state["body_bob"] = pulse * 14.0
        self._state["head_bob"] = pulse * 10.0
        self._state["arm_spread"] = 34 + pulse * 10.0
        self._state["arm_lift"] = 22 + pulse * 7.0
        self._state["leg_spread"] = 8 + pulse * 2.0
        self._state["torso_pulse"] = 10.0
        self._state["arc_pulse"] = 10.0
        self._state["glow"] = 1.0

    def _animate_concerned(self) -> None:
        pulse = math.sin(self.time_offset * 2.2)
        self._state["body_bob"] = pulse * 2.5
        self._state["head_bob"] = 7 + pulse * 2.0
        self._state["arm_spread"] = -16
        self._state["arm_lift"] = -10
        self._state["torso_pulse"] = -8.0
        self._state["head_scale"] = 0.96
        self._state["glow"] = 0.6

    def _animate_listening(self) -> None:
        pulse = math.sin(self.time_offset * 2.4)
        self._state["body_bob"] = pulse * 4.0
        self._state["head_bob"] = -4 + pulse * 3.0
        self._state["arm_spread"] = -6
        self._state["arc_pulse"] = 12 + pulse * 3.0
        self._state["glow"] = 0.88

    def _animate_speaking(self) -> None:
        pulse = math.sin(self.time_offset * 6.0)
        gesture = math.sin(self.time_offset * 3.0)
        self._state["body_bob"] = math.sin(self.time_offset * 2.1) * 5.0
        self._state["head_bob"] = pulse * 3.0
        self._state["arm_spread"] = gesture * 12.0
        self._state["arm_lift"] = abs(pulse) * 14.0
        self._state["arc_pulse"] = 7 + abs(pulse) * 6.0
        self._state["chevron_depth"] = 1.2 + abs(pulse) * 0.55
        self._state["glow"] = 0.92

    def render(self) -> pygame.Surface:
        self.surface.fill(self.bg)
        self._draw_grid()
        self._draw_avatar()
        self._draw_overlay_glow()
        return self.surface

    def _draw_grid(self) -> None:
        minor = max(24, self.width // 16)
        major = minor * 2

        for x in range(0, self.width, minor):
            color = self.grid_major if x % major == 0 else self.grid_minor
            width = 2 if x % major == 0 else 1
            pygame.draw.line(self.surface, color, (x, 0), (x, self.height), width)

        for y in range(0, self.height, minor):
            color = self.grid_major if y % major == 0 else self.grid_minor
            width = 2 if y % major == 0 else 1
            pygame.draw.line(self.surface, color, (0, y), (self.width, y), width)

    def _draw_avatar(self) -> None:
        cx = self.width // 2
        body_bob = self._state["body_bob"]
        head_bob = self._state["head_bob"]
        torso_pulse = self._state["torso_pulse"]
        arm_spread = self._state["arm_spread"]
        arm_lift = self._state["arm_lift"]
        leg_spread = self._state["leg_spread"]
        chevron_depth = self._state["chevron_depth"]

        head_radius = int(self.width * 0.105 * self._state["head_scale"])
        head_center = (cx, int(self.height * 0.16 + head_bob + body_bob * 0.3))

        torso_top_y = int(self.height * 0.34 + body_bob)
        torso_bottom_y = int(self.height * 0.52 + body_bob)
        torso_top_half = int(self.width * 0.21 + torso_pulse)
        torso_bottom_half = int(self.width * 0.16 + torso_pulse * 0.5)

        shoulder_y = torso_top_y - int(self.height * 0.02)
        left_shoulder = (cx - torso_top_half + 8, shoulder_y)
        right_shoulder = (cx + torso_top_half - 8, shoulder_y)

        hand_y = int(self.height * 0.69 - arm_lift + body_bob * 0.2)
        left_hand = (cx - int(self.width * 0.35) - int(arm_spread), hand_y)
        right_hand = (cx + int(self.width * 0.35) + int(arm_spread), hand_y)

        hip_y = torso_bottom_y + int(self.height * 0.11)
        leg_bottom = int(self.height * 0.95)
        left_leg_x = cx - int(self.width * 0.115) - int(leg_spread)
        right_leg_x = cx + int(self.width * 0.115) + int(leg_spread)

        self._draw_shoulder_arcs(cx, shoulder_y, torso_top_half)
        self._draw_head(head_center, head_radius)
        self._draw_torso(cx, torso_top_y, torso_bottom_y, torso_top_half, torso_bottom_half, chevron_depth)
        self._draw_arm(left_shoulder, left_hand)
        self._draw_arm(right_shoulder, right_hand)
        self._draw_leg((left_leg_x, hip_y), (left_leg_x, leg_bottom))
        self._draw_leg((right_leg_x, hip_y), (right_leg_x, leg_bottom))
        self._draw_reference_nodes(cx, head_center, torso_top_y, torso_bottom_y, left_hand, right_hand, left_leg_x, right_leg_x, leg_bottom)

    def _draw_head(self, center: tuple[int, int], radius: int) -> None:
        self._draw_glow_circle(center, radius + 8, 2)
        pygame.draw.circle(self.surface, self.cyan_fill, center, radius)
        pygame.draw.circle(self.surface, self.cyan_line, center, radius, 3)
        self._draw_diamond(center, 8)

        offset = radius + 24
        self._draw_diamond((center[0] - offset, center[1] - radius + 18), 5)
        self._draw_diamond((center[0] + offset, center[1] - radius + 18), 5)

    def _draw_torso(
        self,
        cx: int,
        top_y: int,
        bottom_y: int,
        top_half: int,
        bottom_half: int,
        chevron_depth: float,
    ) -> None:
        points = [
            (cx - top_half, top_y),
            (cx + top_half, top_y),
            (cx + bottom_half, bottom_y),
            (cx - bottom_half, bottom_y),
        ]
        self._draw_glow_polygon(points)
        pygame.draw.polygon(self.surface, self.cyan_fill, points)
        pygame.draw.polygon(self.surface, self.cyan_line, points, 3)

        chevron_y = int(top_y + (bottom_y - top_y) * 0.42)
        chevron_half = int(top_half * 0.26)
        chevron_drop = int((bottom_y - top_y) * 0.18 * chevron_depth)
        pygame.draw.line(self.surface, self.cyan_dim, (cx - chevron_half, chevron_y), (cx, chevron_y + chevron_drop), 3)
        pygame.draw.line(self.surface, self.cyan_dim, (cx, chevron_y + chevron_drop), (cx + chevron_half, chevron_y), 3)

    def _draw_arm(self, start: tuple[int, int], end: tuple[int, int]) -> None:
        self._draw_glow_line(start, end, 20)
        pygame.draw.line(self.surface, self.cyan_fill, start, end, 18)
        pygame.draw.line(self.surface, self.cyan_line, start, end, 3)
        self._draw_diamond(end, 9)

    def _draw_leg(self, start: tuple[int, int], end: tuple[int, int]) -> None:
        self._draw_glow_line(start, end, 18)
        pygame.draw.line(self.surface, self.cyan_fill, start, end, 22)
        pygame.draw.line(self.surface, self.cyan_line, start, end, 3)
        self._draw_diamond(end, 8)

    def _draw_shoulder_arcs(self, cx: int, shoulder_y: int, torso_top_half: int) -> None:
        arc_pulse = self._state["arc_pulse"]
        base_width = torso_top_half * 2 + 38
        base_height = int(self.height * 0.18)

        for idx, offset in enumerate((0, 18, 36)):
            rect = pygame.Rect(
                cx - base_width // 2 - offset,
                shoulder_y - base_height + offset // 2 - int(arc_pulse),
                base_width + offset * 2,
                base_height + int(arc_pulse * 0.8),
            )
            width = 4 if idx == 0 else 3 if idx == 1 else 2
            color = self.cyan_line if idx < 2 else self.cyan_dim
            pygame.draw.arc(self.surface, color, rect, math.pi, math.tau, width)

    def _draw_reference_nodes(
        self,
        cx: int,
        head_center: tuple[int, int],
        torso_top_y: int,
        torso_bottom_y: int,
        left_hand: tuple[int, int],
        right_hand: tuple[int, int],
        left_leg_x: int,
        right_leg_x: int,
        leg_bottom: int,
    ) -> None:
        self._draw_diamond((cx, torso_top_y), 7)
        self._draw_diamond((cx, torso_bottom_y), 7)
        self._draw_diamond(left_hand, 6)
        self._draw_diamond(right_hand, 6)
        self._draw_diamond((left_leg_x, leg_bottom), 7)
        self._draw_diamond((right_leg_x, leg_bottom), 7)
        self._draw_diamond((head_center[0], torso_top_y - 18), 5)

    def _draw_overlay_glow(self) -> None:
        alpha = int(36 * self._state["glow"])
        glow = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        glow.fill((40, 180, 255, alpha))
        self.surface.blit(glow, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

    def _draw_glow_circle(self, center: tuple[int, int], radius: int, width: int) -> None:
        for extra, alpha in ((14, 40), (8, 60), (0, 90)):
            temp = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.circle(temp, (*self.cyan_glow, alpha), center, radius + extra, width)
            self.surface.blit(temp, (0, 0))

    def _draw_glow_line(self, start: tuple[int, int], end: tuple[int, int], width: int) -> None:
        for extra, alpha in ((10, 20), (6, 36), (2, 54)):
            temp = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.line(temp, (*self.cyan_glow, alpha), start, end, width + extra)
            self.surface.blit(temp, (0, 0))

    def _draw_glow_polygon(self, points: list[tuple[int, int]]) -> None:
        for inflate, alpha in ((20, 22), (12, 36), (6, 52)):
            temp = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            expanded = []
            cx = sum(point[0] for point in points) / len(points)
            cy = sum(point[1] for point in points) / len(points)
            for x, y in points:
                vx = x - cx
                vy = y - cy
                length = math.hypot(vx, vy) or 1.0
                expanded.append((int(x + vx / length * inflate), int(y + vy / length * inflate)))
            pygame.draw.polygon(temp, (*self.cyan_glow, alpha), expanded)
            self.surface.blit(temp, (0, 0))

    def _draw_diamond(self, center: tuple[int, int], size: int) -> None:
        points = [
            (center[0], center[1] - size),
            (center[0] + size, center[1]),
            (center[0], center[1] + size),
            (center[0] - size, center[1]),
        ]
        pygame.draw.polygon(self.surface, self.cyan_line, points)
        pygame.draw.polygon(self.surface, self.cyan_fill, points, 1)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((768, 1280))
    clock = pygame.time.Clock()
    avatar = HologramAvatar(768, 1280)
    emotions = ["neutral", "happy", "thinking", "excited", "concerned", "listening", "speaking"]
    idx = 0
    timer = 0.0
    running = True

    while running:
        delta = clock.tick(60) / 1000.0
        timer += delta
        if timer > 2.0:
            timer = 0.0
            idx = (idx + 1) % len(emotions)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
                running = False

        avatar.update(emotions[idx], delta)
        screen.blit(avatar.render(), (0, 0))
        pygame.display.flip()

    pygame.quit()