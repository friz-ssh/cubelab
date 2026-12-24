"""FastAPI application for CubeLab."""

from collections.abc import Callable, Iterable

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
    solve_oll,
    solve_pll,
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


def _run_stage(
    cube: Cube, name: str, solver: Callable[[Cube], list[str]]
) -> tuple[StageSolution, Cube]:
    moves = solver(cube)
    final, frames = _apply_moves(cube, moves)
    stage = StageSolution(
        name=name,
        moves=moves,
        frames=frames,
        final_stickers=final.stickers,
    )
    return stage, final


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
            cross_stage, after_cross = _run_stage(cube, "cross", solve_cross)
            f2l_stage, after_f2l = _run_stage(after_cross, "f2l", solve_f2l)
            oll_stage, after_oll = _run_stage(after_f2l, "oll", solve_oll)
            pll_stage, final = _run_stage(after_oll, "pll", solve_pll)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return SolveResponse(
            method=payload.method,
            stages=[cross_stage, f2l_stage, oll_stage, pll_stage],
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
