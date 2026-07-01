from __future__ import annotations

from pydantic import BaseModel


class TypeInfo(BaseModel):
    name: str
    color: str


class StatInfo(BaseModel):
    name: str
    value: int
    max: int


class Pokemon(BaseModel):
    id: int
    name: str
    types: list[TypeInfo]
    sprite: str
    stats: list[StatInfo]


class PokemonListResponse(BaseModel):
    count: int
    results: list[Pokemon]


class HealthResponse(BaseModel):
    status: str
    pokemon_count: int | None = None
