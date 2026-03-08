import pygame
from constante import *
from Ui import Toolbar, draw_hint
from Game_sate import GameState


pygame.init()
screen  = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption(WINDOW_TITLE)
clock   = pygame.time.Clock()
font    = pygame.font.SysFont(FONT_NAME, FONT_SIZE, bold=True)


toolbar = Toolbar(WINDOW_WIDTH)
state   = GameState(WINDOW_WIDTH, WINDOW_HEIGHT)


running = True
while running:
    dt = clock.tick(FPS) / 1000.0
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif toolbar.handle_click(event) and not state.creating:
            state.start_creation(mouse_pos)
        else:
            state.handle_event(event)

    toolbar.btn.active = state.creating

    state.update(mouse_pos,dt)

    screen.fill(COLOR_BG)
    state.draw(screen, font)
    toolbar.draw(screen, font, mouse_pos, len(state.objects))
    draw_hint(screen, font, WINDOW_HEIGHT, state.creating, len(state.objects))

    pygame.display.flip()


pygame.quit()