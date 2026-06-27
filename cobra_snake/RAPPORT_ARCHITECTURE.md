# Rapport d'architecture — Snake en Clean Architecture

**Auteur : NICOLAS Karl Benly**

## 1. Objectif

Ce mini-projet implémente le jeu **Snake** en Python avec **pygame**, en
respectant les principes de la **Clean Architecture** (Robert C. Martin).
L'objectif est d'obtenir un code où la logique du jeu est totalement
indépendante du moteur graphique, ce qui la rend testable, réutilisable
et facile à faire évoluer.

## 2. Principe général de la Clean Architecture

La Clean Architecture organise le code en couches concentriques. La règle
fondamentale est la **règle de dépendance** : une couche interne ne doit
**jamais** dépendre d'une couche externe. Les dépendances ne pointent que
vers l'intérieur.

```
┌─────────────────────────────────────────────┐
│  Infrastructure (pygame)                     │
│  ┌─────────────────────────────────────────┐ │
│  │  Presentation (game loop)                │ │
│  │  ┌─────────────────────────────────────┐ │ │
│  │  │  Application (use cases, ports)      │ │ │
│  │  │  ┌─────────────────────────────────┐ │ │ │
│  │  │  │  Domain (entités, règles)        │ │ │ │
│  │  │  └─────────────────────────────────┘ │ │ │
│  │  └─────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## 3. Structure du projet

```
cobra_snake/
├── main.py                          # Composition root
└── snake/
    ├── domain/
    │   ├── entities.py              # Position, Snake, Food, GameState, Direction
    │   └── rules.py                 # Règles pures : collisions, limites
    ├── application/
    │   ├── ports.py                 # Interfaces (InputPort, RendererPort, ClockPort)
    │   └── use_cases.py             # StartGameUseCase, UpdateGameUseCase
    ├── infrastructure/
    │   └── pygame_adapter.py        # Implémentation concrète avec pygame
    └── presentation/
        └── game_loop.py             # Boucle de jeu, orchestration
```

## 4. Détail de chaque couche

### 4.1 Domain (le cœur)

Contient les entités (`Position`, `Snake`, `Food`, `GameState`, `Direction`)
et les règles métier pures (`is_out_of_bounds`, `is_self_collision`).

**Caractéristique clé : aucun import de pygame.** On peut tester toute
la logique du jeu (déplacement, collision, croissance du serpent) sans
jamais ouvrir une fenêtre graphique. C'est la couche la plus stable :
elle ne change que si les règles du *jeu lui-même* changent.

### 4.2 Application (les cas d'usage)

Deux responsabilités :

- **`use_cases.py`** : `StartGameUseCase` (initialise une partie) et
  `UpdateGameUseCase` (fait avancer le jeu d'un "tick" en utilisant
  uniquement les entités et règles du Domain).
- **`ports.py`** : définit des interfaces abstraites (`InputPort`,
  `RendererPort`, `ClockPort`) — des contrats que l'Infrastructure devra
  respecter, sans que l'Application sache comment ils seront réalisés.

C'est ici qu'intervient l'**inversion de dépendance** (principe SOLID) :
l'Application décrit *ce dont elle a besoin* (« je veux pouvoir afficher
un état », « je veux pouvoir lire une direction ») sans dépendre de
*comment* cela sera fait. C'est l'Infrastructure qui s'adapte à
l'Application, jamais l'inverse.

### 4.3 Infrastructure (les détails techniques)

`pygame_adapter.py` est la **seule** classe du projet qui importe
pygame. Elle implémente concrètement les ports définis dans
l'Application :

- `PygameInputAdapter` → implémente `InputPort` (lecture clavier)
- `PygameRenderer` → implémente `RendererPort` (dessin à l'écran)
- `PygameClock` → implémente `ClockPort` (cadence du jeu)

Si on voulait remplacer pygame par une interface en ligne de commande,
ou par une interface web, **seul ce fichier serait à réécrire** —
Domain et Application resteraient identiques.

### 4.4 Presentation (l'orchestration)

`game_loop.py` contient `GameLoop`, qui exécute la boucle principale :
lire une entrée, mettre à jour l'état, afficher, recommencer. Cette
classe ne connaît que les *ports* (interfaces), jamais pygame
directement.

`main.py`, à la racine, est la **composition root** : c'est le seul
endroit du programme où on instancie les objets concrets (pygame) et où
on les injecte dans les cas d'usage et la boucle de jeu. C'est le point
de "câblage" de toute l'application.

## 5. Flux d'exécution d'un tick de jeu

1. `GameLoop` demande une direction à `PygameInputAdapter` (via le port
   `InputPort`).
2. `GameLoop` appelle `UpdateGameUseCase.execute(state, direction)`.
3. Le use case délègue aux fonctions pures du Domain
   (`is_out_of_bounds`, `is_self_collision`) pour décider si le serpent
   meurt, grandit, ou avance simplement.
4. Le `GameState` mis à jour est retourné.
5. `GameLoop` transmet ce nouvel état à `PygameRenderer` (via le port
   `RendererPort`) pour l'affichage.

À aucun moment le Domain ou l'Application ne « savent » que pygame
existe.

## 6. Bénéfices concrets de cette architecture

- **Testabilité** : la logique de jeu se teste avec de simples assertions
  Python, sans jamais lancer pygame (voir section 7).
- **Indépendance technologique** : remplacer pygame par autre chose ne
  touche qu'une seule couche.
- **Lisibilité** : chaque fichier a une responsabilité unique et clairement
  identifiable (principe de responsabilité unique).
- **Évolutivité** : ajouter une fonctionnalité (ex. plusieurs niveaux de
  difficulté, un mode multijoueur) se fait en ajoutant des cas d'usage,
  sans toucher à l'affichage ni aux règles déjà en place.

## 7. Preuve de l'indépendance du Domain

Le test suivant illustre qu'on peut faire tourner toute la logique du
jeu sans importer pygame :

```python
from snake.application.use_cases import StartGameUseCase, UpdateGameUseCase
from snake.domain.entities import Direction

start = StartGameUseCase(grid_width=10, grid_height=10)
update = UpdateGameUseCase()

state = start.execute()
state = update.execute(state, Direction.RIGHT)

print(state.snake.head)      # la tête a bien avancé
print(state.is_game_over)    # False : aucune collision
```

Ce script s'exécute correctement sans qu'aucune fenêtre graphique ne
soit ouverte, ce qui démontre que Domain et Application sont
complètement découplés de pygame.

## 8. Comment lancer le jeu

```bash
py -m pip install pygame
py main.py
```

**Contrôles** : flèches directionnelles ou Z/Q/S/D (WASD), Échap pour quitter.
