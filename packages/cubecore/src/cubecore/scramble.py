"""Random scramble generation."""

import random

FACE_MOVES: tuple[str, ...] = tuple(
    f"{base}{suffix}" for base in "URFDLB" for suffix in ("", "'", "2")
)


def scramble(length: int = 20, rng: random.Random | None = None) -> list[str]:
    """Return a random face-turn scramble without immediate repeated faces.

    Pass a seeded ``random.Random`` instance for deterministic output in tests.
    """
    if length < 1:
        raise ValueError("Scramble length must be at least 1")
    chooser = rng if rng is not None else random.SystemRandom()
    moves: list[str] = []
    previous = ""
    while len(moves) < length:
        move = chooser.choice(FACE_MOVES)
        if move[0] == previous:
            continue
        moves.append(move)
        previous = move[0]
    return moves
