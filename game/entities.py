from __future__ import annotations

import random
from dataclasses import dataclass

import pygame

from .assets import assets
from .config import GROUND_HEIGHT, SCREEN_HEIGHT


@dataclass
class DinoConfig:
    name: str
    run: list[str]
    jump: str
    duck: list[str]
    obstacles: list[str]


class Dino(pygame.sprite.Sprite):
    def __init__(self, config: DinoConfig) -> None:
        super().__init__()
        self.config = config
        self.running_imgs = [assets.image(config.run[0], 0.5), assets.image(config.run[1], 0.5)]
        self.jumping_img = assets.image(config.jump, 0.5)
        self.ducking_imgs = [assets.image(config.duck[0], 0.5), assets.image(config.duck[1], 0.5)]

        self.image = self.running_imgs[0]
        self.rect = self.image.get_rect()
        self.rect.x = 60
        self.rect.y = SCREEN_HEIGHT - self.rect.height - GROUND_HEIGHT

        self.jump_sound = assets.sound("jump")
        self.jump_vel = -18
        self.gravity = 0.7
        self.is_jumping = False
        self.is_ducking = False
        self.step_index = 0.0

    def update(self, dt: float) -> None:
        if self.is_jumping:
            self.image = self.jumping_img
            self.rect.y += self.jump_vel * dt
            self.jump_vel += self.gravity * dt
            if self.rect.y >= SCREEN_HEIGHT - self.rect.height - GROUND_HEIGHT:
                self.rect.y = SCREEN_HEIGHT - self.rect.height - GROUND_HEIGHT
                self.is_jumping = False
                self.jump_vel = -18
        elif self.is_ducking:
            self.step_index = (self.step_index + 0.2 * dt) % len(self.ducking_imgs)
            self.image = self.ducking_imgs[int(self.step_index)]
        else:
            self.step_index = (self.step_index + 0.2 * dt) % len(self.running_imgs)
            self.image = self.running_imgs[int(self.step_index)]

    def jump(self) -> None:
        if not self.is_jumping:
            self.is_jumping = True
            if self.jump_sound:
                self.jump_sound.play()

    def duck(self) -> None:
        self.is_ducking = True

    def stand_up(self) -> None:
        self.is_ducking = False


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x: int, obstacle_types: list[str]) -> None:
        super().__init__()
        self.images = [assets.image(obstacle, 0.5) for obstacle in obstacle_types]
        self.image = random.choice(self.images)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = SCREEN_HEIGHT - self.rect.height - GROUND_HEIGHT

    def update(self, speed: float, dt: float) -> None:
        self.rect.x -= speed * dt
        if self.rect.right < 0:
            self.kill()


class Cloud(pygame.sprite.Sprite):
    def __init__(self) -> None:
        super().__init__()
        self.image = assets.image("cloud", 0.5)
        self.rect = self.image.get_rect()
        self.rect.x = 820 + random.randint(100, 300)
        self.rect.y = random.randint(40, 140)

    def update(self, speed: float, dt: float) -> None:
        self.rect.x -= speed * 0.4 * dt
        if self.rect.right < 0:
            self.kill()
