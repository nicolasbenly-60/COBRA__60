"""
DOMAIN - les règles du jeu (collisions etc).

Toujours pareil, pas d'import pygame ici. Juste des fonctions simples
qui prennent des infos et renvoient vrai/faux.
"""

from .entities import Position, Snake


def is_out_of_bounds(position: Position, grid_width: int, grid_height: int) -> bool:
    # check si la position sort de la grille (mur)
    return (
        position.x < 0
        or position.x >= grid_width
        or position.y < 0
        or position.y >= grid_height
    )


def is_self_collision(position: Position, snake: Snake) -> bool:
    # on enlève la queue de la vérification : si le serpent ne grandit
    # pas ce tour-ci, la case de la queue va se libérer au moment du
    # déplacement donc c'est pas vraiment une collision
    body_without_tail = snake.body[:-1] if len(snake.body) > 1 else snake.body
    return position in body_without_tail
