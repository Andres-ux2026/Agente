import { TYPE_COLORS } from '../constants/types';

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

export function TypeFilter({ allTypes, selectedTypes, onToggleType }) {
  if (allTypes.length === 0) return null;

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-sm font-semibold text-gray-500 mr-1 select-none">
        Tipos:
      </span>
      {allTypes.map((type) => {
        const isSelected = selectedTypes.includes(type);
        const color = TYPE_COLORS[type] || '#999';

        return (
          <button
            key={type}
            onClick={() => onToggleType(type)}
            className={`
              relative px-3.5 py-1.5 rounded-full text-xs font-semibold tracking-wide
              transition-all duration-200 ease-out
              focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-1 focus-visible:ring-indigo-500
              ${isSelected
                ? 'text-white shadow-md scale-105'
                : 'text-white/80 hover:text-white hover:scale-105'
              }
            `}
            style={{ backgroundColor: color }}
            aria-pressed={isSelected}
            aria-label={`Filtrar por tipo ${type}${isSelected ? ' (activo)' : ''}`}
          >
            {capitalize(type)}
          </button>
        );
      })}
    </div>
  );
}
