import { usePokemon } from './hooks/usePokemon';
import { SearchBar } from './components/SearchBar';
import { TypeFilter } from './components/TypeFilter';
import { PokemonGrid } from './components/PokemonGrid';

function App() {
  const {
    pokemon,
    allTypes,
    loading,
    error,
    searchQuery,
    setSearchQuery,
    selectedTypes,
    toggleType,
    clearFilters,
  } = usePokemon();

  /* ---------- Loading state ---------- */
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-indigo-100 via-white to-slate-100 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div
            className="w-14 h-14 border-[5px] border-indigo-400 border-t-transparent rounded-full animate-spin"
            role="status"
            aria-label="Cargando"
          />
          <p className="text-gray-500 font-medium text-lg">Cargando Pokémon...</p>
        </div>
      </div>
    );
  }

  /* ---------- Error state ---------- */
  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-indigo-100 via-white to-slate-100 flex items-center justify-center p-4">
        <div className="bg-white border border-red-200 rounded-2xl p-8 max-w-md w-full text-center shadow-xl">
          <div className="w-16 h-16 mx-auto mb-4 bg-red-100 rounded-full flex items-center justify-center">
            <svg className="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
            </svg>
          </div>
          <h2 className="text-xl font-bold text-red-700 mb-2">Error al cargar los datos</h2>
          <p className="text-red-500 text-sm mb-6">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="px-6 py-2.5 bg-red-600 text-white font-medium rounded-xl hover:bg-red-700 transition-colors focus:outline-none focus:ring-2 focus:ring-red-400 focus:ring-offset-2"
          >
            Reintentar
          </button>
        </div>
      </div>
    );
  }

  /* ---------- Main content ---------- */
  const hasActiveFilters = searchQuery.length > 0 || selectedTypes.length > 0;
  const totalCount = pokemon.length;

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-slate-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-10">
        {/* Header */}
        <header className="text-center mb-8">
          <h1 className="text-3xl sm:text-4xl font-extrabold text-gray-800 tracking-tight">
            Pokédex
          </h1>
          <p className="text-gray-400 mt-1 text-sm sm:text-base">
            Los 150 originales
            {hasActiveFilters && (
              <span className="ml-2 text-indigo-500 font-medium">
                &middot; {totalCount} resultado{totalCount !== 1 ? 's' : ''}
              </span>
            )}
          </p>
        </header>

        {/* Controls: Search + Clear */}
        <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between mb-6">
          <SearchBar searchQuery={searchQuery} onSearchChange={setSearchQuery} />

          {hasActiveFilters && (
            <button
              onClick={clearFilters}
              className="text-sm font-semibold text-indigo-500 hover:text-indigo-700 transition-colors px-3 py-1.5 rounded-lg hover:bg-indigo-50 focus:outline-none focus:ring-2 focus:ring-indigo-400"
            >
              Limpiar filtros
            </button>
          )}
        </div>

        {/* Type filter */}
        <div className="mb-8">
          <TypeFilter
            allTypes={allTypes}
            selectedTypes={selectedTypes}
            onToggleType={toggleType}
          />
        </div>

        {/* Grid */}
        <PokemonGrid pokemon={pokemon} />
      </div>
    </div>
  );
}

export default App;
