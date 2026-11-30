import { useState } from "react";
import DogParade from "../components/dog_parade.jsx";
import { DOG_COLORS, DogFigure, dogColors } from "../components/dog_figure.jsx";
import Icon from "../components/icons.jsx";
import { resetSampleData } from "../data/store.js";
import { pathTo } from "../logic/routes.js";
import { buildTodayMeals, summarizeToday } from "../logic/today_meals.js";

const LOW_TANK_PERCENT = 20;

// Each meal status in schemas/meal.json, plus upcoming and no_report. A normal meal gets no color:
// eaten shows a quiet check, upcoming is dimmed. Only problems get a colored word and an icon.
const STATUS = {
  completed: { state: "done" },
  upcoming: { state: "later" },
  partial: { state: "problem", tone: "warn", label: "Partial" },
  served_offline: { state: "done" },
  missed_no_show: { state: "problem", tone: "warn", label: "Skipped" },
  not_served_empty_tank: { state: "problem", tone: "bad", label: "Tank empty" },
  not_served_jam: { state: "problem", tone: "bad", label: "Jammed" },
  not_served_power_cut: { state: "problem", tone: "bad", label: "Power cut" },
  no_report: { state: "problem", tone: "warn", label: "No report" },
};

const FEEDER_SHORT = { online: "Online", offline: "Offline", pairing: "Pairing" };

function greeting(email, now) {
  const hour = now.getHours();
  const part = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  const date = now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
  const first = email.split(/[@._+\d-]/)[0] || "there";
  return { date, part, name: first.charAt(0).toUpperCase() + first.slice(1) };
}

function DogSummary({ dog, color, rows }) {
  const { planned_grams: planned, eaten_grams: eaten } = summarizeToday(rows);
  const percent = planned ? Math.min(100, (eaten / planned) * 100) : 0;
  const worried = rows.some((row) => STATUS[row.status]?.state === "problem");
  const next = rows.find((row) => row.status === "upcoming");
  const { tint, ear } = DOG_COLORS[color];
  return (
    <article className="dog_summary">
      <div className="dog_summary_art" style={{ background: tint }}>
        <DogFigure color={color} mood={worried ? "sad" : "happy"} wag={!worried} />
      </div>
      <div className="dog_summary_info">
        <h2>{dog.name}</h2>
        <p className="dog_summary_amount">
          <span className="number">{eaten} g</span>
          <span className="muted"> of {planned} g</span>
        </p>
        <div className="progress" aria-hidden="true">
          <span style={{ width: `${percent}%`, background: ear }} />
        </div>
        <p className="muted small dog_summary_next">
          {next ? `${next.label} at ${next.local_time}` : rows.length ? "All meals done today" : "No meals planned"}
        </p>
      </div>
    </article>
  );
}

function MealRow({ row }) {
  const status = STATUS[row.status] ?? { state: "problem", tone: "warn", label: row.status };
  const ate = row.grams_dispensed
    ? row.grams_eaten < row.grams_dispensed
      ? <>{row.grams_eaten} <span className="muted">of {row.grams_dispensed} g</span></>
      : <>{row.grams_eaten} g</>
    : <>{row.planned_grams} g</>;
  return (
    <li className={`meal_row meal_${status.state}`}>
      <time className="meal_time">{row.local_time}</time>
      <span className="meal_what">
        <b>{row.dog_name}</b> <span className="meal_label">{row.label}</span>
      </span>
      <span className="meal_grams">{ate}</span>
      <span className="meal_state">
        {status.state === "done" && <Icon name="check" className="icon meal_check" />}
        {status.state === "done" && <span className="visually_hidden">Eaten</span>}
        {status.state === "later" && <span className="visually_hidden">Later today</span>}
        {status.state === "problem" && (
          <span className={`meal_flag meal_flag_${status.tone}`}>
            <Icon name="alert" />
            {status.label}
          </span>
        )}
      </span>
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
  const tankBar = (
    <div className={tankLow ? "progress progress_tank progress_low" : "progress progress_tank"} aria-hidden="true">
      <span style={{ width: `${tankPercent ?? 0}%` }} />
    </div>
  );

  const handleReset = async () => {
    await resetSampleData();
    setConfirmingReset(false);
    await refresh();
  };

  return (
    <div className="today">
      <header className="today_head">
        <div>
          <h1>
            Good {hello.part}, {hello.name}
          </h1>
          <p className="muted today_date">{hello.date}</p>
        </div>
        <span className={`feeder feeder_${wifiStatus} phone_only`}>
          <span className="feeder_dot" />
          {FEEDER_SHORT[wifiStatus]}
        </span>
      </header>

      {data.dogs.length === 0 ? (
        <div className="empty">
          <DogFigure color="butter" mood="excited" wag className="empty_figure" />
          <p>Add your first dog and Kibbly will plan its meals.</p>
          <a className="button button_primary" href={pathTo("dog_new")}>
            Add a dog
          </a>
        </div>
      ) : (
        <>
          <section className="dog_summaries" aria-label="Your dogs today">
            {data.dogs.map((dog) => (
              <DogSummary key={dog.dog_id} dog={dog} color={colors[dog.dog_id]} rows={rows.filter((row) => row.dog_id === dog.dog_id)} />
            ))}
          </section>

          <div className="today_grid">
            <section className="today_meals" aria-labelledby="meals_title">
              <h2 id="meals_title" className="section_title">
                Meals today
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
                    <MealRow key={row.key} row={row} />
                  ))}
                </ul>
              )}
            </section>

            <section className="tank" aria-label="Food tank">
              {tankPercent === null ? (
                <>
                  <h2 className="section_title">Food tank</h2>
                  <p className="muted">Not measured yet</p>
                </>
              ) : (
                <>
                  <div className="tank_compact phone_only">
                    <h2 className="tank_label">Food tank</h2>
                    {tankBar}
                    <span className="number">{tankPercent}%</span>
                  </div>
                  <div className="tank_full pc_only">
                    <h2 className="section_title">Food tank</h2>
                    <p className="number tank_percent">{tankPercent}%</p>
                    <p className="muted">
                      {tankGrams} g left of {tankCapacity} g
                    </p>
                    {tankBar}
                  </div>
                  <p className={tankLow ? "small tank_note tank_low" : "muted small tank_note"}>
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
