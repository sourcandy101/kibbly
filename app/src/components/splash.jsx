import { DogFigure } from "./dog_figure.jsx";
import { Mark } from "./icons.jsx";

// Shown while the app loads, then fades out (app.jsx decides when).
export default function Splash({ leaving }) {
  return (
    <div className={leaving ? "splash splash_leaving" : "splash"} role="status" aria-label="Kibbly is loading">
      <div className="splash_logo">
        <Mark className="splash_mark" />
        <span className="splash_word">kibbly</span>
      </div>
      <div className="splash_track" aria-hidden="true">
        <span className="parade_ground" />
        <span className="splash_walker">
          <DogFigure color="butter" trot wag />
        </span>
        <span className="splash_walker splash_walker_second">
          <DogFigure color="blue" trot wag />
        </span>
      </div>
      <p className="splash_text">
        Getting your dogs' day ready
        <span className="splash_dots" aria-hidden="true">
          <span>.</span>
          <span>.</span>
          <span>.</span>
        </span>
      </p>
    </div>
  );
}
