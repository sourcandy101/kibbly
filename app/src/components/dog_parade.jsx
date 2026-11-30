import { DogFigure } from "./dog_figure.jsx";

// The owner's dogs trot along a ground line past a bowl. Decoration only (hidden from screen readers);
// it stops for people who ask for reduced motion.
export default function DogParade({ dogs, colors, compact = false }) {
  const walkers = dogs.slice(0, 3);
  if (walkers.length === 0) return null;
  return (
    <div className={compact ? "parade parade_compact" : "parade"} aria-hidden="true">
      <span className="parade_ground" />
      <svg className="parade_bowl" viewBox="0 0 60 26">
        <path d="M2 4h56l-5 16a6 6 0 0 1-6 4H13a6 6 0 0 1-6-4z" fill="#CC2D6E" />
        <ellipse cx="30" cy="4" rx="28" ry="3.5" fill="#B0225C" />
        <circle cx="22" cy="3" r="3" fill="#C98446" />
        <circle cx="30" cy="2.4" r="3" fill="#B06E37" />
        <circle cx="37" cy="3" r="3" fill="#C98446" />
      </svg>
      {walkers.map((dog, index) => (
        <span
          key={dog.dog_id}
          className="parade_walker"
          style={{ animationDelay: `${(-index * 20) / walkers.length}s` }}
        >
          <DogFigure color={colors[dog.dog_id]} trot wag />
        </span>
      ))}
    </div>
  );
}
