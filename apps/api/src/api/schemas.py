"""Request and response models for the CubeLab API."""

from typing import Literal

from pydantic import BaseModel, Field

STICKER_COUNT = 54


class StickersRequest(BaseModel):
    """A complete 54-sticker cube state."""

    stickers: str = Field(min_length=STICKER_COUNT, max_length=STICKER_COUNT)


class ValidateResponse(BaseModel):
    valid: bool


class ApplyRequest(StickersRequest):
    algorithm: str = Field(min_length=1)


class ApplyResponse(BaseModel):
    moves: list[str]
    frames: list[str]
    final_stickers: str


class SolveRequest(StickersRequest):
    method: Literal["cfop"] = "cfop"


class StageSolution(BaseModel):
    name: str
    moves: list[str]
    frames: list[str]
    final_stickers: str


class SolveResponse(BaseModel):
    method: str
    stages: list[StageSolution]
    final_stickers: str
    solved: bool


class ScrambleResponse(BaseModel):
    algorithm: str
    stickers: str
