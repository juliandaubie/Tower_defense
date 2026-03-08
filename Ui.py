import pygame
from constante import *


class Button:
    """Bouton rectangulaire avec états hover / actif."""

    def __init__(self, x, y, w, h, text):
        self.rect   = pygame.Rect(x, y, w, h)
        self.text   = text
        self.active = False

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def draw(self, surface, font, mouse_pos):
        if self.active:
            color = COLOR_BTN_ACTIVE
        elif self.is_hovered(mouse_pos):
            color = COLOR_BTN_HOVER
        else:
            color = COLOR_BTN_NORMAL

        pygame.draw.rect(surface, color, self.rect, border_radius=BTN_BORDER_RADIUS)
        label = font.render(self.text, True, COLOR_TEXT)
        surface.blit(label, label.get_rect(center=self.rect.center))


class Toolbar:
    """Barre d'outils en haut de l'écran."""

    def __init__(self, width):
        self.rect = pygame.Rect(0, 0, width, TOOLBAR_HEIGHT)
        self.btn  = Button(BTN_X, BTN_Y, BTN_WIDTH, BTN_HEIGHT, BTN_LABEL)

    def handle_click(self, event):
        """Retourne True si le bouton a été cliqué."""
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.btn.rect.collidepoint(event.pos)
        )

    def draw(self, surface, font, mouse_pos, obj_count):
        pygame.draw.rect(surface, COLOR_TOOLBAR_BG, self.rect)
        pygame.draw.line(surface, COLOR_TOOLBAR_LINE,
                         (0, TOOLBAR_HEIGHT), (self.rect.width, TOOLBAR_HEIGHT), 1)
        self.btn.draw(surface, font, mouse_pos)

        counter = font.render(f"Objets : {obj_count}", True, COLOR_HINT)
        surface.blit(counter, (self.rect.right - counter.get_width() - 20, 26))


def draw_hint(surface, font, screen_h, creating, obj_count):
    """Affiche un message contextuel en bas de l'écran."""
    if creating:
        msg = "Relâchez sur une case pour placer l'objet  •  Échap pour annuler"
    elif obj_count == 0:
        msg = "Cliquez sur « Nouvel objet » pour commencer"
    else:
        msg = "Glissez un objet vers une case  •  Vous pouvez le repositionner"

    hint = font.render(msg, True, COLOR_HINT)
    surface.blit(hint, (surface.get_width() // 2 - hint.get_width() // 2, screen_h - 30))