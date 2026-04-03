import pygame
import random
import math
from enum import Enum
from collections import namedtuple
import numpy as np

pygame.init()
font = pygame.font.SysFont('arial', 25)
font_large = pygame.font.SysFont('arial', 48, bold=True)
font_medium = pygame.font.SysFont('arial', 32)

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4

Point = namedtuple('Point', 'x, y')

# Colors
WHITE = (255, 255, 255)
RED = (200, 0, 0)
DARK_RED = (180, 0, 0)
GOLD = (255, 215, 0)
BLUE1 = (0, 0, 255)
BLUE2 = (0, 100, 255)
BLACK = (0, 0, 0)
EYE_WHITE = (255, 255, 255)
EYE_BLACK = (0, 0, 0)
ORANGE = (255, 140, 0)

BLOCK_SIZE = 20
SPEED = 40

class SnakeGameAI:
    def __init__(self, w=640, h=480):
        self.w = w
        self.h = h
        # init display with DOUBLEBUF for smoother animations
        self.display = pygame.display.set_mode((self.w, self.h), pygame.DOUBLEBUF)
        pygame.display.set_caption('Snake AI')
        self.clock = pygame.time.Clock()

        # Visual effect storage
        self.particles = []          # list of particle dicts
        self.score_popups = []       # list of (text, pos, timer)
        self.food_angle = 0
        self.food_pulse = 0
        self.scroll_offset = 0
        # Pre‑create stars
        self.stars = [(random.randint(0, w), random.randint(0, h)) for _ in range(200)]

        self.reset()

    def reset(self):
        # init game state (unchanged)
        self.direction = Direction.RIGHT
        self.head = Point(self.w // 2, self.h // 2)   # integer division to keep grid alignment
        self.snake = [
            self.head,
            Point(self.head.x - BLOCK_SIZE, self.head.y),
            Point(self.head.x - 2 * BLOCK_SIZE, self.head.y)
        ]
        self.score = 0
        self.food = None
        self._place_food()
        self.frame_iteration = 0

        # Clear visual effects
        self.particles.clear()
        self.score_popups.clear()

    def _place_food(self):
        x = random.randint(0, (self.w - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        y = random.randint(0, (self.h - BLOCK_SIZE) // BLOCK_SIZE) * BLOCK_SIZE
        self.food = Point(x, y)
        if self.food in self.snake:
            self._place_food()

    def play_step(self, action):
        self.frame_iteration += 1
        # 1. collect user input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        # 2. move
        self._move(action) # update the head
        self.snake.insert(0, self.head)

        # 3. check if game over
        reward = 0
        game_over = False
        if self.is_collision() or self.frame_iteration > 100 * len(self.snake):
            game_over = True
            reward = -10
            return reward, game_over, self.score

        # 4. place new food or just move
        if self.head == self.food:
            self.score += 1
            reward = 10
            self._place_food()
            # Add visual effects
            self._add_particles(self.head.x + BLOCK_SIZE // 2, self.head.y + BLOCK_SIZE // 2)
            self._add_score_popup(self.head.x, self.head.y)
        else:
            self.snake.pop()

        # Update visual effects
        self._update_particles()
        self._update_score_popups()
        self.food_angle += 0.05
        self.food_pulse = (math.sin(pygame.time.get_ticks() / 200) + 1) / 2
        self.scroll_offset = (self.scroll_offset - 1) % BLOCK_SIZE

        # 5. update ui and clock
        self._update_ui()
        self.clock.tick(SPEED)

        # 6. return game over and score
        return reward, game_over, self.score

    def is_collision(self, pt=None):
        if pt is None:
            pt = self.head
        # hits boundary
        if pt.x >= self.w - BLOCK_SIZE or pt.x < 0 or pt.y >= self.h - BLOCK_SIZE or pt.y < 0:
            return True
        # hits itself
        if pt in self.snake[1:]:
            return True
        return False

    def _move(self, action):
        # [straight, right, left]
        clock_wise = [Direction.RIGHT, Direction.DOWN, Direction.LEFT, Direction.UP]
        idx = clock_wise.index(self.direction)

        if np.array_equal(action, [1, 0, 0]):
            new_dir = clock_wise[idx] # no change
        elif np.array_equal(action, [0, 1, 0]):
            next_idx = (idx + 1) % 4
            new_dir = clock_wise[next_idx] # right turn r -> d -> l -> u
        else: # [0, 0, 1]
            next_idx = (idx - 1) % 4
            new_dir = clock_wise[next_idx] # left turn r -> u -> l -> d

        self.direction = new_dir

        x = self.head.x
        y = self.head.y
        if self.direction == Direction.RIGHT:
            x += BLOCK_SIZE
        elif self.direction == Direction.LEFT:
            x -= BLOCK_SIZE
        elif self.direction == Direction.DOWN:
            y += BLOCK_SIZE
        elif self.direction == Direction.UP:
            y -= BLOCK_SIZE

        self.head = Point(x, y)

    # ---------- Visual effect methods (added) ----------
    def _add_particles(self, x, y):
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(20, 40)
            color = random.choice([GOLD, RED, ORANGE])
            self.particles.append({
                'x': x, 'y': y,
                'vx': vx, 'vy': vy,
                'life': life,
                'color': color
            })

    def _update_particles(self):
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)

    def _draw_particles(self):
        for p in self.particles:
            size = max(1, int(p['life'] / 8))
            pygame.draw.circle(self.display, p['color'], (int(p['x']), int(p['y'])), size)

    def _add_score_popup(self, x, y):
        self.score_popups.append({
            'text': '+1',
            'x': x,
            'y': y,
            'timer': 30
        })

    def _update_score_popups(self):
        for p in self.score_popups[:]:
            p['timer'] -= 1
            if p['timer'] <= 0:
                self.score_popups.remove(p)

    def _draw_score_popups(self):
        for p in self.score_popups:
            y_offset = (30 - p['timer']) // 2
            text = font.render(p['text'], True, GOLD)
            self.display.blit(text, (p['x'] + BLOCK_SIZE // 2 - text.get_width() // 2,
                                      p['y'] - y_offset - 20))

    def _draw_background(self):
        # Gradient sky (dark blue to black)
        for y in range(self.h):
            color_val = int(10 + (y / self.h) * 50)
            pygame.draw.line(self.display, (0, 0, color_val), (0, y), (self.w, y))

        # Scrolling grid
        offset_x = self.scroll_offset
        offset_y = self.scroll_offset
        for x in range(offset_x, self.w, BLOCK_SIZE):
            pygame.draw.line(self.display, (40, 50, 70), (x, 0), (x, self.h), 1)
        for y in range(offset_y, self.h, BLOCK_SIZE):
            pygame.draw.line(self.display, (40, 50, 70), (0, y), (self.w, y), 1)

        # Stars
        for star in self.stars:
            self.display.set_at(star, (255, 255, 200))

    def _draw_snake(self):
        # Draw shadows first (for depth)
        for pt in self.snake:
            shadow_rect = pygame.Rect(pt.x + 3, pt.y + 3, BLOCK_SIZE, BLOCK_SIZE)
            pygame.draw.rect(self.display, (0, 0, 0, 80), shadow_rect)

        # Draw each segment
        for i, pt in enumerate(self.snake):
            is_head = (i == 0)
            x, y = pt.x, pt.y

            # Gradient fill (vertical)
            for j in range(BLOCK_SIZE):
                t = j / BLOCK_SIZE
                if is_head:
                    r = int(40 + t * 100)
                    g = int(100 + t * 100)
                    b = int(40 + t * 80)
                else:
                    r = int(20 + t * 60)
                    g = int(80 + t * 80)
                    b = int(20 + t * 60)
                pygame.draw.line(self.display, (r, g, b), (x, y + j), (x + BLOCK_SIZE, y + j))

            # Highlight on top
            pygame.draw.rect(self.display, (120, 220, 120), (x + 2, y + 2, BLOCK_SIZE - 4, 3))

            # Scales (dots)
            for sx in range(x + 5, x + BLOCK_SIZE - 5, 6):
                pygame.draw.circle(self.display, (50, 130, 50), (sx, y + BLOCK_SIZE - 4), 2)

            # Head features
            if is_head:
                # Eye positions relative to direction
                if self.direction == Direction.RIGHT:
                    eye1 = (x + BLOCK_SIZE - 6, y + 6)
                    eye2 = (x + BLOCK_SIZE - 6, y + BLOCK_SIZE - 10)
                elif self.direction == Direction.LEFT:
                    eye1 = (x + 6, y + 6)
                    eye2 = (x + 6, y + BLOCK_SIZE - 10)
                elif self.direction == Direction.UP:
                    eye1 = (x + 6, y + 6)
                    eye2 = (x + BLOCK_SIZE - 10, y + 6)
                else:  # DOWN
                    eye1 = (x + 6, y + BLOCK_SIZE - 10)
                    eye2 = (x + BLOCK_SIZE - 10, y + BLOCK_SIZE - 10)

                # Whites
                pygame.draw.circle(self.display, EYE_WHITE, eye1, 5)
                pygame.draw.circle(self.display, EYE_WHITE, eye2, 5)

                # Pupils (offset slightly in movement direction)
                off_x = 0
                off_y = 0
                if self.direction == Direction.RIGHT:
                    off_x = 2
                elif self.direction == Direction.LEFT:
                    off_x = -2
                elif self.direction == Direction.UP:
                    off_y = -2
                else:
                    off_y = 2
                pygame.draw.circle(self.display, EYE_BLACK, (eye1[0] + off_x, eye1[1] + off_y), 2)
                pygame.draw.circle(self.display, EYE_BLACK, (eye2[0] + off_x, eye2[1] + off_y), 2)

                # Tongue (flickers every 200 ms)
                if (pygame.time.get_ticks() // 200) % 2 == 0:
                    if self.direction == Direction.RIGHT:
                        pygame.draw.line(self.display, RED, (x + BLOCK_SIZE, y + BLOCK_SIZE//2),
                                         (x + BLOCK_SIZE + 6, y + BLOCK_SIZE//2), 2)
                    elif self.direction == Direction.LEFT:
                        pygame.draw.line(self.display, RED, (x, y + BLOCK_SIZE//2),
                                         (x - 6, y + BLOCK_SIZE//2), 2)
                    elif self.direction == Direction.UP:
                        pygame.draw.line(self.display, RED, (x + BLOCK_SIZE//2, y),
                                         (x + BLOCK_SIZE//2, y - 6), 2)
                    else:
                        pygame.draw.line(self.display, RED, (x + BLOCK_SIZE//2, y + BLOCK_SIZE),
                                         (x + BLOCK_SIZE//2, y + BLOCK_SIZE + 6), 2)

            # Border
            pygame.draw.rect(self.display, BLACK, (x, y, BLOCK_SIZE, BLOCK_SIZE), 1)

    def _draw_food(self):
        """Draw a rotating, pulsing star."""
        cx = self.food.x + BLOCK_SIZE // 2
        cy = self.food.y + BLOCK_SIZE // 2
        radius = BLOCK_SIZE // 2 - 2
        num_points = 5
        points = []
        for i in range(num_points * 2):
            r = radius if i % 2 == 0 else radius // 2
            theta = self.food_angle + (i * math.pi / num_points)
            x = cx + r * math.cos(theta)
            y = cy + r * math.sin(theta)
            points.append((x, y))

        # Glow (outer rings)
        for i in range(3, 0, -1):
            glow_radius = radius + i + int(self.food_pulse * 3)
            glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            glow_color = (255, 100 + i * 30, 100, 50)
            pygame.draw.circle(glow_surf, glow_color, (glow_radius, glow_radius), glow_radius)
            self.display.blit(glow_surf, (cx - glow_radius, cy - glow_radius))

        # Star
        pygame.draw.polygon(self.display, RED, points)
        # Inner highlight
        inner_points = [(cx + (x - cx) * 0.6, cy + (y - cy) * 0.6) for (x, y) in points]
        pygame.draw.polygon(self.display, (255, 150, 150), inner_points)

        # Stem
        stem_x = self.food.x + BLOCK_SIZE // 2 - 2
        stem_y = self.food.y - 5
        pygame.draw.rect(self.display, (100, 200, 100), (stem_x, stem_y, 4, 8))

    def _update_ui(self):
        """Draw everything on screen."""
        self._draw_background()
        self._draw_snake()
        self._draw_food()
        self._draw_particles()
        self._draw_score_popups()

        # Score display (same style as original, but with a panel)
        score_text = font.render("Score: " + str(self.score), True, WHITE)
        panel = pygame.Surface((score_text.get_width() + 20, 35), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 150))
        self.display.blit(panel, (10, 10))
        self.display.blit(score_text, (20, 15))

        pygame.display.flip()