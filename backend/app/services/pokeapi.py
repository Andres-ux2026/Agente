from __future__ import annotations

import asyncio
import logging
from functools import lru_cache

import httpx

from app.cache import TTLCache
from app.models import Pokemon, StatInfo, TypeInfo

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Type colours (official PokéAPI palette)
# ---------------------------------------------------------------------------
TYPE_COLORS: dict[str, str] = {
    "normal": "#A8A77A",
    "fire": "#EE8130",
    "water": "#6390F0",
    "electric": "#F7D02C",
    "grass": "#7AC74C",
    "ice": "#96D9D6",
    "fighting": "#C22E28",
    "poison": "#A33EA1",
    "ground": "#E2BF65",
    "flying": "#A98FF3",
    "psychic": "#F95587",
    "bug": "#A6B91A",
    "rock": "#B6A136",
    "ghost": "#735797",
    "dragon": "#6F35FC",
    "dark": "#705746",
    "steel": "#B7B7CE",
    "fairy": "#D685AD",
}

# ---------------------------------------------------------------------------
# Client & Cache
# ---------------------------------------------------------------------------
POKEAPI_BASE_URL = "https://pokeapi.co/api/v2"

_cache: TTLCache[list[Pokemon]] = TTLCache(ttl_seconds=3600)

# Shared httpx client (connection-pooled, reused across requests)
_client: httpx.AsyncClient | None = None


def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(base_url=POKEAPI_BASE_URL, timeout=15.0)
    return _client


# ---------------------------------------------------------------------------
# Stat name mapping (PokéAPI → human-readable)
# ---------------------------------------------------------------------------
_STAT_MAP: dict[str, str] = {
    "hp": "HP",
    "attack": "Attack",
    "defense": "Defense",
    "special-attack": "Sp. Attack",
    "special-defense": "Sp. Defense",
    "speed": "Speed",
}


def _map_stat_name(raw: str) -> str:
    return _STAT_MAP.get(raw, raw.replace("-", " ").title())


# ---------------------------------------------------------------------------
# Single Pokémon detail fetcher
# ---------------------------------------------------------------------------
async def _fetch_pokemon_detail(client: httpx.AsyncClient, pokemon_id: int) -> Pokemon | None:
    """Fetch a single Pokémon's detail from PokéAPI and return a validated model."""
    try:
        resp = await client.get(f"/pokemon/{pokemon_id}")
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPStatusError as exc:
        logger.warning("HTTP error for pokemon/%d: %s", pokemon_id, exc)
        return None
    except httpx.RequestError as exc:
        logger.warning("Request error for pokemon/%d: %s", pokemon_id, exc)
        return None

    # Types
    types: list[TypeInfo] = [
        TypeInfo(
            name=t["type"]["name"],
            color=TYPE_COLORS.get(t["type"]["name"], "#999999"),
        )
        for t in data.get("types", [])
    ]

    # Stats
    stats: list[StatInfo] = [
        StatInfo(
            name=_map_stat_name(s["stat"]["name"]),
            value=s["base_stat"],
            max=255,
        )
        for s in data.get("stats", [])
    ]

    # Sprite (prefer official artwork, fallback to front-default)
    sprites = data.get("sprites", {}) or {}
    sprite: str = ""
    other = sprites.get("other") or {}
    official = (other.get("official-artwork") or {}).get("front_default")
    if official:
        sprite = official
    else:
        sprite = sprites.get("front_default", "")

    return Pokemon(
        id=data["id"],
        name=data["name"],
        types=types,
        sprite=sprite,
        stats=stats,
    )


# ---------------------------------------------------------------------------
# Public API: fetch all 151 (1-151, i.e. first 150 + Mew)
# ---------------------------------------------------------------------------
async def fetch_all_pokemon() -> list[Pokemon]:
    """Return the list of the first 150 Pokémon, using cache if available.

    The public PokéAPI offset for Gen I is 0‑149 (150 Pokémon: Bulbasaur → Mewtwo).
    """
    # 1. Check cache
    cached: list[Pokemon] | None = _cache.get("all")
    if cached is not None:
        logger.info("Returning %d Pokémon from cache", len(cached))
        return cached

    logger.info("Cache miss — fetching Pokémon list from PokéAPI…")

    client = _get_client()

    try:
        # Step 1: get the list of 150 Pokémon
        list_resp = await client.get("/pokemon", params={"limit": 150, "offset": 0})
        list_resp.raise_for_status()
        list_data = list_resp.json()
    except httpx.HTTPStatusError as exc:
        logger.error("Failed to fetch Pokémon list: %s", exc)
        raise
    except httpx.RequestError as exc:
        logger.error("Network error fetching Pokémon list: %s", exc)
        raise

    # Step 2: fetch details in parallel
    ids: list[int] = [item["url"].rstrip("/").split("/")[-1] for item in list_data["results"]]

    tasks = [_fetch_pokemon_detail(client, int(pid)) for pid in ids]
    results: list[Pokemon | None] = await asyncio.gather(*tasks)

    # Filter out None (failed fetches) and sort by id
    pokemon_list: list[Pokemon] = sorted(
        [p for p in results if p is not None],
        key=lambda p: p.id,
    )

    # 3. Populate cache
    _cache.set("all", pokemon_list)
    logger.info("Fetched and cached %d Pokémon", len(pokemon_list))

    return pokemon_list


# ---------------------------------------------------------------------------
# Shutdown hook: close the shared httpx client
# ---------------------------------------------------------------------------
async def shutdown_client() -> None:
    global _client
    if _client is not None:
        await _client.aclose()
        _client = None
