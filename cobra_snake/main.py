"""
Snake - Mini projet avec Clean Architecture
Auteur : NICOLAS Karl Benly

Point d'entrée du programme. C'est ici qu'on branche pygame
(infrastructure) avec la logique du jeu (application/domain).
"""

import pygame

from snake.application.use_cases import StartGameUseCase, UpdateGameUseCase
from snake.infrastructure.pygame_adapter import (
    PygameInputAdapter,
    PygameRenderer,
    PygameClock,
)
from snake.presentation.game_loop import GameLoop

GRID_WIDTH = 24
GRID_HEIGHT = 18


def main() -> None:
    pygame.init()

    start_game_use_case = StartGameUseCase(grid_width=GRID_WIDTH, grid_height=GRID_HEIGHT)
    update_game_use_case = UpdateGameUseCase()

    input_adapter = PygameInputAdapter()
    renderer = PygameRenderer(grid_width=GRID_WIDTH, grid_height=GRID_HEIGHT)
    clock = PygameClock()

    # on injecte toutes les dépendances concrètes dans la boucle de jeu
    game_loop = GameLoop(
        start_game_use_case=start_game_use_case,
        update_game_use_case=update_game_use_case,
        input_adapter=input_adapter,
        renderer=renderer,
        clock=clock,
    )
    game_loop.run()


if __name__ == "__main__":
    main()
