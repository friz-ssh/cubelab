import random

import pytest

from cubecore import (
    SOLVED,
    Cube,
    InvalidCubeError,
    invert,
    parse,
    recognize_case,
    solve_cross,
    solve_f2l,
    solve_f2l_pair,
    validate,
)
from cubecore.cross import FACE_MOVES
from cubecore.f2l import ALGORITHMS, F2L_SLOTS, F2LCase
from cubecore.facelets import INDEX, NORMAL, Vec


def _all_cases() -> set[F2LCase]:
    cases: set[F2LCase] = set()
    for corner_orientation in range(3):
        for edge_position in ("U-A", "U-B", "U--A", "U--B"):
            for edge_orientation in range(2):
                cases.add(F2LCase("U", corner_orientation, edge_position, edge_orientation))
        for edge_orientation in range(2):
            cases.add(F2LCase("U", corner_orientation, "slot", edge_orientation))
            cases.add(F2LCase("slot", corner_orientation, "U-A", edge_orientation))
            cases.add(F2LCase("slot", corner_orientation, "slot", edge_orientation))
    return cases


SOLVED_CASE = F2LCase("slot", 0, "slot", 0)


def test_all_cases_are_41_plus_solved() -> None:
    cases = _all_cases()
    assert len(cases) == 42
    assert SOLVED_CASE in cases


def test_database_has_every_case_for_every_slot() -> None:
    assert set(ALGORITHMS) == set(F2L_SLOTS)
    for slot in F2L_SLOTS:
        assert set(ALGORITHMS[slot]) == _all_cases()
        assert ALGORITHMS[slot][SOLVED_CASE] == ()


def test_algorithms_are_normalized_tokens() -> None:
    for slot in F2L_SLOTS:
        for case, tokens in ALGORITHMS[slot].items():
            algorithm = " ".join(tokens)
            assert parse(algorithm) == list(tokens), (slot, case)
            assert all(set(token[:1]) <= set("URFDLB") for token in tokens)


def test_every_algorithm_recognizes_its_case_and_solves() -> None:
    for slot in F2L_SLOTS:
        for case, tokens in ALGORITHMS[slot].items():
            algorithm = " ".join(tokens)
            state = Cube().apply(invert(algorithm)) if tokens else Cube()
            assert recognize_case(state, slot) == case, (slot, case)
            assert state.apply(algorithm).is_solved(), (slot, case)


def test_solved_cube_recognizes_solved_case_in_every_slot() -> None:
    for slot in F2L_SLOTS:
        assert recognize_case(Cube(), slot) == SOLVED_CASE


@pytest.mark.parametrize(
    ("algorithm", "expected"),
    [
        ("R U R'", "U1/U-B0"),
        ("F' U F", "U1/U--B1"),
        ("U R U' R'", "U2/U--A0"),
        ("F' U2 F", "U2/U-A1"),
        ("R U R' U' R U R'", "slot1/U-A0"),
    ],
)
def test_known_fr_case_fixtures(algorithm: str, expected: str) -> None:
    assert recognize_case(Cube().apply(algorithm), "FR").name == expected


def test_u_rotation_does_not_change_the_case() -> None:
    state = Cube().apply("R U R'")
    case = recognize_case(state, "FR")
    for u_move in ("U", "U2", "U'"):
        assert recognize_case(state.apply(u_move), "FR") == case


def test_recognition_rejects_misplaced_piece() -> None:
    scramble = "L L' U' F2 B' B L D B D2 F B' R' D R' R F2 B2 R' D"
    state = Cube().apply(scramble)
    state = state.apply(" ".join(solve_cross(state)))
    with pytest.raises(ValueError, match="corner piece"):
        recognize_case(state, "FR")


def _pos(faces: tuple[str, ...]) -> Vec:
    return (
        sum(NORMAL[face][0] for face in faces),
        sum(NORMAL[face][1] for face in faces),
        sum(NORMAL[face][2] for face in faces),
    )


_SLOT_FACES = {
    "FR": ("F", "R"),
    "FL": ("F", "L"),
    "BR": ("B", "R"),
    "BL": ("B", "L"),
}


def _cross_solved(cube: Cube) -> bool:
    down = NORMAL["D"]
    for face in "FRBL":
        side = NORMAL[face]
        pos = (down[0] + side[0], down[1] + side[1], down[2] + side[2])
        if cube.stickers[INDEX[(pos, down)]] != "D":
            return False
        if cube.stickers[INDEX[(pos, side)]] != face:
            return False
    return True


def _pair_solved(cube: Cube, slot: str) -> bool:
    face_a, face_b = _SLOT_FACES[slot]
    corner_pos = _pos(("D", face_a, face_b))
    if any(
        cube.stickers[INDEX[(corner_pos, NORMAL[face])]] != face for face in ("D", face_a, face_b)
    ):
        return False
    edge_pos = _pos((face_a, face_b))
    return all(cube.stickers[INDEX[(edge_pos, NORMAL[face])]] == face for face in (face_a, face_b))


def _random_scramble(rng: random.Random, length: int = 25) -> str:
    return " ".join(rng.choice(FACE_MOVES) for _ in range(length))


def _cross_solved_random(rng: random.Random) -> Cube:
    cube = Cube().apply(_random_scramble(rng))
    return cube.apply(" ".join(solve_cross(cube)))


def test_solve_pair_on_solved_cube_needs_no_moves() -> None:
    for slot in F2L_SLOTS:
        assert solve_f2l_pair(Cube(), slot) == []


def test_solve_pair_fixture_known_case() -> None:
    cube = Cube().apply("R U R'")  # FR pair extracted to U, cross untouched
    assert _cross_solved(cube)
    moves = solve_f2l_pair(cube, "FR")
    assert moves
    result = cube.apply(" ".join(moves))
    assert _cross_solved(result)
    assert _pair_solved(result, "FR")


def test_solve_pair_extracts_pieces_from_another_slot() -> None:
    scramble = "L L' U' F2 B' B L D B D2 F B' R' D R' R F2 B2 R' D"
    cube = Cube().apply(scramble)
    cube = cube.apply(" ".join(solve_cross(cube)))
    with pytest.raises(ValueError, match="corner piece"):
        recognize_case(cube, "FR")
    moves = solve_f2l_pair(cube, "FR")
    result = cube.apply(" ".join(moves))
    assert _cross_solved(result)
    assert _pair_solved(result, "FR")


def test_solve_pair_preserves_cross_and_solved_slots_on_random_scrambles() -> None:
    rng = random.Random(11)
    for index in range(80):
        cube = _cross_solved_random(rng)
        slot = F2L_SLOTS[index % len(F2L_SLOTS)]
        before = {other: _pair_solved(cube, other) for other in F2L_SLOTS}
        moves = solve_f2l_pair(cube, slot)
        if moves:
            assert parse(" ".join(moves)) == moves
        result = cube.apply(" ".join(moves))
        validate(result.stickers)
        assert _cross_solved(result)
        assert _pair_solved(result, slot)
        for other in F2L_SLOTS:
            if other != slot and before[other]:
                assert _pair_solved(result, other)


def test_solve_f2l_solves_cross_and_all_pairs_on_random_scrambles() -> None:
    rng = random.Random(12)
    for _ in range(30):
        cube = _cross_solved_random(rng)
        moves = solve_f2l(cube)
        result = cube.apply(" ".join(moves))
        validate(result.stickers)
        assert _cross_solved(result)
        for slot in F2L_SLOTS:
            assert _pair_solved(result, slot)


def test_solve_f2l_on_solved_cube_needs_no_moves() -> None:
    assert solve_f2l(Cube()) == []


def test_solve_pair_requires_solved_cross() -> None:
    with pytest.raises(ValueError, match="cross"):
        solve_f2l_pair(Cube().apply("R"), "FR")


def test_solve_f2l_rejects_rotated_centers() -> None:
    with pytest.raises(ValueError, match="centers"):
        solve_f2l(Cube().apply("x"))


def test_solve_pair_rejects_invalid_cube() -> None:
    stickers = list(SOLVED)
    stickers[7], stickers[19] = stickers[19], stickers[7]
    with pytest.raises(InvalidCubeError):
        solve_f2l_pair(Cube("".join(stickers)), "FR")
