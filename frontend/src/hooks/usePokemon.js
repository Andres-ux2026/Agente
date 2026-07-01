import { useState, useEffect, useMemo, useCallback } from 'react';

export function usePokemon() {
  const [pokemon, setPokemon] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTypes, setSelectedTypes] = useState([]);

  useEffect(() => {
    let cancelled = false;

    const fetchPokemon = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await fetch('/api/pokemon');
        if (!response.ok) {
          throw new Error(`Error HTTP ${response.status}: ${response.statusText}`);
        }
        const data = await response.json();
        if (!cancelled) {
          setPokemon(data.results);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchPokemon();

    return () => {
      cancelled = true;
    };
  }, []);

  const allTypes = useMemo(() => {
    const typeSet = new Set();
    pokemon.forEach((p) => {
      p.types.forEach((t) => typeSet.add(t.name));
    });
    return Array.from(typeSet).sort();
  }, [pokemon]);

  const filteredPokemon = useMemo(() => {
    return pokemon.filter((p) => {
      const matchesSearch = p.name
        .toLowerCase()
        .includes(searchQuery.toLowerCase());
      const matchesType =
        selectedTypes.length === 0 ||
        p.types.some((t) => selectedTypes.includes(t.name));
      return matchesSearch && matchesType;
    });
  }, [pokemon, searchQuery, selectedTypes]);

  const toggleType = useCallback((type) => {
    setSelectedTypes((prev) =>
      prev.includes(type)
        ? prev.filter((t) => t !== type)
        : [...prev, type]
    );
  }, []);

  const clearFilters = useCallback(() => {
    setSearchQuery('');
    setSelectedTypes([]);
  }, []);

  return {
    pokemon: filteredPokemon,
    allTypes,
    loading,
    error,
    searchQuery,
    setSearchQuery,
    selectedTypes,
    toggleType,
    clearFilters,
  };
}
