"""CFOP F2L: case recognition, algorithm database, and pair solvers.

The four F2L slots are named after their two side faces. Each slot's faces are
ordered so that rotating the cube with ``y`` cycles the slots in a fixed order;
that lets one canonical FR database serve every slot.

A canonical case ignores U-layer rotation: the target corner (or edge, when
the corner is already in its slot) is turned into a fixed reference position
with U moves during recognition. The database algorithms are built from safe
macro sequences (U turns, ``R U^k R'``, and ``F' U^k F``), so every algorithm
preserves both the D cross and all other F2L slots.
"""

from collections import deque
from dataclasses import dataclass
from typing import Literal

from .cube import Cube
from .facelets import FACES, INDEX, NORMAL, SLOTS, Vec
from .validation import validate

F2LSlot = Literal["FR", "FL", "BR", "BL"]
F2L_SLOTS: tuple[F2LSlot, ...] = ("FR", "FL", "BR", "BL")

CornerPosition = Literal["U", "slot"]
EdgePosition = Literal["U-A", "U-B", "U--A", "U--B", "slot"]
CaseKey = tuple[CornerPosition, int, EdgePosition, int]

# Ordered face pairs: rotating FR by y^1, y^2, y^3 gives FL, BL, BR.
_SLOT_FACES: dict[F2LSlot, tuple[str, str]] = {
    "FR": ("F", "R"),
    "FL": ("L", "F"),
    "BL": ("B", "L"),
    "BR": ("R", "B"),
}
_SLOT_ROTATION: dict[F2LSlot, int] = {"FR": 0, "FL": 1, "BL": 2, "BR": 3}

# _Y_FACE[k][face] is the face that `face` becomes after y^k.
_Y_FACE: tuple[dict[str, str], ...] = (
    {"U": "U", "D": "D", "F": "F", "R": "R", "B": "B", "L": "L"},
    {"U": "U", "D": "D", "F": "L", "R": "F", "B": "R", "L": "B"},
    {"U": "U", "D": "D", "F": "B", "R": "L", "B": "F", "L": "R"},
    {"U": "U", "D": "D", "F": "R", "R": "B", "B": "L", "L": "F"},
)

_OPPOSITE = {"F": "B", "B": "F", "R": "L", "L": "R", "U": "D", "D": "U"}

# Number of consecutive U quarter turns that produces each normalized setup.
_U_SETUPS: tuple[tuple[str, ...], ...] = ((), ("U",), ("U2",), ("U'",))


def _pos_of(faces: tuple[str, ...]) -> Vec:
    x = sum(NORMAL[face][0] for face in faces)
    y = sum(NORMAL[face][1] for face in faces)
    z = sum(NORMAL[face][2] for face in faces)
    return (x, y, z)


def _faces_at(pos: Vec) -> tuple[str, ...]:
    return tuple(
        face
        for face, normal in NORMAL.items()
        if all(normal[i] == 0 or normal[i] * pos[i] > 0 for i in range(3))
    )


_ALL_POSITIONS: tuple[Vec, ...] = tuple(dict.fromkeys(pos for pos, _ in SLOTS))
_POS_FACES: dict[Vec, tuple[str, ...]] = {pos: _faces_at(pos) for pos in _ALL_POSITIONS}
_CORNER_POSITIONS: tuple[Vec, ...] = tuple(p for p in _ALL_POSITIONS if len(_POS_FACES[p]) == 3)
_EDGE_POSITIONS: tuple[Vec, ...] = tuple(p for p in _ALL_POSITIONS if len(_POS_FACES[p]) == 2)
_U_CORNERS = frozenset(p for p in _CORNER_POSITIONS if p[1] == 1)
_U_EDGES = frozenset(p for p in _EDGE_POSITIONS if p[1] == 1)


@dataclass(frozen=True)
class F2LCase:
    """A canonical F2L case relative to one slot, independent of U rotation."""

    corner_position: CornerPosition
    corner_orientation: int
    edge_position: EdgePosition
    edge_orientation: int

    def __post_init__(self) -> None:
        if self.corner_orientation not in (0, 1, 2):
            raise ValueError("Corner orientation must be 0, 1, or 2")
        if self.edge_orientation not in (0, 1):
            raise ValueError("Edge orientation must be 0 or 1")

    @property
    def is_solved(self) -> bool:
        return (
            self.corner_position == "slot"
            and self.corner_orientation == 0
            and self.edge_position == "slot"
            and self.edge_orientation == 0
        )

    @property
    def name(self) -> str:
        return (
            f"{self.corner_position}{self.corner_orientation}/"
            f"{self.edge_position}{self.edge_orientation}"
        )


def _key(
    corner_position: CornerPosition,
    corner_orientation: int,
    edge_position: EdgePosition,
    edge_orientation: int,
) -> CaseKey:
    return (corner_position, corner_orientation, edge_position, edge_orientation)


# Canonical FR algorithms. Every entry is verified in tests to preserve the
# cross and all other slots while solving the FR pair.
_BASE_ALGORITHMS: dict[CaseKey, tuple[str, ...]] = {
    _key("U", 0, "U--A", 0): ("U", "R", "U2", "R'", "U", "R", "U'", "R'"),
    _key("U", 0, "U--A", 1): ("F'", "U", "F", "U2", "F'", "U'", "F"),
    _key("U", 0, "U--B", 0): ("R", "U'", "R'", "U2", "R", "U", "R'"),
    _key("U", 0, "U--B", 1): (
        "U'",
        "F'",
        "U'",
        "F",
        "R",
        "U",
        "R'",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 0, "U-A", 0): ("R", "U", "R'", "F'", "U", "F", "R", "U", "R'"),
    _key("U", 0, "U-A", 1): ("F'", "U2", "F", "U", "F'", "U'", "F"),
    _key("U", 0, "U-B", 0): ("R", "U2", "R'", "U'", "R", "U", "R'"),
    _key("U", 0, "U-B", 1): (
        "F'",
        "U'",
        "F",
        "R",
        "U'",
        "R'",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 0, "slot", 0): (
        "F'",
        "U2",
        "F",
        "R",
        "U2",
        "R'",
        "U",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 0, "slot", 1): ("F'", "U", "F", "R", "U2", "R'"),
    _key("U", 1, "U--A", 0): ("U'", "R", "U", "R'", "U2", "R", "U'", "R'"),
    _key("U", 1, "U--A", 1): ("U", "F'", "U'", "F", "U'", "F'", "U'", "F"),
    _key("U", 1, "U--B", 0): ("U'", "R", "U2", "R'", "U2", "R", "U'", "R'"),
    _key("U", 1, "U--B", 1): ("F'", "U'", "F"),
    _key("U", 1, "U-A", 0): ("F'", "U", "F", "U2", "R", "U", "R'"),
    _key("U", 1, "U-A", 1): ("U", "F'", "U", "F", "U'", "F'", "U'", "F"),
    _key("U", 1, "U-B", 0): ("U", "R", "U'", "R'"),
    _key("U", 1, "U-B", 1): ("U'", "R", "U2", "R'", "U", "F'", "U'", "F"),
    _key("U", 1, "slot", 0): ("U'", "R", "U'", "R'", "U2", "R", "U'", "R'"),
    _key("U", 1, "slot", 1): ("U2", "R", "U'", "R'", "U'", "F'", "U'", "F"),
    _key("U", 2, "U--A", 0): ("R", "U", "R'"),
    _key("U", 2, "U--A", 1): ("U", "F'", "U2", "F", "U", "F'", "U2", "F"),
    _key("U", 2, "U--B", 0): (
        "R",
        "U",
        "R'",
        "F'",
        "U",
        "F",
        "U",
        "R",
        "U'",
        "R'",
    ),
    _key("U", 2, "U--B", 1): (
        "R",
        "U'",
        "R'",
        "F'",
        "U",
        "F",
        "U",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 2, "U-A", 0): (
        "R",
        "U'",
        "R'",
        "F'",
        "U2",
        "F",
        "R",
        "U'",
        "R'",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 2, "U-A", 1): ("U2", "F'", "U2", "F"),
    _key("U", 2, "U-B", 0): (
        "F'",
        "U",
        "F",
        "U'",
        "R",
        "U2",
        "R'",
        "F'",
        "U'",
        "F",
    ),
    _key("U", 2, "U-B", 1): ("R", "U'", "R'", "U2", "F'", "U'", "F"),
    _key("U", 2, "slot", 0): ("U", "F'", "U", "F", "U", "F'", "U2", "F"),
    _key("U", 2, "slot", 1): ("U2", "F'", "U'", "F", "U", "R", "U'", "R'"),
    _key("slot", 0, "U-A", 0): ("F'", "U2", "F", "U2", "R", "U", "R'"),
    _key("slot", 0, "U-A", 1): ("U", "R", "U", "R'", "U'", "F'", "U'", "F"),
    _key("slot", 0, "slot", 0): (),
    _key("slot", 0, "slot", 1): (
        "F'",
        "U",
        "F",
        "U'",
        "R",
        "U2",
        "R'",
        "U2",
        "R",
        "U'",
        "R'",
    ),
    _key("slot", 1, "U-A", 0): ("U'", "F'", "U2", "F", "R", "U2", "R'"),
    _key("slot", 1, "U-A", 1): ("F'", "U'", "F", "U", "F'", "U'", "F"),
    _key("slot", 1, "slot", 0): (
        "R",
        "U'",
        "R'",
        "U'",
        "R",
        "U",
        "R'",
        "U2",
        "R",
        "U'",
        "R'",
    ),
    _key("slot", 1, "slot", 1): (
        "F'",
        "U",
        "F",
        "R",
        "U'",
        "R'",
        "U2",
        "R",
        "U",
        "R'",
    ),
    _key("slot", 2, "U-A", 0): ("U", "F'", "U", "F", "R", "U", "R'"),
    _key("slot", 2, "U-A", 1): ("R", "U2", "R'", "F'", "U2", "F"),
    _key("slot", 2, "slot", 0): (
        "R",
        "U'",
        "R'",
        "U",
        "R",
        "U2",
        "R'",
        "U",
        "R",
        "U'",
        "R'",
    ),
    _key("slot", 2, "slot", 1): (
        "R",
        "U'",
        "R'",
        "F'",
        "U",
        "F",
        "U2",
        "F'",
        "U'",
        "F",
    ),
}


def _rotate_tokens(tokens: tuple[str, ...], rotation: int) -> tuple[str, ...]:
    if rotation == 0:
        return tokens
    face_map = _Y_FACE[rotation]
    return tuple(face_map[token[0]] + token[1:] for token in tokens)


def _build_algorithms() -> dict[F2LSlot, dict[F2LCase, tuple[str, ...]]]:
    result: dict[F2LSlot, dict[F2LCase, tuple[str, ...]]] = {}
    for slot in F2L_SLOTS:
        rotation = _SLOT_ROTATION[slot]
        result[slot] = {
            F2LCase(key[0], key[1], key[2], key[3]): _rotate_tokens(tokens, rotation)
            for key, tokens in _BASE_ALGORITHMS.items()
        }
    return result


# ALGORITHMS[slot][case] -> normalized move tokens for that slot.
ALGORITHMS: dict[F2LSlot, dict[F2LCase, tuple[str, ...]]] = _build_algorithms()

# Safe extraction macro: moves only the chosen slot plus the U layer to U,
# leaving the cross and every other slot untouched. Conjugated per slot.
_EXTRACTION_BASE = ("R", "U", "R'")
_EXTRACTION: dict[F2LSlot, tuple[str, ...]] = {
    slot: _rotate_tokens(_EXTRACTION_BASE, _SLOT_ROTATION[slot]) for slot in F2L_SLOTS
}


def _slot_faces(slot: F2LSlot) -> tuple[str, str]:
    try:
        return _SLOT_FACES[slot]
    except KeyError:
        raise ValueError(f"Unknown F2L slot: {slot!r}") from None


def _locate_piece(
    cube: Cube, colors: tuple[str, ...], positions: tuple[Vec, ...]
) -> tuple[Vec, dict[str, str]]:
    wanted = set(colors)
    for pos in positions:
        faces = _POS_FACES[pos]
        values = {face: cube.stickers[INDEX[(pos, NORMAL[face])]] for face in faces}
        if set(values.values()) == wanted:
            return pos, values
    raise ValueError(f"Could not find piece with colors {''.join(colors)}")


def _check_centers(cube: Cube) -> None:
    for face in FACES:
        normal = NORMAL[face]
        if cube.stickers[INDEX[(normal, normal)]] != face:
            raise ValueError("The F2L solver needs the centers in their standard place")


def _u_setup(k: int) -> tuple[str, ...]:
    return _U_SETUPS[k]


def _apply_setup(cube: Cube, setup: tuple[str, ...]) -> Cube:
    if not setup:
        return cube
    return cube.apply(" ".join(setup))


def _recognize_with_setup(cube: Cube, slot: F2LSlot) -> tuple[F2LCase, tuple[str, ...]]:
    a_face, b_face = _slot_faces(slot)
    corner_colors = ("D", a_face, b_face)
    edge_colors = (a_face, b_face)
    corner_home = _pos_of(("D", a_face, b_face))
    edge_home = _pos_of((a_face, b_face))

    corner_pos, _ = _locate_piece(cube, corner_colors, _CORNER_POSITIONS)
    edge_pos, _ = _locate_piece(cube, edge_colors, _EDGE_POSITIONS)
    if corner_pos not in _U_CORNERS and corner_pos != corner_home:
        raise ValueError(f"The {slot} corner piece is neither in the U layer nor in its own slot")
    if edge_pos not in _U_EDGES and edge_pos != edge_home:
        raise ValueError(f"The {slot} edge piece is neither in the U layer nor in its own slot")

    setup: tuple[str, ...] = ()
    if corner_pos in _U_CORNERS:
        canonical_corner = _pos_of(("U", a_face, b_face))
        for k in range(4):
            candidate_setup = _u_setup(k)
            candidate = _apply_setup(cube, candidate_setup)
            if _locate_piece(candidate, corner_colors, _CORNER_POSITIONS)[0] == canonical_corner:
                setup = candidate_setup
                break
        else:
            raise RuntimeError("Could not normalize the F2L corner with U turns")
    elif edge_pos in _U_EDGES:
        canonical_edge = _pos_of(("U", a_face))
        for k in range(4):
            candidate_setup = _u_setup(k)
            candidate = _apply_setup(cube, candidate_setup)
            if _locate_piece(candidate, edge_colors, _EDGE_POSITIONS)[0] == canonical_edge:
                setup = candidate_setup
                break
        else:
            raise RuntimeError("Could not normalize the F2L edge with U turns")

    normalized = _apply_setup(cube, setup)
    c_pos, c_values = _locate_piece(normalized, corner_colors, _CORNER_POSITIONS)
    e_pos, e_values = _locate_piece(normalized, edge_colors, _EDGE_POSITIONS)

    d_face = next(face for face, color in c_values.items() if color == "D")
    if c_pos in _U_CORNERS:
        corner_position: CornerPosition = "U"
        if d_face == "U":
            corner_orientation = 0
        elif d_face == a_face:
            corner_orientation = 1
        elif d_face == b_face:
            corner_orientation = 2
        else:
            raise RuntimeError("Unexpected corner twist")
    else:
        corner_position = "slot"
        if d_face == "D":
            corner_orientation = 0
        elif d_face == a_face:
            corner_orientation = 1
        elif d_face == b_face:
            corner_orientation = 2
        else:
            raise RuntimeError("Unexpected corner twist in slot")

    if e_pos in _U_EDGES:
        if e_values["U"] == a_face:
            edge_orientation = 0
        elif e_values["U"] == b_face:
            edge_orientation = 1
        else:
            raise RuntimeError("Unexpected edge orientation in U layer")
        if corner_position == "U":
            if e_pos == _pos_of(("U", a_face)):
                edge_position: EdgePosition = "U-A"
            elif e_pos == _pos_of(("U", b_face)):
                edge_position = "U-B"
            elif e_pos == _pos_of(("U", _OPPOSITE[a_face])):
                edge_position = "U--A"
            elif e_pos == _pos_of(("U", _OPPOSITE[b_face])):
                edge_position = "U--B"
            else:
                raise RuntimeError("Unexpected U-layer edge position")
        else:
            edge_position = "U-A"
    else:
        edge_position = "slot"
        if e_values[a_face] == a_face:
            edge_orientation = 0
        elif e_values[a_face] == b_face:
            edge_orientation = 1
        else:
            raise RuntimeError("Unexpected edge orientation in slot")

    case = F2LCase(corner_position, corner_orientation, edge_position, edge_orientation)
    return case, setup


def recognize_case(cube: Cube, slot: F2LSlot = "FR") -> F2LCase:
    """Recognize the canonical F2L case for `slot`.

    Both the slot's D-corner and middle edge must be in the U layer or in the
    slot itself; otherwise ValueError is raised. Use solve_f2l_pair to handle
    pieces that are stuck in other side slots.
    """
    validate(cube.stickers)
    _check_centers(cube)
    case, _ = _recognize_with_setup(cube, slot)
    return case


def _require_cross_solved(cube: Cube) -> None:
    _check_centers(cube)
    for face in "FRBL":
        down = NORMAL["D"]
        side = NORMAL[face]
        pos = _pos_of(("D", face))
        if cube.stickers[INDEX[(pos, down)]] != "D":
            raise ValueError("F2L solver requires the D cross to be solved")
        if cube.stickers[INDEX[(pos, side)]] != face:
            raise ValueError("F2L solver requires the D cross to be solved")


def _piece_positions(cube: Cube, slot: F2LSlot) -> tuple[Vec, Vec]:
    a_face, b_face = _slot_faces(slot)
    corner_pos, _ = _locate_piece(cube, ("D", a_face, b_face), _CORNER_POSITIONS)
    edge_pos, _ = _locate_piece(cube, (a_face, b_face), _EDGE_POSITIONS)
    return corner_pos, edge_pos


def _in_reachable_positions(cube: Cube, slot: F2LSlot) -> bool:
    a_face, b_face = _slot_faces(slot)
    corner_pos, edge_pos = _piece_positions(cube, slot)
    corner_ok = corner_pos in _U_CORNERS or corner_pos == _pos_of(("D", a_face, b_face))
    edge_ok = edge_pos in _U_EDGES or edge_pos == _pos_of((a_face, b_face))
    return corner_ok and edge_ok


def _wrong_slots_containing(cube: Cube, slot: F2LSlot) -> list[F2LSlot]:
    corner_pos, edge_pos = _piece_positions(cube, slot)
    result: list[F2LSlot] = []
    for other in F2L_SLOTS:
        if other == slot:
            continue
        a_face, b_face = _slot_faces(other)
        if corner_pos == _pos_of(("D", a_face, b_face)) or edge_pos == _pos_of((a_face, b_face)):
            result.append(other)
    return result


def _extract_to_reachable(cube: Cube, slot: F2LSlot) -> tuple[Cube, list[str]]:
    if _in_reachable_positions(cube, slot):
        return cube, []
    queue: deque[tuple[Cube, tuple[str, ...]]] = deque([(cube, ())])
    seen = {cube.stickers}
    while queue:
        current, prefix = queue.popleft()
        for source_slot in _wrong_slots_containing(current, slot):
            macro = _EXTRACTION[source_slot]
            candidate = current.apply(" ".join(macro))
            moves = prefix + macro
            if _in_reachable_positions(candidate, slot):
                return candidate, list(moves)
            if candidate.stickers not in seen:
                seen.add(candidate.stickers)
                queue.append((candidate, moves))
    raise RuntimeError(f"Could not extract the {slot} pieces into the U layer")


def _solve_pair(cube: Cube, slot: F2LSlot) -> list[str]:
    extracted, extraction_moves = _extract_to_reachable(cube, slot)
    case, setup = _recognize_with_setup(extracted, slot)
    algorithm = ALGORITHMS[slot].get(case)
    if algorithm is None:
        raise RuntimeError(f"No algorithm for {slot} case {case.name}")
    return [*extraction_moves, *setup, *algorithm]


def solve_f2l_pair(cube: Cube, slot: F2LSlot = "FR") -> list[str]:
    """Return moves that solve one F2L pair while keeping the D cross solved.

    The target corner and edge may be anywhere in the U layer, in their own
    slot, or stuck in other side slots (they are extracted safely first).
    Other F2L slots are preserved as well.
    """
    validate(cube.stickers)
    _require_cross_solved(cube)
    _slot_faces(slot)
    return _solve_pair(cube, slot)


def solve_f2l(cube: Cube) -> list[str]:
    """Return moves that solve all four F2L pairs, assuming the D cross is solved.

    OLL and PLL are not included; the returned moves end with the cross and
    every F2L slot solved.
    """
    validate(cube.stickers)
    _require_cross_solved(cube)
    solution: list[str] = []
    current = cube
    for slot in F2L_SLOTS:
        moves = _solve_pair(current, slot)
        if moves:
            current = current.apply(" ".join(moves))
            solution.extend(moves)
    return solution


__all__ = [
    "ALGORITHMS",
    "F2L_SLOTS",
    "F2LCase",
    "F2LSlot",
    "recognize_case",
    "solve_f2l",
    "solve_f2l_pair",
]
