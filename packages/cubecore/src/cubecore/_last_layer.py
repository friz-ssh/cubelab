"""Shared geometry and helpers for the last-layer (OLL and PLL) solvers.

The U layer has eight movable pieces (four corners and four edges) with 20
sticker slots. A last-layer state is valid when every slot outside those 20
is already solved, which means the D cross and all four F2L slots are done.
"""

from collections.abc import Iterable

from .cube import Cube
from .facelets import FACES, INDEX, NORMAL, SLOTS, SOLVED, Vec
from .moves import MOVES, parse
from .validation import validate

Perm4 = tuple[int, int, int, int]

U_CENTER_INDEX = INDEX[((0, 1, 0), (0, 1, 0))]
U_SLOTS: tuple[int, ...] = tuple(
    index
    for index, (position, _) in enumerate(SLOTS)
    if position[1] == 1 and index != U_CENTER_INDEX
)
U_LOCAL_INDEX: dict[int, int] = {slot: index for index, slot in enumerate(U_SLOTS)}
FIXED_SLOTS: tuple[int, ...] = tuple(
    index for index in range(len(SLOTS)) if index not in U_LOCAL_INDEX
)

# Local indices of the eight non-center stickers on the U face.
SOLVED_U_MASK: tuple[int, ...] = tuple(
    sorted(index for index, slot in enumerate(U_SLOTS) if SLOTS[slot][1] == NORMAL["U"])
)

# U^k for k = 0, 1, 2, 3 (U' is U^3).
U_POWER_TOKENS: tuple[tuple[str, ...], ...] = (
    (),
    ("U",),
    ("U2",),
    ("U'",),
)

# Local sticker mapping for each U^k: old local slot -> new local slot.
U_POWER_PERMS: tuple[tuple[int, ...], ...] = tuple(
    tuple(range(len(U_SLOTS)))
    if not tokens
    else tuple(U_LOCAL_INDEX[MOVES[tokens[0]][slot]] for slot in U_SLOTS)
    for tokens in U_POWER_TOKENS
)

# Group the 20 U-layer sticker slots by cubie position.
_groups: dict[Vec, list[int]] = {}
for _local, _slot in enumerate(U_SLOTS):
    _position, _ = SLOTS[_slot]
    _groups.setdefault(_position, []).append(_local)

CORNER_GROUPS: tuple[tuple[int, ...], ...] = tuple(
    tuple(_groups[position]) for position in sorted(_groups) if len(_groups[position]) == 3
)
EDGE_GROUPS: tuple[tuple[int, ...], ...] = tuple(
    tuple(_groups[position]) for position in sorted(_groups) if len(_groups[position]) == 2
)
_CORNER_HOME_BY_COLORS: dict[frozenset[str], int] = {
    frozenset(SOLVED[U_SLOTS[index]] for index in group): home
    for home, group in enumerate(CORNER_GROUPS)
}
_EDGE_HOME_BY_COLORS: dict[frozenset[str], int] = {
    frozenset(SOLVED[U_SLOTS[index]] for index in group): home
    for home, group in enumerate(EDGE_GROUPS)
}


def _perm4(values: list[int]) -> Perm4:
    if len(values) != 4:
        raise RuntimeError(f"Expected four U-layer cubies, got {len(values)}")
    return (values[0], values[1], values[2], values[3])


def u_sticker_mask(cube: Cube) -> tuple[int, ...]:
    """Return the sorted local slots that currently show the U color."""
    mask = tuple(index for index, slot in enumerate(U_SLOTS) if cube.stickers[slot] == "U")
    if len(mask) != 8:
        raise ValueError("Could not find all eight U-color stickers in the U layer")
    return mask


def map_mask(mask: tuple[int, ...], mapping: tuple[int, ...]) -> tuple[int, ...]:
    """Move a U-sticker mask through a local sticker permutation."""
    return tuple(sorted(mapping[index] for index in mask))


def algorithm_u_mapping(algorithm: str) -> tuple[int, ...]:
    """Return the local U-layer sticker mapping produced by `algorithm`."""
    permutation = tuple(range(len(SLOTS)))
    for token in parse(algorithm):
        move = MOVES[token]
        permutation = tuple(move[index] for index in permutation)
    try:
        return tuple(U_LOCAL_INDEX[permutation[slot]] for slot in U_SLOTS)
    except KeyError as exc:
        raise ValueError(f"Algorithm moves stickers outside the U layer: {algorithm}") from exc


def simplify_tokens(tokens: Iterable[str]) -> tuple[str, ...]:
    """Merge and cancel adjacent turns of the same move base."""
    turns = {"": 1, "2": 2, "'": 3}
    suffixes = {1: "", 2: "2", 3: "'"}
    stack: list[tuple[str, int]] = []
    for token in tokens:
        if not token:
            raise ValueError("Empty move token")
        base = token[0]
        suffix = token[1:]
        if suffix not in turns:
            raise ValueError(f"Unsupported move token: {token!r}")
        stack.append((base, turns[suffix]))
        while len(stack) >= 2 and stack[-1][0] == stack[-2][0]:
            base, last = stack.pop()
            _, first = stack.pop()
            total = (first + last) % 4
            if total:
                stack.append((base, total))
    return tuple(base + suffixes[amount] for base, amount in stack)


def require_f2l_solved(cube: Cube, solver: str) -> None:
    """Validate `cube` and require centers plus the cross and all F2L slots."""
    validate(cube.stickers)
    for face in FACES:
        normal = NORMAL[face]
        if cube.stickers[INDEX[(normal, normal)]] != face:
            raise ValueError(f"The {solver} solver needs the centers in their standard place")
    for slot in FIXED_SLOTS:
        if cube.stickers[slot] != SOLVED[slot]:
            raise ValueError(
                f"The {solver} solver requires the cross and all F2L slots to be solved"
            )


def require_oll_solved(cube: Cube, solver: str) -> None:
    """Require every last-layer sticker to be oriented on the U face."""
    if u_sticker_mask(cube) != SOLVED_U_MASK:
        raise ValueError(f"The {solver} solver requires OLL to be solved")


def u_layer_permutations(cube: Cube) -> tuple[Perm4, Perm4]:
    """Return corner and edge permutations as ``perm[home] = current``.

    Piece identities are derived from their color sets, so this works for
    oriented last-layer states (and for any legal state with F2L solved).
    """
    corner_perm = [0] * 4
    edge_perm = [0] * 4
    for current, group in enumerate(CORNER_GROUPS):
        colors = frozenset(cube.stickers[U_SLOTS[index]] for index in group)
        home = _CORNER_HOME_BY_COLORS.get(colors)
        if home is None:
            raise ValueError("Could not identify a U-layer corner piece")
        corner_perm[home] = current
    for current, group in enumerate(EDGE_GROUPS):
        colors = frozenset(cube.stickers[U_SLOTS[index]] for index in group)
        home = _EDGE_HOME_BY_COLORS.get(colors)
        if home is None:
            raise ValueError("Could not identify a U-layer edge piece")
        edge_perm[home] = current
    return _perm4(corner_perm), _perm4(edge_perm)
