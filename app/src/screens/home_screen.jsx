import { useState } from "react";
import DogParade from "../components/dog_parade.jsx";
import { DOG_COLORS, DogFigure, dogColors } from "../components/dog_figure.jsx";
import { Mark } from "../components/icons.jsx";
import { resetSampleData } from "../data/store.js";
import { pathTo } from "../logic/routes.js";
import { buildTodayMeals, summarizeToday } from "../logic/today_meals.js";

const LOW_TANK_PERCENT = 20;

// Text for each meal status in schemas/meal.json, plus upcoming and no_report.
const STATUS_TEXT = {
  completed: { badge: "Done", tone: "good" },
  partial: { badge: "Partial", tone: "warn" },
  served_offline: { badge: "Offline", tone: "warn" },
  missed_no_show: { badge: "Skipped", tone: "warn", detail: "did not come" },
  not_served_empty_tank: { badge: "Not served", tone: "bad", detail: "the tank was empty" },
  not_served_jam: { badge: "Not served", tone: "bad", detail: "the feeder was jammed" },
  not_served_power_cut: { badge: "Not served", tone: "bad", detail: "there was a power cut" },
  upcoming: { badge: "Later", tone: "quiet" },
  no_report: { badge: "No report", tone: "warn" },
};

const FEEDER_SHORT = { online: "Online", offline: "Offline", pairing: "Pairing" };

function greeting(email, now) {
  const hour = now.getHours();
  const part = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  const day = now.toLocaleDateString("en-GB", { weekday: "long" });
  const first = email.split(/[@._+\d-]/)[0] || "there";
  return { when: `${day} ${part}`, part, name: first.charAt(0).toUpperCase() + first.slice(1) };
}

function DogCard({ dog, color, rows }) {
  const { planned_grams: planned, eaten_grams: eaten } = summarizeToday(rows);
  const percent = planned ? Math.min(100, (eaten / planned) * 100) : 0;
  const worried = rows.some((row) => ["warn", "bad"].includes(STATUS_TEXT[row.status]?.tone));
  const next = rows.find((row) => row.status === "upcoming");
  const { tint, ear } = DOG_COLORS[color];
  return (
    <article className="dog_today">
      <div className="dog_today_art" style={{ background: tint }}>
        <DogFigure color={color} mood={worried ? "sad" : "happy"} wag={!worried} />
      </div>
      <div className="dog_today_info">
        <div className="dog_today_top">
          <h2>{dog.name}</h2>
          <span className="muted small">
            {dog.breed}, {dog.current_weight_kg} kg
          </span>
        </div>
        <p>
          <span className="number dog_today_grams">{eaten} g</span>{" "}
          <span className="muted">of {planned} g today</span>
        </p>
        <div className="progress" aria-hidden="true">
          <span style={{ width: `${percent}%`, background: ear }} />
        </div>
        <span className="muted small">
          {next ? `Next: ${next.label.toLowerCase()} at ${next.local_time}` : rows.length ? "All meals done today" : "No meals planned"}
        </span>
      </div>
    </article>
  );
}

function MealRow({ row, color }) {
  const text = STATUS_TEXT[row.status] ?? { badge: row.status, tone: "quiet" };
  const detail = text.detail
    ?? (row.grams_dispensed ? `ate ${row.grams_eaten} of ${row.grams_dispensed} g` : `${row.planned_grams} g planned`);
  return (
    <li className="meal_row">
      <time className="meal_time">{row.local_time}</time>
      <span className="meal_dot" style={{ background: DOG_COLORS[color].ear }} aria-hidden="true" />
      <span className="meal_text">
        <b>{row.dog_name}</b>, {row.label.toLowerCase()} <span className="muted">{detail}</span>
      </span>
      <span className={`pill pill_${text.tone}`}>{text.badge}</span>
    </li>
  );
}

export default function HomeScreen({ data, refresh, user, onSignOut }) {
  const [confirmingReset, setConfirmingReset] = useState(false);
  const rows = buildTodayMeals(data.dogs, data.schedules, data.meals, data.home.timezone);
  const colors = dogColors(data.dogs);
  const hello = greeting(user.email, new Date());
  const { wifi_status: wifiStatus, tank_grams_estimate: tankGrams, tank_capacity_grams: tankCapacity } = data.home.feeder;
  const tankPercent = tankGrams === null ? null : Math.round((tankGrams / tankCapacity) * 100);
  const tankLow = tankPercent !== null && tankPercent < LOW_TANK_PERCENT;

  const handleReset = async () => {
    await resetSampleData();
    setConfirmingReset(false);
    await refresh();
  };

  return (
    <div className="today">
      <header className="today_head">
        <div className="today_bar">
          <span className="brand">
            <Mark />
            kibbly
          </span>
          <span className={`feeder feeder_${wifiStatus}`}>
            <span className="feeder_dot" />
            {FEEDER_SHORT[wifiStatus]}
          </span>
        </div>
        <p className="muted today_when">{hello.when}</p>
        <h1>
          Good {hello.part}, {hello.name}
        </h1>
      </header>

      {data.dogs.length === 0 ? (
        <div className="card empty">
          <DogFigure color="butter" mood="excited" wag className="empty_figure" />
          <p>Add your first dog and Kibbly will plan its meals.</p>
          <a className="button button_primary" href={pathTo("dog_new")}>
            Add a dog
          </a>
        </div>
      ) : (
        <>
          <section className="dog_cards" aria-label="Your dogs today">
            {data.dogs.map((dog) => (
              <DogCard key={dog.dog_id} dog={dog} color={colors[dog.dog_id]} rows={rows.filter((row) => row.dog_id === dog.dog_id)} />
            ))}
          </section>

          <div className="today_grid">
            <section className="card" aria-labelledby="meals_title">
              <h2 id="meals_title" className="card_title">
                Today's meals
              </h2>
              {rows.length === 0 ? (
                <div className="empty_inline">
                  <p className="muted">No meals planned yet.</p>
                  <a className="button button_small" href={pathTo("dogs")}>
                    Set meal times
                  </a>
                </div>
              ) : (
                <ul className="meal_list">
                  {rows.map((row) => (
                    <MealRow key={row.key} row={row} color={colors[row.dog_id]} />
                  ))}
                </ul>
              )}
            </section>

            <section className="card tank_card" aria-labelledby="tank_title">
              <h2 id="tank_title" className="card_title">
                Food tank
              </h2>
              {tankPercent === null ? (
                <p className="muted">Not measured yet</p>
              ) : (
                <>
                  <p className="tank_numbers">
                    <span className="number tank_percent">{tankPercent}%</span>
                    <span className="muted">
                      {tankGrams} g left of {tankCapacity} g
                    </span>
                  </p>
                  <div className={tankLow ? "progress progress_tank progress_low" : "progress progress_tank"} aria-hidden="true">
                    <span style={{ width: `${tankPercent}%` }} />
                  </div>
                  <p className={tankLow ? "small tank_low" : "muted small"}>
                    {tankLow ? "Running low: time to refill." : `Kibbly reminds you to refill below ${LOW_TANK_PERCENT}%.`}
                  </p>
                </>
              )}
            </section>
          </div>

          <DogParade dogs={data.dogs} colors={colors} />
        </>
      )}

      <footer className="page_footer">
        <p className="muted small">Preview: your data stays in this browser. Feeder status and meals are sample values.</p>
        {confirmingReset ? (
          <div className="confirm" role="group" aria-label="Confirm reset">
            <p>Replace everything in this preview with the sample dogs?</p>
            <div className="button_row">
              <button type="button" className="button button_danger" onClick={handleReset}>
                Reset
              </button>
              <button type="button" className="button" onClick={() => setConfirmingReset(false)}>
                Keep my data
              </button>
            </div>
          </div>
        ) : (
          <div className="button_row">
            <button type="button" className="link_button" onClick={() => setConfirmingReset(true)}>
              Reset sample data
            </button>
            <button type="button" className="link_button phone_only" onClick={onSignOut}>
              Sign out
            </button>
          </div>
        )}
      </footer>
    </div>
  );
}
