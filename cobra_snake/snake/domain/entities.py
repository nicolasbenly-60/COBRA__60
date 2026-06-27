"""
DOMAIN - le coeur du jeu.

Ici c'est juste la logique du snake : positions, direction, etc.
Pas le droit d'importer pygame dans ce fichier, sinon ça casse toute
la séparation entre la logique du jeu et l'affichage.
"""

from dataclasses import dataclass, field
from enum import Enum
import random


class Direction(Enum):
    """Les 4 directions du serpent, sous forme de (dx, dy)."""
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def is_opposite(self, other: "Direction") -> bool:
        # sert à empêcher le serpent de faire un demi-tour direct
        # (sinon il fonce direct dans son propre corps)
        dx1, dy1 = self.value
        dx2, dy2 = other.value
        return dx1 == -dx2 and dy1 == -dy2


@dataclass(frozen=True)
class Position:
    """Juste une case (x, y) sur la grille."""
    x: int
    y: int

    def move(self, direction: Direction) -> "Position":
        # comme Position est "frozen" on peut pas la modifier,
        # donc on en crée une nouvelle décalée
        dx, dy = direction.value
        return Position(self.x + dx, self.y + dy)


@dataclass
class Snake:
    """
    Le serpent = une liste de cases. La première case (body[0]) c'est
    la tête, la dernière c'est le bout de la queue.
    """
    body: list[Position]
    direction: Direction = Direction.RIGHT

    @property
    def head(self) -> Position:
        return self.body[0]

    def change_direction(self, new_direction: Direction) -> None:
        # on ignore le changement si c'est l'opposé direct de la
        # direction actuelle (règle classique du snake)
        if not new_direction.is_opposite(self.direction):
            self.direction = new_direction

    def next_head_position(self) -> Position:
        # juste pour calculer où serait la tête sans bouger le serpent
        # pour de vrai (sert à check les collisions avant de bouger)
        return self.head.move(self.direction)

    def move_to(self, new_head: Position, grow: bool) -> None:
        # on ajoute la nouvelle tête devant
        self.body.insert(0, new_head)
        # et si le serpent ne grandit pas, on enlève la queue
        # (sinon il s'allongerait à chaque mouvement)
        if not grow:
            self.body.pop()

    def occupies(self, position: Position) -> bool:
        return position in self.body


@dataclass
class Food:
    """La pomme/nourriture, juste une position sur la grille."""
    position: Position

    @staticmethod
    def spawn_random(grid_width: int, grid_height: int, forbidden: list[Position]) -> "Food":
        # on tire une position random tant qu'elle tombe pas sur
        # le serpent
        while True:
            candidate = Position(
                random.randint(0, grid_width - 1),
                random.randint(0, grid_height - 1),
            )
            if candidate not in forbidden:
                return Food(candidate)


@dataclass
class GameState:
    """Regroupe tout l'état du jeu à un instant donné (serpent, food, score...)."""
    snake: Snake
    food: Food
    grid_width: int
    grid_height: int
    score: int = 0
    is_game_over: bool = False
