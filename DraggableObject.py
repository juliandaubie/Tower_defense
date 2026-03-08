import pygame
from constante import *


class DraggableObject:
    _id_counter = 0

    def __init__(self, x, y):
        DraggableObject._id_counter += 1
        self.id = DraggableObject._id_counter

        self.rect = pygame.Rect(0, 0, OBJ_WIDTH, OBJ_HEIGHT)
        self.rect.center = (x, y)

        self.dragging       = False
        self.locked_in_slot = False
        self._offset_x      = 0
        self._offset_y      = 0
        self._origin        = None


    def start_drag(self, mouse_pos):
        self.dragging  = True
        self._origin   = self.rect.topleft
        self._offset_x = self.rect.x - mouse_pos[0]
        self._offset_y = self.rect.y - mouse_pos[1]

    def stop_drag(self):
        self.dragging = False

    def cancel_drag(self):
        """Remet l'objet à sa position d'origine (drop raté)."""
        assert self._origin is not None, "cancel_drag appelé"
        self.rect.topleft = self._origin
        self.dragging = False


    def handle_mousedown(self, event):
        """Retourne True si cet objet est saisi."""
        if event.button == 1 and self.rect.collidepoint(event.pos):
            self.start_drag(event.pos)
            return True
        return False

    def handle_mouseup(self):
        self.stop_drag()


    def update(self, mouse_pos):
        if self.dragging:
            self.rect.x = mouse_pos[0] + self._offset_x
            self.rect.y = mouse_pos[1] + self._offset_y


    def draw(self, surface):
        color = COLOR_OBJ_DRAG if self.dragging else COLOR_OBJ
        pygame.draw.rect(surface, color, self.rect, border_radius=OBJ_BORDER_RADIUS)
        pygame.draw.rect(surface, COLOR_OBJ_BORDER, self.rect, width=2, border_radius=OBJ_BORDER_RADIUS)

        font  = pygame.font.SysFont(FONT_NAME, FONT_SIZE_OBJ, bold=True)
        #label = font.render(f"#{self.id}", True, COLOR_OBJ_LABEL)
        #surface.blit(label, label.get_rect(center=self.rect.center))

    def draw_ghost(self, surface):
        """Version semi-transparente (pendant la création)."""
        ghost = pygame.Surface((OBJ_WIDTH, OBJ_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(ghost, COLOR_OBJ_GHOST, ghost.get_rect(), border_radius=OBJ_BORDER_RADIUS)
        surface.blit(ghost, self.rect.topleft)
