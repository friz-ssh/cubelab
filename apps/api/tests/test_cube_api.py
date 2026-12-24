"""API contract tests for cube endpoints."""

from fastapi.testclient import TestClient

from api import create_app
from cubecore import SOLVED, Cube
from cubecore.cross import FACE_MOVES
from cubecore.facelets import INDEX, NORMAL


def _client() -> TestClient:
    return TestClient(create_app())


def _swap(stickers: str, i: int, j: int) -> str:
    s = list(stickers)
    s[i], s[j] = s[j], s[i]
    return "".join(s)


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


# --- /validate ---


def test_validate_accepts_solved_cube() -> None:
    response = _client().post("/validate", json={"stickers": SOLVED})
    assert response.status_code == 200
    assert response.json() == {"valid": True}


def test_validate_rejects_illegal_state() -> None:
    response = _client().post("/validate", json={"stickers": _swap(SOLVED, 7, 19)})
    assert response.status_code == 422
    assert "flip" in response.json()["detail"]


def test_validate_rejects_wrong_length() -> None:
    response = _client().post("/validate", json={"stickers": SOLVED[:-1]})
    assert response.status_code == 422


# --- /apply ---


def test_apply_returns_frame_per_move() -> None:
    payload = {"stickers": SOLVED, "algorithm": "R U R' U'"}
    response = _client().post("/apply", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["moves"] == ["R", "U", "R'", "U'"]
    assert len(body["frames"]) == 4
    assert body["frames"][0] == Cube().apply("R").stickers
    assert body["frames"][-1] == body["final_stickers"]
    assert body["final_stickers"] == Cube().apply("R U R' U'").stickers


def test_apply_normalizes_wide_moves() -> None:
    payload = {"stickers": SOLVED, "algorithm": "Rw2' U"}
    response = _client().post("/apply", json=payload)
    assert response.status_code == 200
    assert response.json()["moves"] == ["r2", "U"]


def test_apply_rejects_invalid_algorithm() -> None:
    payload = {"stickers": SOLVED, "algorithm": "R U Q"}
    response = _client().post("/apply", json=payload)
    assert response.status_code == 422
    assert "Invalid move" in response.json()["detail"]


def test_apply_rejects_blank_algorithm() -> None:
    payload = {"stickers": SOLVED, "algorithm": "   "}
    response = _client().post("/apply", json=payload)
    assert response.status_code == 422
    assert "at least one move" in response.json()["detail"]


# --- /solve ---


def test_solve_solved_cube_needs_no_moves() -> None:
    response = _client().post("/solve", json={"stickers": SOLVED})
    assert response.status_code == 200
    body = response.json()
    assert body["method"] == "cfop"
    assert [stage["name"] for stage in body["stages"]] == ["cross", "f2l", "oll", "pll"]
    for stage in body["stages"]:
        assert stage["moves"] == []
        assert stage["frames"] == []
        assert stage["final_stickers"] == SOLVED
    assert body["solved"] is True


def _f2l_slot_solved(cube: Cube, face_a: str, face_b: str) -> bool:
    down = NORMAL["D"]
    side_a = NORMAL[face_a]
    side_b = NORMAL[face_b]
    corner_pos = (
        down[0] + side_a[0] + side_b[0],
        down[1] + side_a[1] + side_b[1],
        down[2] + side_a[2] + side_b[2],
    )
    for face in ("D", face_a, face_b):
        if cube.stickers[INDEX[(corner_pos, NORMAL[face])]] != face:
            return False
    edge_pos = (
        side_a[0] + side_b[0],
        side_a[1] + side_b[1],
        side_a[2] + side_b[2],
    )
    return all(cube.stickers[INDEX[(edge_pos, NORMAL[face])]] == face for face in (face_a, face_b))


def _oll_solved(cube: Cube) -> bool:
    return all(cube.stickers[i] == "U" for i in range(9))


def test_solve_returns_full_cfop_stages_with_frames() -> None:
    scrambled = Cube().apply("R U F' D2 L R2 B")
    response = _client().post("/solve", json={"stickers": scrambled.stickers})
    assert response.status_code == 200
    body = response.json()
    names = [stage["name"] for stage in body["stages"]]
    assert names == ["cross", "f2l", "oll", "pll"]
    for stage in body["stages"]:
        assert len(stage["frames"]) == len(stage["moves"])
        if stage["frames"]:
            assert stage["frames"][-1] == stage["final_stickers"]
    assert body["final_stickers"] == body["stages"][-1]["final_stickers"]
    assert body["final_stickers"] == SOLVED
    assert body["solved"] is True

    by_name = {stage["name"]: stage for stage in body["stages"]}
    after_cross = Cube.from_string(by_name["cross"]["final_stickers"])
    assert _cross_solved(after_cross)
    after_f2l = Cube.from_string(by_name["f2l"]["final_stickers"])
    for face_a, face_b in (("F", "R"), ("F", "L"), ("B", "R"), ("B", "L")):
        assert _f2l_slot_solved(after_f2l, face_a, face_b)
    after_oll = Cube.from_string(by_name["oll"]["final_stickers"])
    assert _oll_solved(after_oll)
    after_pll = Cube.from_string(by_name["pll"]["final_stickers"])
    assert after_pll.is_solved()


def test_solve_returns_cross_solution_with_frames() -> None:
    scrambled = Cube().apply("R U F' D2 L")
    response = _client().post("/solve", json={"stickers": scrambled.stickers})
    assert response.status_code == 200
    body = response.json()
    stage = body["stages"][0]
    assert len(stage["moves"]) <= 8
    assert len(stage["frames"]) == len(stage["moves"])
    assert stage["frames"][-1] == stage["final_stickers"]
    assert _cross_solved(Cube.from_string(stage["final_stickers"]))


def test_solve_rejects_invalid_state() -> None:
    response = _client().post("/solve", json={"stickers": _swap(SOLVED, 7, 19)})
    assert response.status_code == 422


def test_solve_rejects_unsupported_method() -> None:
    response = _client().post("/solve", json={"stickers": SOLVED, "method": "roux"})
    assert response.status_code == 422


def test_solve_rejects_rotated_centers() -> None:
    rotated = Cube().apply("x")
    response = _client().post("/solve", json={"stickers": rotated.stickers})
    assert response.status_code == 422
    assert "centers" in response.json()["detail"]


# --- /scramble ---


def test_scramble_default_length() -> None:
    response = _client().get("/scramble")
    assert response.status_code == 200
    body = response.json()
    assert len(body["algorithm"].split()) == 20
    assert len(body["stickers"]) == 54


def test_scramble_custom_length_is_valid() -> None:
    response = _client().get("/scramble", params={"length": 5})
    assert response.status_code == 200
    body = response.json()
    moves = body["algorithm"].split()
    assert len(moves) == 5
    assert all(move in FACE_MOVES for move in moves)
    Cube.from_string(body["stickers"])


def test_scramble_rejects_out_of_range_length() -> None:
    assert _client().get("/scramble", params={"length": 0}).status_code == 422
    assert _client().get("/scramble", params={"length": 31}).status_code == 422


# --- CORS ---


def test_cors_allows_web_dev_origin() -> None:
    response = _client().options(
        "/solve",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
