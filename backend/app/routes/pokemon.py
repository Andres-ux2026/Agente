from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from app.models import HealthResponse, Pokemon, PokemonListResponse
from app.services.pokeapi import fetch_all_pokemon, shutdown_client

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/api/health", response_model=HealthResponse, tags=["health"])
async def health_check() -> HealthResponse:
    """Basic healthcheck endpoint."""
    try:
        pokemon_list = await fetch_all_pokemon()
        return HealthResponse(status="ok", pokemon_count=len(pokemon_list))
    except Exception:
        return HealthResponse(status="error", pokemon_count=None)


@router.get("/api/pokemon", response_model=PokemonListResponse, tags=["pokemon"])
async def get_all_pokemon() -> PokemonListResponse:
    """Return the first 150 Pokémon with types, stats, and sprites."""
    try:
        pokemon_list: list[Pokemon] = await fetch_all_pokemon()
        return PokemonListResponse(count=len(pokemon_list), results=pokemon_list)
    except Exception as exc:
        logger.exception("Failed to fetch Pokémon list")
        raise HTTPException(
            status_code=502,
            detail="Failed to fetch Pokémon data from upstream API",
        ) from exc


@router.on_event("shutdown")
async def on_shutdown() -> None:
    """Clean up the shared httpx client on shutdown."""
    await shutdown_client()
