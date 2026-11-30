import { pathTo } from "../logic/routes.js";
import { TABS } from "./bottom_nav.jsx";
import Icon, { Mark } from "./icons.jsx";

const FEEDER_TEXT = { online: "Feeder online", offline: "Feeder offline", pairing: "Feeder pairing" };

// Navigation on a wide screen (PC). On a phone the bottom bar is used instead (styles.css).
export default function Sidebar({ current, wifiStatus, email, onSignOut }) {
  return (
    <nav className="sidebar" aria-label="Main">
      <a className="sidebar_brand" href={pathTo("home")}>
        <Mark />
        <span>kibbly</span>
      </a>
      <div className="sidebar_links">
        {TABS.map((tab) => {
          const active = tab.matches.includes(current);
          return (
            <a
              key={tab.target}
              href={pathTo(tab.target)}
              className={active ? "sidebar_link sidebar_link_active" : "sidebar_link"}
              aria-current={active ? "page" : undefined}
            >
              <Icon name={tab.icon} />
              {tab.longLabel ?? tab.label}
            </a>
          );
        })}
      </div>
      <div className="sidebar_foot">
        <span className={`feeder feeder_${wifiStatus}`}>
          <span className="feeder_dot" />
          {FEEDER_TEXT[wifiStatus] ?? "Feeder"}
        </span>
        <span className="sidebar_user">Signed in as {email}</span>
        <button type="button" className="link_button" onClick={onSignOut}>
          Sign out
        </button>
      </div>
    </nav>
  );
}
