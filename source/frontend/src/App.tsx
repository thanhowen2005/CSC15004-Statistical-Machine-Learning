import React from "react";
import { Activity, UploadCloud } from "lucide-react";
import { Header } from "./components/Header";
import { TrackingPage } from "./pages/TrackingPage";
import { UploadPage } from "./pages/UploadPage";

type RouteKey = "upload" | "tracking";

function getRoute(): RouteKey {
  return window.location.pathname === "/tracking" ? "tracking" : "upload";
}

export function App() {
  const [route, setRoute] = React.useState<RouteKey>(getRoute);

  React.useEffect(() => {
    function syncRoute() {
      setRoute(getRoute());
    }

    window.addEventListener("popstate", syncRoute);
    return () => window.removeEventListener("popstate", syncRoute);
  }, []);

  function navigate(nextRoute: RouteKey) {
    const path = nextRoute === "tracking" ? "/tracking" : "/";
    window.history.pushState({}, "", path);
    setRoute(nextRoute);
  }

  return (
    <main className="shell">
      <Header
        activeRoute={route}
        navItems={[
          { id: "upload", label: "Screening", icon: UploadCloud },
          { id: "tracking", label: "Screening Log", icon: Activity }
        ]}
        onNavigate={navigate}
      />
      {route === "tracking" ? (
        <TrackingPage onOpenUpload={() => navigate("upload")} />
      ) : (
        <UploadPage onOpenTracking={() => navigate("tracking")} />
      )}
    </main>
  );
}
