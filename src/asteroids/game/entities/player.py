import math

import pygame

from asteroids.config.settings import ENTITY_HEALTH, ENTITY_SHOOT_DELAY, ENTITY_SPEED
from asteroids.game.entities.bullet import Bullet
from asteroids.game.entities.entity import Entity
from asteroids.input.controls import PlayerControls


class Player(Entity):
    def __init__(self, name: str, position: tuple):
        super().__init__(name, "Player", position, (60, 60))
        self.health = ENTITY_HEALTH[self.name]
        self.shoot_delay = 1
        self.score = 0
        self.angle = 0
        self.speed = 0.0
        self.max_speed = ENTITY_SPEED[self.name]
        self.acceleration = 0.1
        self.rotation_speed = ENTITY_SPEED[self.name]
        self.direction = pygame.Vector2(0, -1)

    def apply_controls(self, controls: PlayerControls | None = None):
        controls = controls or PlayerControls()
        if controls.rotate_left:
            self.angle -= self.rotation_speed
        if controls.rotate_right:
            self.angle += self.rotation_speed

        if controls.accelerate:
            self.speed += self.acceleration
            if self.speed > self.max_speed:
                self.speed = self.max_speed
        elif controls.reverse:
            self.speed -= self.acceleration
            if self.speed < -self.max_speed:
                self.speed = -self.max_speed
        else:
            if self.speed > 0:
                self.speed -= self.acceleration / 4
                if self.speed < 0:
                    self.speed = 0
            elif self.speed < 0:
                self.speed += self.acceleration / 4
                if self.speed > 0:
                    self.speed = 0

        rad = math.radians(self.angle)
        self.direction = pygame.Vector2(math.sin(rad), -math.cos(rad))

    def move(self, controls: PlayerControls | None = None):
        # Compatibilidade: se controles não forem passados, mantém comportamento neutro.
        if controls is not None:
            self.apply_controls(controls)

        self.pos_x += self.direction.x * self.speed
        self.pos_y += self.direction.y * self.speed

        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

    def draw(self, window: pygame.Surface):
        rotated_image = pygame.transform.rotate(self.surf, -self.angle)
        rotated_rect = rotated_image.get_rect(center=self.rect.center)
        window.blit(rotated_image, rotated_rect)

    def shoot(self, controls: PlayerControls | None = None):
        self.shoot_delay -= 1
        if self.shoot_delay <= 0:
            self.shoot_delay = ENTITY_SHOOT_DELAY[self.name]
            wants_shoot = bool(controls.shoot) if controls is not None else False
            if wants_shoot:
                rad = math.radians(self.angle)
                direction = pygame.Vector2(math.sin(rad), -math.cos(rad))
                return Bullet(f"bullet{self.name}", self.rect.center, direction, self.angle)
