"""
APPLICATION - les "ports" (interfaces).

L'idée : l'application dit ce dont elle a besoin (afficher un état,
lire une touche...) sans savoir comment ça sera fait derrière. C'est
l'infrastructure (pygame) qui va venir remplir ces interfaces.
"""

from abc import ABC, abstractmethod
from snake.domain.entities import Direction, GameState


class InputPort(ABC):
    """Comment on récupère ce que fait le joueur (touches pressées etc)."""

    @abstractmethod
    def get_direction_input(self) -> Direction | None:
        # doit renvoyer la nouvelle direction demandée, ou None si rien
        raise NotImplementedError

    @abstractmethod
    def is_quit_requested(self) -> bool:
        raise NotImplementedError


class RendererPort(ABC):
    """Comment on affiche le jeu."""

    @abstractmethod
    def render(self, state: GameState) -> None:
        raise NotImplementedError

    @abstractmethod
    def render_game_over(self, state: GameState) -> None:
        raise NotImplementedError


class ClockPort(ABC):
    """Gère la vitesse du jeu (fps)."""

    @abstractmethod
    def tick(self, fps: int) -> None:
        raise NotImplementedError
