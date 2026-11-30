import { useState } from "react";
import { DogFigure } from "../components/dog_figure.jsx";
import { TextField } from "../components/form_fields.jsx";
import { Mark } from "../components/icons.jsx";
import { signIn } from "../data/store.js";

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function LoginScreen({ onSignedIn }) {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!EMAIL_PATTERN.test(email.trim())) {
      setError("Enter an email address, for example test@example.com.");
      return;
    }
    onSignedIn(await signIn(email));
  };

  return (
    <main className="welcome">
      <section className="welcome_art">
        {/* The dogs run in from both sides, sit, and ask for dinner. */}
        <div className="welcome_stage" aria-hidden="true">
          <span className="pedestal" />
          <span className="run_left">
            <span className="settle">
              <DogFigure color="butter" trot wag />
            </span>
          </span>
          <span className="run_right">
            <span className="settle">
              <DogFigure color="blue" mood="excited" trot wag />
            </span>
          </span>
          <span className="bubble">Dinner?</span>
        </div>
        <p className="welcome_tagline pc_only">Knows every dog. Feeds every dog.</p>
        <p className="muted welcome_blurb pc_only">
          Kibbly recognizes each dog, serves it its own portion and tells you how every meal went.
        </p>
      </section>

      <section className="welcome_side">
        <form onSubmit={handleSubmit} noValidate className="welcome_form">
          <h1 className="wordmark">
            <Mark />
            kibbly
          </h1>
          <p className="welcome_tagline phone_only">Knows every dog. Feeds every dog.</p>
          <p className="welcome_hello pc_only">Welcome</p>
          <TextField
            label="Email"
            type="email"
            autoComplete="off"
            inputMode="email"
            value={email}
            onChange={setEmail}
            error={error}
          />
          <button type="submit" className="button button_primary button_wide">
            Continue
          </button>
          <p className="muted small welcome_note">Preview: any email works, no password yet.</p>
        </form>
      </section>
    </main>
  );
}
