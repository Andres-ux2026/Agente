import { PokemonCard } from './PokemonCard';

export function PokemonGrid({ pokemon }) {
  return (
    <section aria-label="Lista de Pokémon">
      {pokemon.length === 0 ? (
        <div className="text-center py-20 text-gray-400">
          <svg
            className="w-16 h-16 mx-auto mb-4 text-gray-300"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <p className="text-lg font-medium">No se encontraron Pokémon</p>
          <p className="text-sm mt-1">Intenta con otros filtros de búsqueda</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {pokemon.map((p, index) => (
            <div
              key={p.id}
              className="animate-fade-in"
              style={{ animationDelay: `${(index % 16) * 30}ms` }}
            >
              <PokemonCard pokemon={p} />
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
