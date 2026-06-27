"""
PRESENTATION - la boucle de jeu.

C'est ici qu'on assemble tout : on prend les use cases (application)
et les adapters pygame (infrastructure) et on les fait tourner ensemble
dans une boucle classique tant que le joueur n'a pas perdu/quitté.
"""

import pygame
import sys

from snake.application.ports import InputPort, RendererPort, ClockPort
from snake.application.use_cases import StartGameUseCase, UpdateGameUseCase
from snake.domain.entities import GameState

FPS = 10


class GameLoop:
    """Fait tourner une partie de Snake du début à la fin."""

    def __init__(
        self,
        start_game_use_case: StartGameUseCase,
        update_game_use_case: UpdateGameUseCase,
        input_adapter: InputPort,
        renderer: RendererPort,
        clock: ClockPort,
    ):
        # tout est reçu en paramètre (injecté depuis main.py), la
        # boucle ne construit rien elle même
        self._start_game_use_case = start_game_use_case
        self._update_game_use_case = update_game_use_case
        self._input_adapter = input_adapter
        self._renderer = renderer
        self._clock = clock

    def run(self) -> None:
        state: GameState = self._start_game_use_case.execute()

        while not self._input_adapter.is_quit_requested():
            direction = self._input_adapter.get_direction_input()
            state = self._update_game_use_case.execute(state, direction)

            if state.is_game_over:
                self._renderer.render_game_over(state)
                pygame.time.wait(2000)
                break

            self._renderer.render(state)
            self._clock.tick(FPS)

        pygame.quit()
        sys.exit()
