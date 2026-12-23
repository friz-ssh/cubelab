"""FastAPI application for CubeLab."""

from collections.abc import Iterable

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from cubecore import (
    Cube,
    InvalidCubeError,
    parse,
    scramble,
    solve_cross,
    solve_f2l,
    validate,
)

from .schemas import (
    ApplyRequest,
    ApplyResponse,
    ScrambleResponse,
    SolveRequest,
    SolveResponse,
    StageSolution,
    StickersRequest,
    ValidateResponse,
)

API_VERSION = "0.1.0"

_CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]


def _apply_moves(cube: Cube, moves: Iterable[str]) -> tuple[Cube, list[str]]:
    """Apply moves in order, returning the final state and the state after each move."""
    frames: list[str] = []
    for move in moves:
        cube = cube.apply_move(move)
        frames.append(cube.stickers)
    return cube, frames


def create_app() -> FastAPI:
    """Build the CubeLab API application."""
    app = FastAPI(title="CubeLab API", version=API_VERSION)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=_CORS_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(InvalidCubeError)
    async def invalid_cube(_request: Request, exc: InvalidCubeError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.get("/health")
    def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok", "version": API_VERSION}

    @app.post("/validate", response_model=ValidateResponse)
    def check_cube(payload: StickersRequest) -> ValidateResponse:
        validate(payload.stickers)
        return ValidateResponse(valid=True)

    @app.post("/apply", response_model=ApplyResponse)
    def apply_algorithm(payload: ApplyRequest) -> ApplyResponse:
        try:
            moves = parse(payload.algorithm)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        if not moves:
            raise HTTPException(status_code=422, detail="Algorithm must contain at least one move")
        cube = Cube.from_string(payload.stickers)
        final, frames = _apply_moves(cube, moves)
        return ApplyResponse(moves=moves, frames=frames, final_stickers=final.stickers)

    @app.post("/solve", response_model=SolveResponse)
    def solve(payload: SolveRequest) -> SolveResponse:
        cube = Cube.from_string(payload.stickers)
        try:
            cross_moves = solve_cross(cube)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        after_cross, cross_frames = _apply_moves(cube, cross_moves)
        cross_stage = StageSolution(
            name="cross",
            moves=cross_moves,
            frames=cross_frames,
            final_stickers=after_cross.stickers,
        )

        f2l_moves = solve_f2l(after_cross)
        final, f2l_frames = _apply_moves(after_cross, f2l_moves)
        f2l_stage = StageSolution(
            name="f2l",
            moves=f2l_moves,
            frames=f2l_frames,
            final_stickers=final.stickers,
        )
        return SolveResponse(
            method=payload.method,
            stages=[cross_stage, f2l_stage],
            final_stickers=final.stickers,
            solved=final.is_solved(),
        )

    @app.get("/scramble", response_model=ScrambleResponse)
    def get_scramble(length: int = Query(default=20, ge=1, le=30)) -> ScrambleResponse:
        moves = scramble(length)
        cube = Cube().apply(" ".join(moves))
        return ScrambleResponse(algorithm=" ".join(moves), stickers=cube.stickers)

    return app


app = create_app()
