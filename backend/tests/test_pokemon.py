"""Tests for the Pokedex API backend.

These tests use FastAPI's TestClient and mock the external PokéAPI calls
so they are fast, isolated, and repeatable.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import Pokemon, StatInfo, TypeInfo

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Return a TestClient bound to the FastAPI app (no server needed)."""
    return TestClient(app)


@pytest.fixture(scope="session")
def sample_pokemon_list() -> list[Pokemon]:
    """Return a realistic list of 150 Pokémon models for testing."""
    colors = {
        "grass": "#7AC74C",
        "poison": "#A33EA1",
        "fire": "#EE8130",
        "water": "#6390F0",
        "normal": "#A8A77A",
        "electric": "#F7D02C",
        "ground": "#E2BF65",
        "flying": "#A98FF3",
        "psychic": "#F95587",
        "bug": "#A6B91A",
        "rock": "#B6A136",
        "ice": "#96D9D6",
        "fighting": "#C22E28",
        "ghost": "#735797",
        "dragon": "#6F35FC",
    }

    # Names of the first 150 Pokémon in Pokédex order (Bulbasaur → Mewtwo).
    # The public PokéAPI returns ids 1-150 with limit=150, offset=0.
    names = [
        "bulbasaur", "ivysaur", "venusaur", "charmander", "charmeleon",
        "charizard", "squirtle", "wartortle", "blastoise", "caterpie",
        "metapod", "butterfree", "weedle", "kakuna", "beedrill",
        "pidgey", "pidgeotto", "pidgeot", "rattata", "raticate",
        "spearow", "fearow", "ekans", "arbok", "pikachu",
        "raichu", "sandshrew", "sandslash", "nidoran♀", "nidorina",
        "nidoqueen", "nidoran♂", "nidorino", "nidoking", "clefairy",
        "clefable", "vulpix", "ninetales", "jigglypuff", "wigglytuff",
        "zubat", "golbat", "oddish", "gloom", "vileplume",
        "paras", "parasect", "venonat", "venomoth", "diglett",
        "dugtrio", "meowth", "persian", "psyduck", "golduck",
        "mankey", "primeape", "growlithe", "arcanine", "poliwag",
        "poliwhirl", "poliwrath", "abra", "kadabra", "alakazam",
        "machop", "machoke", "machamp", "bellsprout", "weepinbell",
        "victreebel", "tentacool", "tentacruel", "geodude", "graveler",
        "golem", "ponyta", "rapidash", "slowpoke", "slowbro",
        "magnemite", "magneton", "farfetchd", "doduo", "dodrio",
        "seel", "dewgong", "grimer", "muk", "shellder",
        "cloyster", "gastly", "haunter", "gengar", "onix",
        "drowzee", "hypno", "krabby", "kingler", "voltorb",
        "electrode", "exeggcute", "exeggutor", "cubone", "marowak",
        "hitmonlee", "hitmonchan", "lickitung", "koffing", "weezing",
        "rhyhorn", "rhydon", "chansey", "tangela", "kangaskhan",
        "horsea", "seadra", "goldeen", "seaking", "staryu",
        "starmie", "mr. mime", "scyther", "jynx", "electabuzz",
        "magmar", "pinsir", "tauros", "magikarp", "gyarados",
        "lapras", "ditto", "eevee", "vaporeon", "jolteon",
        "flareon", "porygon", "omanyte", "omastar", "kabuto",
        "kabutops", "aerodactyl", "snorlax", "articuno", "zapdos",
        "moltres", "dratini", "dragonair", "dragonite", "mewtwo",
    ]

    # Assign deterministic types based on index
    type_pool = [
        ["grass", "poison"],
        ["fire"],
        ["water"],
        ["normal"],
        ["electric"],
        ["ground"],
        ["flying"],
        ["psychic"],
        ["bug"],
        ["rock"],
        ["ice"],
        ["fighting"],
        ["ghost"],
        ["dragon"],
    ]

    pokemon_list: list[Pokemon] = []
    for i, name in enumerate(names):
        pid = i + 1
        # Deterministic type assignment
        t_names = type_pool[i % len(type_pool)]
        types = [
            TypeInfo(name=t, color=colors.get(t, "#999999"))
            for t in t_names
        ]

        stats = [
            StatInfo(name="HP", value=45 + (pid % 50), max=255),
            StatInfo(name="Attack", value=49 + (pid % 40), max=255),
            StatInfo(name="Defense", value=49 + (pid % 35), max=255),
            StatInfo(name="Sp. Attack", value=65 + (pid % 30), max=255),
            StatInfo(name="Sp. Defense", value=65 + (pid % 25), max=255),
            StatInfo(name="Speed", value=45 + (pid % 60), max=255),
        ]

        sprite = f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/{pid}.png"

        pokemon_list.append(
            Pokemon(
                id=pid,
                name=name,
                types=types,
                sprite=sprite,
                stats=stats,
            )
        )

    return pokemon_list


# ---------------------------------------------------------------------------
# Tests – Health endpoint
# ---------------------------------------------------------------------------


class TestHealthEndpoint:
    """Tests for GET /api/health."""

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_health_returns_ok_status(self, mock_fetch, client, sample_pokemon_list):
        """GET /api/health should return status 'ok' when PokéAPI is reachable."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["pokemon_count"] == len(sample_pokemon_list)  # 150

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_health_returns_error_on_failure(self, mock_fetch, client):
        """GET /api/health should return status 'error' when fetch raises."""
        mock_fetch.side_effect = Exception("Upstream API unreachable")

        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "error"
        assert data["pokemon_count"] is None


# ---------------------------------------------------------------------------
# Tests – Pokemon list endpoint
# ---------------------------------------------------------------------------


class TestPokemonEndpoint:
    """Tests for GET /api/pokemon."""

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_get_pokemon_returns_200(self, mock_fetch, client, sample_pokemon_list):
        """GET /api/pokemon should return HTTP 200."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")

        assert response.status_code == 200

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_get_pokemon_returns_exactly_150(
        self, mock_fetch, client, sample_pokemon_list
    ):
        """GET /api/pokemon should return exactly 150 Pokémon."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")
        data = response.json()

        assert data["count"] == 150
        assert len(data["results"]) == 150

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_pokemon_structure_is_valid(
        self, mock_fetch, client, sample_pokemon_list
    ):
        """Each Pokémon should have id, name, types, sprite, and stats."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")
        data = response.json()

        for pokemon in data["results"]:
            # Top-level fields
            assert "id" in pokemon, f"Missing 'id' in {pokemon}"
            assert isinstance(pokemon["id"], int), f"'id' should be int in {pokemon}"
            assert pokemon["id"] >= 1, f"'id' should be >= 1, got {pokemon['id']}"

            assert "name" in pokemon, f"Missing 'name' in #{pokemon['id']}"
            assert isinstance(pokemon["name"], str), f"'name' should be str in #{pokemon['id']}"
            assert len(pokemon["name"]) > 0, f"'name' should not be empty in #{pokemon['id']}"

            assert "types" in pokemon, f"Missing 'types' in #{pokemon['id']}"
            assert isinstance(pokemon["types"], list), f"'types' should be list in #{pokemon['id']}"
            assert len(pokemon["types"]) >= 1, f"#{pokemon['id']} must have at least one type"

            assert "sprite" in pokemon, f"Missing 'sprite' in #{pokemon['id']}"
            assert isinstance(pokemon["sprite"], str), f"'sprite' should be str in #{pokemon['id']}"
            assert pokemon["sprite"].startswith("http"), f"'sprite' should be a URL in #{pokemon['id']}"

            assert "stats" in pokemon, f"Missing 'stats' in #{pokemon['id']}"
            assert isinstance(pokemon["stats"], list), f"'stats' should be list in #{pokemon['id']}"
            assert len(pokemon["stats"]) == 6, f"#{pokemon['id']} should have 6 stats, got {len(pokemon['stats'])}"

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_types_have_name_and_color(
        self, mock_fetch, client, sample_pokemon_list
    ):
        """Each type in a Pokémon should have 'name' and 'color' fields."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")
        data = response.json()

        for pokemon in data["results"]:
            for t in pokemon["types"]:
                assert "name" in t, f"Missing 'name' in type of #{pokemon['id']}"
                assert isinstance(t["name"], str), f"'name' should be str in type of #{pokemon['id']}"
                assert len(t["name"]) > 0, f"'name' should not be empty in type of #{pokemon['id']}"

                assert "color" in t, f"Missing 'color' in type of #{pokemon['id']}"
                assert isinstance(t["color"], str), f"'color' should be str in type of #{pokemon['id']}"
                assert t["color"].startswith("#"), f"'color' should be hex in type of #{pokemon['id']}, got {t['color']}"

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_stats_have_name_value_max(
        self, mock_fetch, client, sample_pokemon_list
    ):
        """Each stat should have 'name', 'value', and 'max' fields with correct types."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")
        data = response.json()

        for pokemon in data["results"]:
            for s in pokemon["stats"]:
                assert "name" in s, f"Missing 'name' in stat of #{pokemon['id']}"
                assert isinstance(s["name"], str), f"'name' should be str in stat of #{pokemon['id']}"

                assert "value" in s, f"Missing 'value' in stat of #{pokemon['id']}"
                assert isinstance(s["value"], int), f"'value' should be int in stat of #{pokemon['id']}"

                assert "max" in s, f"Missing 'max' in stat of #{pokemon['id']}"
                assert isinstance(s["max"], int), f"'max' should be int in stat of #{pokemon['id']}"
                assert s["max"] == 255, f"'max' should be 255 in stat of #{pokemon['id']}"

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_pokemon_are_sorted_by_id(
        self, mock_fetch, client, sample_pokemon_list
    ):
        """Pokémon list should be sorted by id in ascending order."""
        mock_fetch.return_value = sample_pokemon_list

        response = client.get("/api/pokemon")
        data = response.json()

        ids = [p["id"] for p in data["results"]]
        assert ids == sorted(ids), "Pokémon should be sorted by id"

    @patch("app.routes.pokemon.fetch_all_pokemon", new_callable=AsyncMock)
    def test_pokemon_endpoint_returns_502_on_failure(
        self, mock_fetch, client
    ):
        """GET /api/pokemon should return 502 when fetch raises."""
        mock_fetch.side_effect = Exception("Upstream API unreachable")

        response = client.get("/api/pokemon")

        assert response.status_code == 502
        data = response.json()
        assert "detail" in data
