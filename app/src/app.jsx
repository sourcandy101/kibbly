import { useCallback, useEffect, useState } from "react";
import { getCurrentUser, loadHomeData, signOut } from "./data/store.js";
import { go, useRoute } from "./logic/routes.js";
import BottomNav from "./components/bottom_nav.jsx";
import Sidebar from "./components/sidebar.jsx";
import Splash from "./components/splash.jsx";
import CallingOrderScreen from "./screens/calling_order_screen.jsx";
import ChatScreen from "./screens/chat_screen.jsx";
import DogFormScreen from "./screens/dog_form_screen.jsx";
import DogsScreen from "./screens/dogs_screen.jsx";
import HomeScreen from "./screens/home_screen.jsx";
import LoginScreen from "./screens/login_screen.jsx";
import ScheduleScreen from "./screens/schedule_screen.jsx";

const SPLASH_MIN_MS = 1300;   // long enough to see the dogs trot, short enough not to annoy
const SPLASH_FADE_MS = 450;   // matches the fade in styles.css

export default function App() {
  const route = useRoute();
  const [user, setUser] = useState(undefined);
  const [data, setData] = useState(null);
  const [minTimePassed, setMinTimePassed] = useState(false);
  const [splash, setSplash] = useState("showing"); // showing, leaving, gone

  const refresh = useCallback(async () => {
    setData(await loadHomeData());
  }, []);

  useEffect(() => {
    getCurrentUser().then(setUser);
    const timer = setTimeout(() => setMinTimePassed(true), SPLASH_MIN_MS);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (user) refresh();
  }, [user, refresh]);

  // The loading screen leaves once the app is ready and has been seen for a moment, then fades out.
  const ready = user === null || Boolean(user && data);
  useEffect(() => {
    if (ready && minTimePassed && splash === "showing") {
      setSplash("leaving");
      const timer = setTimeout(() => setSplash("gone"), SPLASH_FADE_MS);
      return () => clearTimeout(timer);
    }
    return undefined;
  }, [ready, minTimePassed, splash]);

  // Start each new screen at the top, as a phone user expects.
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [route.name, route.dogId]);

  const handleSignOut = async () => {
    await signOut();
    setUser(null);
    go("home");
  };

  let content = null;
  if (ready && !user) {
    content = <LoginScreen onSignedIn={setUser} />;
  } else if (ready) {
    const shared = { data, refresh };
    const isHome = !["dogs", "dog_new", "dog_edit", "schedule", "calling_order", "chat"].includes(route.name);
    let screen;
    switch (route.name) {
      case "dogs":
        screen = <DogsScreen {...shared} />;
        break;
      case "dog_new":
        screen = <DogFormScreen {...shared} />;
        break;
      case "dog_edit":
        screen = <DogFormScreen {...shared} key={route.dogId} dogId={route.dogId} />;
        break;
      case "schedule":
        screen = <ScheduleScreen {...shared} key={route.dogId} dogId={route.dogId} />;
        break;
      case "calling_order":
        screen = <CallingOrderScreen {...shared} />;
        break;
      case "chat":
        screen = <ChatScreen {...shared} user={user} />;
        break;
      default:
        screen = <HomeScreen {...shared} user={user} onSignOut={handleSignOut} />;
    }
    content = (
      <div className={isHome ? "layout layout_home" : "layout"}>
        <Sidebar
          current={isHome ? "home" : route.name}
          wifiStatus={data.home.feeder.wifi_status}
          email={user.email}
          onSignOut={handleSignOut}
        />
        <main className="page">{screen}</main>
        {isHome && (
          <aside className="side_chat" aria-label="Ask Kibbly">
            <ChatScreen {...shared} user={user} variant="panel" />
          </aside>
        )}
        <BottomNav current={isHome ? "home" : route.name} />
      </div>
    );
  }

  return (
    <>
      {content}
      {splash !== "gone" && <Splash leaving={splash === "leaving"} />}
    </>
  );
}
