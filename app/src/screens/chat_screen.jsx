import { useEffect, useRef, useState } from "react";
import Icon, { Mark } from "../components/icons.jsx";
import { DEFAULT_SERVER, getServerUrl, setServerUrl, streamKibbly } from "../data/ai.js";
import { buildTodayMeals, summarizeToday } from "../logic/today_meals.js";

const SUPPORT_EMAIL = "support@kibbly.app";
const HISTORY_MESSAGES = 4;

// "amira.s@mail.com" -> "Amira", as on the Today screen.
function firstName(email = "") {
  const first = email.split(/[@._+\d-]/)[0];
  return first ? first.charAt(0).toUpperCase() + first.slice(1) : null;
}

function ageMonths(birthMonth) {
  if (!birthMonth) return null;
  const [year, month] = birthMonth.split("-").map(Number);
  const now = new Date();
  return Math.max(0, (now.getFullYear() - year) * 12 + (now.getMonth() + 1 - month));
}

function newConversationId() {
  return globalThis.crypto?.randomUUID?.() ?? `chat-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

// What the server grounds answers on: every dog's profile with today's totals (the server picks the
// ones a question needs and does any math), today's meal lines, and the live feeder state.
function homeContext(data) {
  const rows = buildTodayMeals(data.dogs, data.schedules, data.meals, data.home.timezone);
  const dogs = data.dogs.map((dog) => {
    const today = summarizeToday(rows.filter((row) => row.dog_id === dog.dog_id));
    return {
      name: dog.name,
      sex: dog.sex,
      breed: dog.breed,
      weight_kg: dog.current_weight_kg,
      age_months: ageMonths(dog.birth_month),
      // For meal plans, which the server calculates in code.
      neutered: dog.neutered,
      activity: dog.activity,
      body_condition: dog.body_condition,
      meals_per_day: data.schedules[dog.dog_id]?.meals?.length || null,
      eaten_today_g: today.eaten_grams,
      planned_today_g: today.planned_grams,
    };
  });
  const facts = rows.map((row) =>
    row.grams_dispensed != null
      ? `${row.dog_name} ${row.local_time} ${row.label}: ${row.status}, ate ${row.grams_eaten} of ${row.grams_dispensed} g.`
      : `${row.dog_name} ${row.local_time} ${row.label}: ${row.status}, ${row.planned_grams} g planned.`,
  );
  const feeder = data.home?.feeder ?? {};
  if (feeder.tank_grams_estimate != null && feeder.tank_capacity_grams) {
    const percent = Math.round((feeder.tank_grams_estimate / feeder.tank_capacity_grams) * 100);
    // Worded so the amount left cannot be read as the amount used.
    facts.push(`Food tank: ${feeder.tank_grams_estimate} g of food left, ${percent} percent full (it holds ${feeder.tank_capacity_grams} g).`);
  }
  if (feeder.wifi_status) facts.push(`Feeder status: ${feeder.wifi_status}.`);
  return { dogs, facts };
}

// The last few shown messages, for the server's topic and refund checks (welcome and errors left out).
function recentHistory(messages) {
  return messages
    .slice(1)
    .filter((message) => !message.error && !message.pending && message.text)
    .slice(-HISTORY_MESSAGES)
    .map((message) => ({ role: message.role === "you" ? "user" : "assistant", text: message.text }));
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

export default function ChatScreen({ data, user, variant = "page" }) {
  const name = firstName(user?.email);
  const [messages, setMessages] = useState([
    { role: "kibbly", text: `Hello${name ? ` ${name}` : ""}! 👋 How can Kibbly help you today?` },
  ]);
  const conversationId = useRef(newConversationId());
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [server, setServer] = useState(getServerUrl());
  const listEnd = useRef(null);

  useEffect(() => {
    // Only once the chat has started, and only as far as needed, so opening Today never jumps the page.
    if (messages.length > 1) listEnd.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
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
    const history = recentHistory(messages);
    setMessages((current) => [
      ...current,
      { role: "you", text: question },
      { role: "kibbly", text: "", pending: true },
    ]);
    setPending(true);
    try {
      let answer = "";
      const payload = {
        question,
        ...homeContext(data),
        history,
        owner_name: name,
        conversation_id: conversationId.current,
        kcal_per_kg: data.home?.kibble?.kcal_per_kg ?? null,
      };
      await streamKibbly(payload, (piece) => {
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

  // variant "panel": the side panel next to Today on a wide screen (its own scroll, an h2 under the page's h1).
  const Title = variant === "panel" ? "h2" : "h1";
  return (
    <div className={variant === "panel" ? "chat chat_panel" : "chat"}>
      <header className="page_header">
        <Title className="chat_title">
          <span className="kibbly_mark">
            <Mark />
          </span>
          Ask Kibbly
        </Title>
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
