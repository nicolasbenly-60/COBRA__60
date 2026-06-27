"""
INFRASTRUCTURE - tout ce qui touche pygame est ici.

C'est le seul fichier qui a le droit d'importer pygame. Il remplit les
ports définis dans application/ports.py. Si un jour on veut changer
pygame pour autre chose, on a juste ce fichier à toucher.
"""

import pygame
from snake.application.ports import InputPort, RendererPort, ClockPort
from snake.domain.entities import Direction, GameState

CELL_SIZE = 25
BACKGROUND_COLOR = (235, 235, 230)
SNAKE_BODY_COLOR = (15, 15, 15)
SNAKE_OUTLINE_COLOR = (160, 160, 160)
SNAKE_EYE_COLOR = (212, 175, 55)
FOOD_COLOR = (220, 50, 50)
TEXT_COLOR = (20, 20, 20)

# table pour transformer une touche pygame en direction du jeu
_KEY_TO_DIRECTION = {
    pygame.K_UP: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_w: Direction.UP,
    pygame.K_s: Direction.DOWN,
    pygame.K_a: Direction.LEFT,
    pygame.K_d: Direction.RIGHT,
}


class PygameInputAdapter(InputPort):
    """Gère le clavier, et fait le lien avec InputPort attendu par l'application."""

    def __init__(self):
        self._quit_requested = False
        self._pending_direction: Direction | None = None

    def _poll_events(self) -> None:
        # on lit tous les évènements pygame du tour (touches, fermeture
        # de fenêtre, etc.)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit_requested = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._quit_requested = True
                elif event.key in _KEY_TO_DIRECTION:
                    self._pending_direction = _KEY_TO_DIRECTION[event.key]

    def get_direction_input(self) -> Direction | None:
        self._poll_events()
        direction = self._pending_direction
        # on reset après lecture sinon la direction reste collée
        self._pending_direction = None
        return direction

    def is_quit_requested(self) -> bool:
        return self._quit_requested


class PygameRenderer(RendererPort):
    """S'occupe d'afficher le jeu dans la fenêtre pygame."""

    def __init__(self, grid_width: int, grid_height: int):
        pygame.font.init()
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.screen = pygame.display.set_mode(
            (grid_width * CELL_SIZE, grid_height * CELL_SIZE)
        )
        pygame.display.set_caption("Snake - Clean Architecture")
        self.font = pygame.font.SysFont("consolas", 28)

    def render(self, state: GameState) -> None:
        self.screen.fill(BACKGROUND_COLOR)

        # on dessine chaque morceau du serpent, en noir avec un contour gris
        for index, segment in enumerate(state.snake.body):
            rect = pygame.Rect(
                segment.x * CELL_SIZE, segment.y * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1
            )
            pygame.draw.rect(self.screen, SNAKE_BODY_COLOR, rect)
            pygame.draw.rect(self.screen, SNAKE_OUTLINE_COLOR, rect, width=1)

            # seulement sur la tête (index 0) on ajoute les yeux
            if index == 0:
                self._draw_eyes(rect, state.snake.direction)

        # la nourriture, en rouge
        food_rect = pygame.Rect(
            state.food.position.x * CELL_SIZE,
            state.food.position.y * CELL_SIZE,
            CELL_SIZE - 1,
            CELL_SIZE - 1,
        )
        pygame.draw.rect(self.screen, FOOD_COLOR, food_rect)

        # le score en haut à gauche
        score_surface = self.font.render(f"Score: {state.score}", True, TEXT_COLOR)
        self.screen.blit(score_surface, (8, 4))

        pygame.display.flip()

    def _draw_eyes(self, head_rect: pygame.Rect, direction: Direction) -> None:
        # petits cercles dorés, placés différemment selon la direction
        # pour donner l'impression que le serpent "regarde" où il va
        eye_radius = max(2, CELL_SIZE // 8)
        offset = CELL_SIZE // 4

        if direction == Direction.RIGHT:
            eye_positions = [
                (head_rect.right - offset, head_rect.top + offset),
                (head_rect.right - offset, head_rect.bottom - offset),
            ]
        elif direction == Direction.LEFT:
            eye_positions = [
                (head_rect.left + offset, head_rect.top + offset),
                (head_rect.left + offset, head_rect.bottom - offset),
            ]
        elif direction == Direction.UP:
            eye_positions = [
                (head_rect.left + offset, head_rect.top + offset),
                (head_rect.right - offset, head_rect.top + offset),
            ]
        else:  # Direction.DOWN
            eye_positions = [
                (head_rect.left + offset, head_rect.bottom - offset),
                (head_rect.right - offset, head_rect.bottom - offset),
            ]

        for eye_x, eye_y in eye_positions:
            pygame.draw.circle(self.screen, SNAKE_EYE_COLOR, (eye_x, eye_y), eye_radius)

    def render_game_over(self, state: GameState) -> None:
        # on réaffiche le jeu derrière, avec un voile noir semi-transparent
        # par dessus, et le score final au milieu
        self.render(state)
        overlay = pygame.Surface(self.screen.get_size())
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        text = self.font.render(
            f"GAME OVER - Score final: {state.score}", True, TEXT_COLOR
        )
        text_rect = text.get_rect(
            center=(self.grid_width * CELL_SIZE // 2, self.grid_height * CELL_SIZE // 2)
        )
        self.screen.blit(text, text_rect)
        pygame.display.flip()


class PygameClock(ClockPort):
    """Gère la vitesse du jeu avec l'horloge de pygame."""

    def __init__(self):
        self._clock = pygame.time.Clock()

    def tick(self, fps: int) -> None:
        self._clock.tick(fps)
