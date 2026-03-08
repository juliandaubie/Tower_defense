import pygame
from constante import *


class Enemy:

    def __init__(self, start_pos, target_pos):
        """
        start_pos  : (x, y) point de départ (bord gauche, hauteur de la ligne B)
        target_pos : (x, y) centre de la case B5
        """
        self.rect = pygame.Rect(0, 0, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.rect.center = start_pos


        self.x = float(start_pos[0])
        self.y = float(start_pos[1])

        self.target   = target_pos
        self.hp       = ENEMY_MAX_HP
        self.max_hp   = ENEMY_MAX_HP
        self.alive    = True
        self.reached  = False


        dx = target_pos[0] - start_pos[0]
        dy = target_pos[1] - start_pos[1]
        dist = (dx ** 2 + dy ** 2) ** 0.5
        self.dir_x = dx / dist if dist > 0 else 0
        self.dir_y = dy / dist if dist > 0 else 0


    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        if self.hp == 0:
            self.alive = False

    def _has_reached_target(self):
        """Vérifie si l'ennemi a dépassé ou atteint la case cible."""
        dx = self.target[0] - self.x
        dy = self.target[1] - self.y

        return (dx * self.dir_x + dy * self.dir_y) <= 0


    def update(self, dt):
        """dt : delta time en secondes (fourni par clock.tick / 1000)."""
        if not self.alive or self.reached:
            return

        self.x += self.dir_x * ENEMY_SPEED * dt
        self.y += self.dir_y * ENEMY_SPEED * dt
        self.rect.center = (int(self.x), int(self.y))

        if self._has_reached_target():
            self.reached = True
            self.alive   = False


    def draw(self, surface):

        pygame.draw.rect(surface, COLOR_ENEMY, self.rect,
                         border_radius=ENEMY_BORDER_RADIUS)
        pygame.draw.rect(surface, COLOR_ENEMY_BORDER, self.rect,
                         width=2, border_radius=ENEMY_BORDER_RADIUS)


        bar_x = self.rect.centerx - ENEMY_HP_BAR_W // 2
        bar_y = self.rect.top - ENEMY_HP_BAR_OFFSET - ENEMY_HP_BAR_H

        bg_rect  = pygame.Rect(bar_x, bar_y, ENEMY_HP_BAR_W, ENEMY_HP_BAR_H)
        hp_ratio = self.hp / self.max_hp
        hp_rect  = pygame.Rect(bar_x, bar_y, int(ENEMY_HP_BAR_W * hp_ratio), ENEMY_HP_BAR_H)

        pygame.draw.rect(surface, COLOR_ENEMY_HP_BG,  bg_rect,  border_radius=2)
        pygame.draw.rect(surface, COLOR_ENEMY_HP_BAR, hp_rect,  border_radius=2)