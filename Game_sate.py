import pygame
from DraggableObject import DraggableObject
from Slot import Slot
from Enemy import Enemy
from constante import *


def build_slots(screen_w, screen_h):
    """
    Crée la grille de cases.
    - Cases du chemin (B1-B4) : ignorées (pas de Slot)
    - Case coeur (B5)         : Slot de kind="heart"
    - Toutes les autres       : Slot de kind="build"
    Retourne aussi la position de B5 pour le chemin des ennemis.
    """
    slots   = []
    cell_w  = (screen_w - GRID_MARGIN_X * 2) // GRID_COLS
    cell_h  = (screen_h - GRID_MARGIN_TOP - GRID_MARGIN_BOTTOM) // GRID_ROWS
    heart_pos = None

    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            label = GRID_ALL_LABELS[row * GRID_COLS + col]
            cx    = GRID_MARGIN_X + col * cell_w + cell_w // 2
            cy    = GRID_MARGIN_TOP + row * cell_h + cell_h // 2

            if label in GRID_PATH_LABELS:
                continue

            kind = "heart" if label == GRID_HEART_LABEL else "build"
            slots.append(Slot(cx, cy, label=label, kind=kind))

            if kind == "heart":
                heart_pos = (cx, cy)

    return slots, heart_pos

def compute_path_rect(screen_w, screen_h, heart_pos):
    """Retourne le Rect du couloir emprunté par les ennemis (ligne B)."""
    cell_h     = (screen_h - GRID_MARGIN_TOP - GRID_MARGIN_BOTTOM) // GRID_ROWS
    b_row_top  = GRID_MARGIN_TOP + cell_h       # ligne B commence après la ligne A
    path_width = heart_pos[0] + GRID_MARGIN_X   # jusqu'au bord droit du coeur
    return pygame.Rect(0, b_row_top, path_width, cell_h)

class GameState:

    def __init__(self, screen_w=WINDOW_WIDTH, screen_h=WINDOW_HEIGHT):
        self.slots, self.heart_pos = build_slots(screen_w, screen_h)
        self.path_rect = compute_path_rect(screen_w, screen_h, self.heart_pos)

        self.objects = []
        self.pending = None
        self.creating = False
        self.dragging_obj = None

        self.enemies = []
        self._spawn_timer = 0.0

    def _spawn_enemy(self):
        start_pos = (0, self.heart_pos[1])
        self.enemies.append(Enemy(start_pos, self.heart_pos))

    def start_creation(self, mouse_pos):
        self.pending  = DraggableObject(*mouse_pos)
        self.creating = True

    def cancel_creation(self):
        self.pending  = None
        self.creating = False


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._on_click(event)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._on_release(event)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and self.creating:
                self.cancel_creation()

    def _on_click(self, event):
        if self.creating:
            return

        for obj in reversed(self.objects):
            if obj.handle_mousedown(event):
                for slot in self.slots:
                    if slot.occupant is obj:
                        slot.release()
                self.dragging_obj = obj
                break

    def _on_release(self, event):
        if self.creating and self.pending:
            self._try_place(self.pending)
            self.creating = False
            self.pending  = None
            return

        if self.dragging_obj:
            placed = self._try_place(self.dragging_obj)
            if not placed:
                self.dragging_obj.cancel_drag()
            else:
                self.dragging_obj.handle_mouseup()
            self.dragging_obj = None

    def _try_place(self, obj):
        buildable = [s for s in self.slots if s.kind == "build"]
        if not buildable:
            return False

        best_slot = min(
            buildable,
            key=lambda s: (obj.rect.centerx - s.rect.centerx) ** 2
                        + (obj.rect.centery - s.rect.centery) ** 2
        )
        if best_slot.try_drop(obj):
            if obj not in self.objects:
                self.objects.append(obj)
            obj.stop_drag()
            return True
        return False


    def update(self, mouse_pos,dt):
        if self.pending:
            self.pending.rect.center = mouse_pos

        for obj in self.objects:
            obj.update(mouse_pos)

        active_drag = self.pending if self.creating else self.dragging_obj
        for slot in self.slots:
            slot.update(active_drag)

        self._spawn_timer += dt
        if self._spawn_timer >= ENEMY_SPAWN_DELAY:
            self._spawn_timer -= ENEMY_SPAWN_DELAY
            self._spawn_enemy()


        for enemy in self.enemies:
            enemy.update(dt)
        self.enemies = [e for e in self.enemies if e.alive or not e.reached]


    def draw(self, surface, font):
        self._draw_path(surface)

        for slot in self.slots:
            slot.draw(surface, font)

        for enemy in self.enemies:
            enemy.draw(surface)

        for obj in self.objects:
            obj.draw(surface)

        if self.pending:
            self.pending.draw_ghost(surface)

    def _draw_path(self, surface):
        pygame.draw.rect(surface, COLOR_PATH_BG, self.path_rect)
        pygame.draw.rect(surface, COLOR_PATH_BORDER, self.path_rect, width=1)