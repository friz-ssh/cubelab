"""Scramble generation tests."""

import random

import pytest

from cubecore import Cube, scramble
from cubecore.moves import parse


def test_default_length() -> None:
    assert len(scramble()) == 20


def test_requested_length() -> None:
    assert len(scramble(12)) == 12


def test_moves_are_valid_notation() -> None:
    moves = scramble(30)
    assert parse(" ".join(moves)) == moves


def test_no_immediate_repeated_face() -> None:
    moves = scramble(30, random.Random(7))
    assert all(left[0] != right[0] for left, right in zip(moves[:-1], moves[1:], strict=True))


def test_seeded_scramble_is_deterministic() -> None:
    assert scramble(10, random.Random(42)) == scramble(10, random.Random(42))


def test_resulting_state_is_valid() -> None:
    cube = Cube().apply(" ".join(scramble(20)))
    assert not cube.is_solved()


def test_rejects_empty_length() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        scramble(0)
