import pytest

from cubecore import Cube, invert, parse, recognize_case
from cubecore.f2l import ALGORITHMS, F2L_SLOTS, F2LCase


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
    from cubecore import solve_cross

    state = state.apply(" ".join(solve_cross(state)))
    with pytest.raises(ValueError, match="corner piece"):
        recognize_case(state, "FR")
