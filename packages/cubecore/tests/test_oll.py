import random

import pytest

from cubecore import (
    SOLVED,
    Cube,
    InvalidCubeError,
    invert,
    parse,
    recognize_oll,
    solve_cross,
    solve_f2l,
    solve_oll,
    solve_pll,
    validate,
)
from cubecore._last_layer import (
    FIXED_SLOTS,
    SOLVED_U_MASK,
    U_POWER_PERMS,
    map_mask,
    u_sticker_mask,
)
from cubecore.cross import FACE_MOVES
from cubecore.oll import ALGORITHMS, OLL_CASES


def _oriented_and_f2l_solved(cube: Cube) -> bool:
    if u_sticker_mask(cube) != SOLVED_U_MASK:
        return False
    return all(cube.stickers[index] == SOLVED[index] for index in FIXED_SLOTS)


def test_database_has_58_canonical_cases() -> None:
    assert len(OLL_CASES) == 58
    assert len({case.name for case in OLL_CASES}) == 58
    assert len({case.mask for case in OLL_CASES}) == 58
    assert OLL_CASES[0].is_solved
    assert sum(case.is_solved for case in OLL_CASES) == 1
    for case in OLL_CASES:
        assert case.mask == min(map_mask(case.mask, mapping) for mapping in U_POWER_PERMS)


def test_database_has_every_case_and_solved_has_no_moves() -> None:
    assert set(ALGORITHMS) == set(OLL_CASES)
    assert ALGORITHMS[OLL_CASES[0]] == ()


def test_algorithms_are_normalized_tokens() -> None:
    for case, tokens in ALGORITHMS.items():
        algorithm = " ".join(tokens)
        assert parse(algorithm) == list(tokens), case
        assert all(set(token[:1]) <= set("URFDLB") for token in tokens), case


def test_every_algorithm_recognizes_its_case_and_orients() -> None:
    for case in OLL_CASES:
        tokens = ALGORITHMS[case]
        algorithm = " ".join(tokens)
        state = Cube().apply(invert(algorithm)) if tokens else Cube()
        assert recognize_oll(state) == case, case
        result = state.apply(algorithm)
        assert _oriented_and_f2l_solved(result), case
        solved = state.apply(" ".join(solve_oll(state)))
        assert _oriented_and_f2l_solved(solved), case


def test_u_rotation_does_not_change_the_case() -> None:
    for case in OLL_CASES:
        tokens = ALGORITHMS[case]
        state = Cube().apply(invert(" ".join(tokens))) if tokens else Cube()
        for u_move in ("U", "U2", "U'"):
            rotated = state.apply(u_move)
            assert recognize_oll(rotated) == case, (case, u_move)
            result = rotated.apply(" ".join(solve_oll(rotated)))
            assert _oriented_and_f2l_solved(result), (case, u_move)


def test_solved_cube_recognition_and_empty_solution() -> None:
    assert recognize_oll(Cube()) == OLL_CASES[0]
    assert solve_oll(Cube()) == []


@pytest.mark.parametrize(
    "algorithm",
    [
        "R U R' U R U2 R'",  # Sune
        "R U2 R' U' R U' R'",  # Anti-Sune
        "F R U R' U' F'",
        "F' L' U' L U F",
    ],
)
def test_known_oll_algorithms_produce_non_solved_cases(algorithm: str) -> None:
    state = Cube().apply(algorithm)
    case = recognize_oll(state)
    assert not case.is_solved
    result = state.apply(" ".join(solve_oll(state)))
    assert _oriented_and_f2l_solved(result)


def _random_scramble(rng: random.Random, length: int = 25) -> str:
    return " ".join(rng.choice(FACE_MOVES) for _ in range(length))


def test_solve_oll_on_random_scrambles() -> None:
    rng = random.Random(21)
    for _ in range(30):
        cube = Cube().apply(_random_scramble(rng))
        cube = cube.apply(" ".join(solve_cross(cube)))
        cube = cube.apply(" ".join(solve_f2l(cube)))
        validate(cube.stickers)
        moves = solve_oll(cube)
        assert parse(" ".join(moves)) == moves
        result = cube.apply(" ".join(moves))
        validate(result.stickers)
        assert _oriented_and_f2l_solved(result)
        solved = result.apply(" ".join(solve_pll(result)))
        assert solved.is_solved()


def test_solve_oll_requires_f2l_solved() -> None:
    with pytest.raises(ValueError, match="cross and all F2L"):
        solve_oll(Cube().apply("R U R'"))
    with pytest.raises(ValueError, match="cross and all F2L"):
        recognize_oll(Cube().apply("R U R'"))


def test_solve_oll_rejects_rotated_centers() -> None:
    with pytest.raises(ValueError, match="centers"):
        solve_oll(Cube().apply("x"))
    with pytest.raises(ValueError, match="centers"):
        recognize_oll(Cube().apply("x"))


def test_solve_oll_rejects_invalid_cube() -> None:
    stickers = list(SOLVED)
    stickers[7], stickers[19] = stickers[19], stickers[7]
    invalid = Cube("".join(stickers))
    with pytest.raises(InvalidCubeError):
        solve_oll(invalid)
    with pytest.raises(InvalidCubeError):
        recognize_oll(invalid)
