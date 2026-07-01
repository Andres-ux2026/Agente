# Agente — Pokédex API

API REST con página web para listar los primeros 150 Pokémon, consumiendo datos de la PokéAPI oficial.

## Stack

- **Backend:** Python 3.12 + FastAPI
- **Frontend:** React 19 + Vite + Tailwind CSS 3
- **Fuente de datos:** PokéAPI (https://pokeapi.co/)
- **Tests:** pytest

## Estructura del proyecto

pokedex-api/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, entry-point
│   │   ├── models.py            # Pydantic models
│   │   ├── cache.py             # Caché en memoria con TTL
│   │   ├── routes/pokemon.py    # Endpoints /api/pokemon y /api/health
│   │   └── services/pokeapi.py  # Consumo de PokéAPI con asyncio
│   ├── tests/
│   │   └── test_pokemon.py      # Tests con pytest
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── PokemonCard.jsx   # Tarjeta individual con stats
    │   │   ├── PokemonGrid.jsx   # Grid responsive
    │   │   ├── SearchBar.jsx     # Búsqueda por nombre
    │   │   └── TypeFilter.jsx    # Filtro por tipo
    │   ├── hooks/
    │   │   └── usePokemon.js     # Custom hook con fetch y filtrado
    │   └── App.jsx               # Componente principal
    ├── package.json
    ├── vite.config.js
    └── tailwind.config.js

## Cómo ejecutar

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m app.main
# → http://localhost:8000
# → Swagger: http://localhost:8000/docs
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## API Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | /api/pokemon | Lista los 150 Pokémon con detalles |
| GET | /api/health | Healthcheck del servidor |

## Funcionalidades

- Listado completo de los 150 Pokémon originales
- Cada Pokémon muestra: número, nombre, tipos (con color), sprite oficial, stats (HP, ataque, defensa, velocidad, etc.)
- Búsqueda por nombre en tiempo real (case-insensitive)
- Filtro por tipo con selección múltiple
- Diseño responsive (móvil, tablet, desktop)
- Animaciones fade-in en las tarjetas
- Caché de resultados con TTL de 1 hora
- Documentación interactiva con Swagger UI

## Tests

```bash
cd backend
pytest tests/ -v
```
