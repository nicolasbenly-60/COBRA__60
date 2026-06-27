"""
APPLICATION - les cas d'usage.

Ici on utilise les trucs du domain pour faire avancer le jeu. Pas de
pygame non plus ici, juste de la logique : on reçoit une direction,
on renvoie le nouvel état du jeu.
"""

from snake.domain.entities import Direction, Food, GameState
from snake.domain.rules import is_out_of_bounds, is_self_collision


class StartGameUseCase:
    """Crée une nouvelle partie (serpent au milieu, nourriture placée random)."""

    def __init__(self, grid_width: int, grid_height: int):
        self.grid_width = grid_width
        self.grid_height = grid_height

    def execute(self) -> GameState:
        from snake.domain.entities import Snake, Position

        # on met le serpent pile au centre de la grille pour commencer
        start_x, start_y = self.grid_width // 2, self.grid_height // 2
        snake = Snake(body=[Position(start_x, start_y)], direction=Direction.RIGHT)
        food = Food.spawn_random(self.grid_width, self.grid_height, forbidden=snake.body)

        return GameState(
            snake=snake,
            food=food,
            grid_width=self.grid_width,
            grid_height=self.grid_height,
            score=0,
            is_game_over=False,
        )


class UpdateGameUseCase:
    """Fait avancer le jeu d'un tick (à chaque tour de boucle)."""

    def execute(self, state: GameState, requested_direction: Direction | None) -> GameState:
        # si la partie est finie on touche plus à rien
        if state.is_game_over:
            return state

        # si le joueur a appuyé sur une touche, on essaie de tourner
        # (ça sera ignoré tout seul si c'est un demi-tour interdit)
        if requested_direction is not None:
            state.snake.change_direction(requested_direction)

        # on calcule où irait la tête sans encore bouger pour de vrai
        next_head = state.snake.next_head_position()

        # collision avec un mur -> game over
        if is_out_of_bounds(next_head, state.grid_width, state.grid_height):
            state.is_game_over = True
            return state

        # collision avec lui même -> game over aussi
        if is_self_collision(next_head, state.snake):
            state.is_game_over = True
            return state

        # est-ce qu'on tombe sur la nourriture ?
        eats_food = next_head == state.food.position

        # on bouge le serpent pour de vrai. S'il mange, on grandit
        # (la queue n'est pas enlevée dans ce cas)
        state.snake.move_to(next_head, grow=eats_food)

        if eats_food:
            state.score += 1
            # nouvelle nourriture ailleurs
            state.food = Food.spawn_random(
                state.grid_width, state.grid_height, forbidden=state.snake.body
            )

        return state
