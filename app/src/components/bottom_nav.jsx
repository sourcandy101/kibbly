import { pathTo } from "../logic/routes.js";
import Icon from "./icons.jsx";

// Shared by the phone bottom bar and the PC sidebar.
export const TABS = [
  { label: "Today", icon: "bowl", target: "home", matches: ["home"] },
  { label: "Dogs", icon: "dogs", target: "dogs", matches: ["dogs", "dog_new", "dog_edit", "schedule"] },
  { label: "Calling", longLabel: "Calling order", icon: "speaker", target: "calling_order", matches: ["calling_order"] },
  { label: "Ask", longLabel: "Ask Kibbly", icon: "chat", target: "chat", matches: ["chat"] },
];

export default function BottomNav({ current }) {
  return (
    <nav className="bottom_nav" aria-label="Main">
      {TABS.map((tab) => {
        const active = tab.matches.includes(current);
        return (
          <a
            key={tab.target}
            href={pathTo(tab.target)}
            className={active ? "nav_link nav_link_active" : "nav_link"}
            aria-current={active ? "page" : undefined}
          >
            <Icon name={tab.icon} />
            <span>{tab.label}</span>
          </a>
        );
      })}
    </nav>
  );
}
