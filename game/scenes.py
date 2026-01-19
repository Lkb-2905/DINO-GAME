from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Optional

import pygame

from .assets import assets
from .config import FPS, GROUND_HEIGHT, PALETTE, SCREEN_HEIGHT, SCREEN_WIDTH, TITLE
from .effects import Scanlines
from .entities import Cloud, Dino, DinoConfig, Obstacle
from .storage import load_high_score, save_high_score
from .ui import draw_panel, draw_shadow_text


@dataclass
class SceneResult:
    next_scene: Optional[str] = None
    payload: Optional[object] = None


class SelectionScene:
    def __init__(self) -> None:
        self.font = assets.font(18)
        self.small_font = assets.font(12)
        self.title_font = assets.font(28)
        self.animation_index = 0
        self.animation_timer = 0
        self.selected_dino = 0
        self.scanlines = Scanlines()

        self.dino_options = [
            DinoConfig(
                name="T-REX",
                run=["dino_run1", "dino_run2"],
                jump="dino_jump",
                duck=["dino_duck1", "dino_duck2"],
                obstacles=["cactus1", "cactus2", "cactus3"],
            ),
            DinoConfig(
                name="MARIO",
                run=["dino2_run1", "dino2_run2"],
                jump="dino2_jump",
                duck=["dino2_duck1", "dino2_duck2"],
                obstacles=["robot1", "robot2", "robot3"],
            ),
            DinoConfig(
                name="ROBOT",
                run=["dino3_run1", "dino3_run2"],
                jump="dino3_jump",
                duck=["dino3_duck1", "dino3_duck2"],
                obstacles=["fire1", "fire2", "rock"],
            ),
        ]

        self.thumbnails = [assets.image(option.run[0], 0.35) for option in self.dino_options]

    def handle_events(self, events: list[pygame.event.Event]) -> Optional[DinoConfig]:
        for event in events:
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.selected_dino = (self.selected_dino - 1) % len(self.dino_options)
                elif event.key == pygame.K_RIGHT:
                    self.selected_dino = (self.selected_dino + 1) % len(self.dino_options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return self.dino_options[self.selected_dino]
                elif event.key == pygame.K_q:
                    raise SystemExit
        return None

    def update(self, dt: float) -> None:
        self.animation_timer += dt
        if self.animation_timer > 10:
            self.animation_timer = 0
            self.animation_index = (self.animation_index + 1) % 2

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(PALETTE["bg"])
        draw_shadow_text(screen, TITLE, self.title_font, (SCREEN_WIDTH // 2 - 140, 20))

        panel_rect = pygame.Rect(60, 70, SCREEN_WIDTH - 120, 200)
        draw_panel(screen, panel_rect)

        controls = [
            "← → : Choisir",
            "ENTRER / ESPACE : Valider",
            "Q : Quitter",
        ]
        for index, line in enumerate(controls):
            text = self.small_font.render(line, True, PALETTE["fg"])
            screen.blit(text, (panel_rect.x + 20, panel_rect.y + 20 + index * 18))

        option_width = 170
        start_x = SCREEN_WIDTH // 2 - (len(self.dino_options) * option_width) // 2

        for i, (option, thumb) in enumerate(zip(self.dino_options, self.thumbnails)):
            x = start_x + i * option_width
            y = 150
            if i == self.selected_dino:
                pygame.draw.rect(screen, PALETTE["accent"], (x - 8, y - 8, 90, 90), 2)
                current_frame = option.run[self.animation_index]
                animated_thumb = assets.image(current_frame, 0.35)
                screen.blit(animated_thumb, (x, y))
            else:
                screen.blit(thumb, (x, y))

            name_text = self.small_font.render(option.name, True, PALETTE["fg"])
            screen.blit(name_text, (x, y + 70))

        self.scanlines.draw(screen)


class GameScene:
    def __init__(self, dino_config: DinoConfig) -> None:
        self.font = assets.font(14)
        self.title_font = assets.font(20)
        self.small_font = assets.font(12)

        self.dino_config = dino_config
        self.dino = Dino(dino_config)
        self.all_sprites = pygame.sprite.Group(self.dino)
        self.obstacles = pygame.sprite.Group()
        self.clouds = pygame.sprite.Group()

        self.speed = 5.0
        self.score = 0.0
        self.high_score = float(load_high_score())
        self.game_over = False

        self.bg_sound = assets.sound("background")
        self.crash_sound = assets.sound("crash")
        self.score_sound = assets.sound("score")

        self.scanlines = Scanlines(alpha=20)
        self.bg_offset = 0.0
        self.dt = 1.0
        self.stars = [
            (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT - 80), random.randint(60, 160))
            for _ in range(45)
        ]

        if self.bg_sound:
            self.bg_sound.play(-1)

    def handle_events(self, events: list[pygame.event.Event]) -> SceneResult:
        for event in events:
            if event.type == pygame.QUIT:
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.game_over:
                    self.dino.jump()
                elif event.key == pygame.K_DOWN and not self.game_over:
                    self.dino.duck()
                elif self.game_over:
                    if event.key == pygame.K_r:
                        return SceneResult(next_scene="restart", payload=self.dino_config)
                    if event.key == pygame.K_b:
                        return SceneResult(next_scene="menu")
                    if event.key == pygame.K_q:
                        raise SystemExit
            if event.type == pygame.KEYUP and event.key == pygame.K_DOWN:
                self.dino.stand_up()
        return SceneResult()

    def update(self, dt: float) -> None:
        self.dt = dt
        if self.game_over:
            return

        previous_score = int(self.score)
        self.score += 0.12 * dt
        current_score = int(self.score)
        if current_score != previous_score and current_score % 100 == 0:
            if self.score_sound:
                self.score_sound.play()
        if current_score != previous_score and current_score % 150 == 0:
            self.speed += 0.25 * dt

        self._spawn_obstacles()
        self._spawn_clouds()

        self.dino.update(dt)
        for obstacle in self.obstacles:
            obstacle.update(self.speed, dt)
        for cloud in self.clouds:
            cloud.update(self.speed, dt)

        reduced_rect = self.dino.rect.inflate(-10, -10)
        if any(ob.rect.colliderect(reduced_rect) for ob in self.obstacles):
            self.game_over = True
            if self.crash_sound:
                self.crash_sound.play()
            self.high_score = max(self.high_score, self.score)
            save_high_score(int(self.high_score))

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)

        self.clouds.draw(screen)
        self.obstacles.draw(screen)
        screen.blit(self.dino.image, self.dino.rect)

        score_text = self.font.render(
            f"Score {int(self.score):05d}  |  Best {int(self.high_score):05d}",
            True,
            PALETTE["fg"],
        )
        screen.blit(score_text, (20, 18))
        draw_shadow_text(screen, TITLE, self.title_font, (SCREEN_WIDTH - 220, 14))

        if self.game_over:
            panel = pygame.Rect(190, 90, 420, 140)
            draw_panel(screen, panel)
            game_over_text = self.title_font.render("GAME OVER", True, PALETTE["danger"])
            screen.blit(game_over_text, (panel.centerx - game_over_text.get_width() // 2, panel.y + 20))
            restart_text = self.small_font.render("R: Recommencer  |  B: Menu  |  Q: Quitter", True, PALETTE["fg"])
            screen.blit(restart_text, (panel.centerx - restart_text.get_width() // 2, panel.y + 80))

        self.scanlines.draw(screen)

    def _spawn_obstacles(self) -> None:
        if random.randint(1, 55) == 2 and len(self.obstacles) < 2:
            obstacle = Obstacle(SCREEN_WIDTH + 20, self.dino_config.obstacles)
            self.obstacles.add(obstacle)
            self.all_sprites.add(obstacle)

    def _spawn_clouds(self) -> None:
        if random.randint(1, 100) == 1 and len(self.clouds) < 6:
            cloud = Cloud()
            self.clouds.add(cloud)
            self.all_sprites.add(cloud)

    def _draw_background(self, screen: pygame.Surface) -> None:
        screen.fill(PALETTE["bg"])
        if assets.has_image("sky"):
            sky = assets.image("sky", 1.0)
            ground = assets.image("ground", 1.0) if assets.has_image("ground") else None
            sky_y = SCREEN_HEIGHT - (ground.get_height() if ground else 60) - sky.get_height()
            for x in range(0, SCREEN_WIDTH, sky.get_width()):
                screen.blit(sky, (x, sky_y))
        else:
            pygame.draw.rect(screen, PALETTE["panel"], (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
            for x, y, alpha in self.stars:
                color = (alpha, alpha, alpha)
                pygame.draw.circle(screen, color, (x, y), 1)

        if assets.has_image("ground"):
            ground = assets.image("ground", 1.0)
            self.bg_offset = (self.bg_offset - self.speed * self.dt) % ground.get_width()
            ground_y = SCREEN_HEIGHT - ground.get_height()
            for x in range(-ground.get_width(), SCREEN_WIDTH + ground.get_width(), ground.get_width()):
                screen.blit(ground, (x + self.bg_offset, ground_y))
        else:
            pygame.draw.rect(
                screen,
                PALETTE["panel_border"],
                (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT),
                0,
            )

        pygame.draw.rect(
            screen,
            PALETTE["panel_border"],
            (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT),
            2,
        )


class App:
    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.scene: object = SelectionScene()

    def run(self) -> None:
        running = True
        while running:
            events = pygame.event.get()
            dt = self.clock.tick(FPS) / 16.666
            if isinstance(self.scene, SelectionScene):
                selection = self.scene.handle_events(events)
                if selection:
                    self.scene = GameScene(selection)
                self.scene.update(dt)
                self.scene.draw(self.screen)
            elif isinstance(self.scene, GameScene):
                result = self.scene.handle_events(events)
                if result.next_scene == "restart":
                    self.scene = GameScene(result.payload)
                elif result.next_scene == "menu":
                    self.scene = SelectionScene()
                self.scene.update(dt)
                self.scene.draw(self.screen)

            pygame.display.flip()
