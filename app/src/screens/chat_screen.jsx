import { useEffect, useRef, useState } from "react";
import Icon, { Mark } from "../components/icons.jsx";
import { DEFAULT_SERVER, getServerUrl, setServerUrl, streamKibbly } from "../data/ai.js";
import { buildTodayMeals } from "../logic/today_meals.js";

const SUPPORT_EMAIL = "support@kibbly.app";

// Every dog's meals today plus the live feeder state, sent on every question so the one assistant
// can answer about any dog by name, compare them, or answer about the device.
function homeFacts(data) {
  const rows = buildTodayMeals(data.dogs, data.schedules, data.meals, data.home.timezone);
  const facts = rows.map((row) =>
    row.grams_dispensed != null
      ? `${row.dog_name} ${row.local_time} ${row.label}: ${row.status}, ate ${row.grams_eaten} of ${row.grams_dispensed} g.`
      : `${row.dog_name} ${row.local_time} ${row.label}: ${row.status}, ${row.planned_grams} g planned.`,
  );
  data.dogs.forEach((dog) => facts.push(`${dog.name} is a ${dog.breed} and weighs ${dog.current_weight_kg} kg.`));
  const feeder = data.home?.feeder ?? {};
  if (feeder.tank_grams_estimate != null && feeder.tank_capacity_grams) {
    const percent = Math.round((feeder.tank_grams_estimate / feeder.tank_capacity_grams) * 100);
    facts.push(`Food tank: ${percent} percent (${feeder.tank_grams_estimate} of ${feeder.tank_capacity_grams} g).`);
  }
  if (feeder.wifi_status) facts.push(`Feeder status: ${feeder.wifi_status}.`);
  return facts;
}

const SUGGESTIONS = ["My feeder is not working", "What is your return policy?", "How much food is left?"];

function Bubble({ message }) {
  const mine = message.role === "you";
  const dots = !mine && message.pending && !message.text;
  return (
    <li className={mine ? "bubble_row mine" : "bubble_row"}>
      {!mine &&
        (message.error ? (
          <span className="kibbly_mark warn">
            <Icon name="alert" />
          </span>
        ) : (
          <span className="kibbly_mark">
            <Mark />
          </span>
        ))}
      <div className={`bubble_msg ${mine ? "mine" : message.error ? "error" : ""} ${dots ? "typing" : ""}`}>
        {dots ? (
          <>
            <i></i>
            <i></i>
            <i></i>
          </>
        ) : (
          message.text
        )}
      </div>
    </li>
  );
}

export default function ChatScreen({ data }) {
  const [messages, setMessages] = useState([
    { role: "kibbly", text: "Hi, I'm Kibbly. Ask me about your dogs, the food level, setup, or anything about your feeder." },
  ]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [server, setServer] = useState(getServerUrl());
  const listEnd = useRef(null);

  useEffect(() => {
    listEnd.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, pending]);

  const setLast = (patch) =>
    setMessages((current) => {
      const copy = [...current];
      copy[copy.length - 1] = { ...copy[copy.length - 1], ...patch };
      return copy;
    });

  const send = async (text) => {
    const question = (text ?? input).trim();
    if (!question || pending) return;
    setInput("");
    setMessages((current) => [
      ...current,
      { role: "you", text: question },
      { role: "kibbly", text: "", pending: true },
    ]);
    setPending(true);
    try {
      let answer = "";
      await streamKibbly({ dog: null, question, facts: homeFacts(data) }, (piece) => {
        answer += piece;
        setLast({ text: answer, pending: false });
      });
      if (!answer.trim()) setLast({ text: "I don't have an answer for that yet.", pending: false });
    } catch {
      setShowSettings(true);
      setLast({
        error: true,
        pending: false,
        text: `I couldn't reach the Kibbly server at ${getServerUrl()}. On your laptop, start it with "uvicorn kibbly_ai.api.app:app --host 0.0.0.0 --port 8000" and make sure Ollama is running, then set the address below.`,
      });
    } finally {
      setPending(false);
    }
  };

  const saveServer = () => {
    setServerUrl(server.trim() || DEFAULT_SERVER);
    setServer(getServerUrl());
    setShowSettings(false);
  };

  return (
    <div className="chat">
      <header className="page_header">
        <h1 className="chat_title">
          <span className="kibbly_mark">
            <Mark />
          </span>
          Ask Kibbly
        </h1>
        <button
          type="button"
          className="icon_button"
          aria-label="Server settings"
          aria-pressed={showSettings}
          onClick={() => setShowSettings((open) => !open)}
        >
          <Icon name="pencil" />
        </button>
      </header>

      {showSettings && (
        <div className="card server_box">
          <label htmlFor="server">Kibbly server address</label>
          <input id="server" value={server} onChange={(event) => setServer(event.target.value)} inputMode="url" />
          <p className="field_hint">The AI server on your laptop, on the same network. Chat and recognition run there.</p>
          <button type="button" className="button button_small" onClick={saveServer}>
            Save address
          </button>
        </div>
      )}

      <ul className="chat_list">
        {messages.map((message, index) => (
          <Bubble key={index} message={message} />
        ))}
        <li ref={listEnd} />
      </ul>

      {messages.length <= 1 && (
        <div className="suggestions">
          {SUGGESTIONS.map((text) => (
            <button key={text} type="button" className="chip" onClick={() => send(text)}>
              {text}
            </button>
          ))}
        </div>
      )}

      <form
        className="composer"
        onSubmit={(event) => {
          event.preventDefault();
          send();
        }}
      >
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Ask about your dogs or your feeder..."
          aria-label="Ask Kibbly"
          autoComplete="off"
        />
        <button type="submit" className="send" disabled={pending || !input.trim()} aria-label="Send">
          <Icon name="send" />
        </button>
      </form>
      <p className="fine_print">
        Answers come from your dogs' logs and Kibbly's help only; no medical advice. Need a person?{" "}
        <a href={`mailto:${SUPPORT_EMAIL}`}>{SUPPORT_EMAIL}</a>
      </p>
    </div>
  );
}
