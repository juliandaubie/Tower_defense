import pygame
from constante import *


class Slot:
    """
    Case de la grille.

    kind : "build"  → case construisable (tour posable)
           "heart"  → case coeur à protéger (non construisable)
    """

    def __init__(self, x, y, label="", kind="build"):
        self.rect = pygame.Rect(0, 0, SLOT_SIZE, SLOT_SIZE)
        self.rect.center = (x, y)
        self.label = label
        self.kind = kind
        self.occupant = None
        self.highlighted = False
        self.invalid_timer = 0


    @property
    def is_free(self):
        return self.occupant is None

    def can_accept(self, obj):
        """Le coeur ne peut pas recevoir de tour."""
        return self.kind == "build" and self.is_free


    def _distance_to(self, obj):
        return (
            (obj.rect.centerx - self.rect.centerx) ** 2 + (obj.rect.centery - self.rect.centery) ** 2) ** 0.5

    def try_drop(self, obj):
        dist = self._distance_to(obj)
        if dist <= SLOT_SNAP_DISTANCE and self.can_accept(obj):
            self.occupant      = obj
            obj.rect.center    = self.rect.center
            obj.locked_in_slot = True
            return True
        if dist <= SLOT_SNAP_DISTANCE:
            self.invalid_timer = SLOT_INVALID_TICKS
        return False

    def release(self):
        if self.occupant:
            self.occupant.locked_in_slot = False
            self.occupant = None


    def update(self, dragging_obj):
        if self.invalid_timer > 0:
            self.invalid_timer -= 1

        if dragging_obj is None:
            self.highlighted = False
            return

        dist = self._distance_to(dragging_obj)
        self.highlighted = dist <= SLOT_SNAP_DISTANCE and self.can_accept(dragging_obj)


    def draw(self, surface, font):
        if self.kind == "heart":
            self._draw_heart(surface, font)
        else:
            self._draw_build(surface, font)

    def _draw_build(self, surface, font):
        if self.invalid_timer > 0:
            bg, border = COLOR_SLOT_INVALID, COLOR_SLOT_BORDER_INVALID
        elif self.occupant:
            bg, border = COLOR_SLOT_OCCUPIED, COLOR_SLOT_BORDER_OCCUPIED
        elif self.highlighted:
            bg, border = COLOR_SLOT_HOVER, COLOR_SLOT_BORDER_HOVER
        else:
            bg, border = COLOR_SLOT_EMPTY, COLOR_SLOT_BORDER_EMPTY

        pygame.draw.rect(surface, bg,     self.rect, border_radius=SLOT_BORDER_RADIUS)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=SLOT_BORDER_RADIUS)

        if self.label and not self.occupant:
            txt = font.render(self.label, True, COLOR_SLOT_LABEL)
            surface.blit(txt, txt.get_rect(center=self.rect.center))

    def _draw_heart(self, surface, font):
        pygame.draw.rect(surface, COLOR_SLOT_HEART, self.rect,
                         border_radius=SLOT_BORDER_RADIUS)
        pygame.draw.rect(surface, COLOR_SLOT_HEART_BORDER, self.rect,
                         width=2, border_radius=SLOT_BORDER_RADIUS)

        heart_font = pygame.font.SysFont(FONT_NAME, 28)
        icon = heart_font.render("♥", True, COLOR_SLOT_HEART_BORDER)
        surface.blit(icon, icon.get_rect(center=self.rect.center))