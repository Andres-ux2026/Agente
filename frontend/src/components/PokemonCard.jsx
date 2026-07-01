
function getStatColor(value) {
  if (value < 50) return 'bg-green-500';
  if (value < 100) return 'bg-yellow-500';
  return 'bg-red-500';
}

function capitalize(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

function formatNumber(n) {
  return `#${String(n).padStart(3, '0')}`;
}

export function PokemonCard({ pokemon }) {
  const { id, name, types, sprite, stats } = pokemon;

  return (
    <article className="bg-white rounded-xl shadow-lg hover:shadow-xl hover:scale-[1.02] transition-all duration-300 p-5 flex flex-col items-center border border-gray-100">
      <img
        src={sprite}
        alt={name}
        className="w-32 h-32 object-contain mb-3 drop-shadow-md"
        loading="lazy"
      />
      <span className="text-sm text-gray-400 font-mono font-medium">
        {formatNumber(id)}
      </span>
      <h2 className="text-lg font-bold text-gray-800 capitalize mt-0.5">
        {name}
      </h2>

      <div className="flex flex-wrap gap-1.5 mt-2 mb-4">
        {types.map((type) => (
          <span
            key={type.name}
            className="px-3 py-0.5 rounded-full text-white text-xs font-semibold tracking-wide shadow-sm"
            style={{ backgroundColor: type.color }}
          >
            {capitalize(type.name)}
          </span>
        ))}
      </div>

      <div className="w-full space-y-1.5">
        {stats.map((stat) => (
          <div key={stat.name} className="flex items-center gap-2">
            <span className="text-[11px] text-gray-500 w-16 uppercase font-medium">
              {stat.name}
            </span>
            <div className="flex-1 bg-gray-100 rounded-full h-2.5 overflow-hidden">
              <div
                className={`h-2.5 rounded-full ${getStatColor(stat.value)} transition-all duration-500`}
                style={{ width: `${(stat.value / stat.max) * 100}%` }}
                role="progressbar"
                aria-valuenow={stat.value}
                aria-valuemin={0}
                aria-valuemax={stat.max}
                aria-label={`${stat.name}: ${stat.value}`}
              />
            </div>
            <span className="text-xs text-gray-500 w-7 text-right tabular-nums font-medium">
              {stat.value}
            </span>
          </div>
        ))}
      </div>
    </article>
  );
}
