import random

import pytest

from cubecore import (
    SOLVED,
    Cube,
    InvalidCubeError,
    invert,
    parse,
    recognize_oll,
    recognize_pll,
    solve_cross,
    solve_f2l,
    solve_oll,
    solve_pll,
    validate,
)
from cubecore.cross import FACE_MOVES
from cubecore.pll import ALGORITHMS, PLL_CASES


def test_database_has_22_cases() -> None:
    assert len(PLL_CASES) == 22
    assert len({case.name for case in PLL_CASES}) == 22
    assert len({case.key for case in PLL_CASES}) == 22
    assert PLL_CASES[0].is_solved
    assert sum(case.is_solved for case in PLL_CASES) == 1


def test_database_has_every_case_and_solved_has_no_moves() -> None:
    assert set(ALGORITHMS) == set(PLL_CASES)
    assert ALGORITHMS[PLL_CASES[0]] == ()


def test_algorithms_are_normalized_tokens() -> None:
    for case, tokens in ALGORITHMS.items():
        algorithm = " ".join(tokens)
        assert parse(algorithm) == list(tokens), case


def test_every_algorithm_recognizes_its_case_and_solves() -> None:
    for case in PLL_CASES:
        tokens = ALGORITHMS[case]
        algorithm = " ".join(tokens)
        state = Cube().apply(invert(algorithm)) if tokens else Cube()
        assert recognize_pll(state) == case, case
        assert state.apply(algorithm).is_solved(), case
        solved = state.apply(" ".join(solve_pll(state)))
        assert solved.is_solved(), case


def test_auf_does_not_change_the_case() -> None:
    for case in PLL_CASES:
        tokens = ALGORITHMS[case]
        algorithm = " ".join(tokens)
        inverse = invert(algorithm)
        state = Cube().apply(inverse) if tokens else Cube()
        for u_move in ("U", "U2", "U'"):
            left_auf = state.apply(u_move)
            assert recognize_pll(left_auf) == case, (case, u_move)
            assert left_auf.apply(" ".join(solve_pll(left_auf))).is_solved()

            right_sequence = f"{u_move} {inverse}".strip()
            right_auf = Cube().apply(right_sequence)
            assert recognize_pll(right_auf) == case, (case, u_move)
            assert right_auf.apply(" ".join(solve_pll(right_auf))).is_solved()


def test_solved_and_auf_only_cubes_are_recognition_fixtures() -> None:
    solved_case = PLL_CASES[0]
    assert recognize_pll(Cube()) == solved_case
    assert solve_pll(Cube()) == []
    for u_move in ("U", "U2", "U'"):
        state = Cube().apply(u_move)
        assert recognize_pll(state) == solved_case
        assert state.apply(" ".join(solve_pll(state))).is_solved()


@pytest.mark.parametrize(
    "algorithm",
    [
        "R U R' U' R' F R2 U' R' U' R U R' F'",  # T perm
        "R' F R' B2 R F' R' B2 R2",  # Aa perm
        "R U' R U R U R U' R' U' R2",  # Ua perm
        "M2 U M2 U2 M2 U M2",  # H perm
    ],
)
def test_known_pll_algorithms_produce_non_solved_cases(algorithm: str) -> None:
    state = Cube().apply(invert(algorithm))
    case = recognize_pll(state)
    assert not case.is_solved
    assert state.apply(algorithm).is_solved()
    result = state.apply(" ".join(solve_pll(state)))
    assert result.is_solved()


def _random_scramble(rng: random.Random, length: int = 25) -> str:
    return " ".join(rng.choice(FACE_MOVES) for _ in range(length))


def test_full_cfop_solves_random_scrambles() -> None:
    rng = random.Random(22)
    for _ in range(30):
        cube = Cube().apply(_random_scramble(rng))
        validate(cube.stickers)
        current = cube
        for solver in (solve_cross, solve_f2l):
            moves = solver(current)
            assert parse(" ".join(moves)) == moves
            current = current.apply(" ".join(moves))
        oll_moves = solve_oll(current)
        assert parse(" ".join(oll_moves)) == oll_moves
        oriented = current.apply(" ".join(oll_moves))
        validate(oriented.stickers)
        recognize_oll(oriented)
        pll_moves = solve_pll(oriented)
        assert parse(" ".join(pll_moves)) == pll_moves
        solved = oriented.apply(" ".join(pll_moves))
        validate(solved.stickers)
        assert solved.is_solved()


def test_solve_pll_requires_oll_solved() -> None:
    unoriented = Cube().apply("R U R' U R U2 R'")
    with pytest.raises(ValueError, match="OLL"):
        solve_pll(unoriented)
    with pytest.raises(ValueError, match="OLL"):
        recognize_pll(unoriented)


def test_solve_pll_requires_f2l_solved() -> None:
    with pytest.raises(ValueError, match="cross and all F2L"):
        solve_pll(Cube().apply("R U R'"))
    with pytest.raises(ValueError, match="cross and all F2L"):
        recognize_pll(Cube().apply("R U R'"))


def test_solve_pll_rejects_rotated_centers() -> None:
    with pytest.raises(ValueError, match="centers"):
        solve_pll(Cube().apply("x"))
    with pytest.raises(ValueError, match="centers"):
        recognize_pll(Cube().apply("x"))


def test_solve_pll_rejects_invalid_cube() -> None:
    stickers = list(SOLVED)
    stickers[7], stickers[19] = stickers[19], stickers[7]
    invalid = Cube("".join(stickers))
    with pytest.raises(InvalidCubeError):
        solve_pll(invalid)
    with pytest.raises(InvalidCubeError):
        recognize_pll(invalid)
