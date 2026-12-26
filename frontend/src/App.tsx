import { Routes, Route, NavLink } from "react-router-dom";
import ChartPage from "@/pages/ChartPage";
import PressurePage from "@/pages/PressurePage";
import ScreensPage from "@/pages/ScreensPage";
import RadarPage from "@/pages/RadarPage";
import EtfPage from "@/pages/EtfPage";
import LivePage from "@/pages/LivePage";
import ReplayPage from "@/pages/ReplayPage";
import SettingsPage from "@/pages/SettingsPage";

const NAV = [
  { to: "/", label: "Графік" },
  { to: "/pressure", label: "Тиск" },
  { to: "/screens", label: "6 екранів" },
  { to: "/radar", label: "Радар" },
  { to: "/etf", label: "ETF радар" },
  { to: "/live", label: "Live" },
  { to: "/replay", label: "Replay" },
  { to: "/settings", label: "Налаштування" },
];

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="h-12 border-b border-border bg-panel flex items-center px-3 gap-1 overflow-x-auto">
        {NAV.map((n) => (
          <NavLink
            key={n.to}
            to={n.to}
            end={n.to === "/"}
            className={({ isActive }) =>
              `px-3 py-1.5 rounded text-sm whitespace-nowrap ${isActive ? "bg-bg text-white" : "text-muted hover:text-white"}`
            }
          >
            {n.label}
          </NavLink>
        ))}
      </header>
      <main className="flex-1 overflow-hidden">
        <Routes>
          <Route path="/" element={<ChartPage />} />
          <Route path="/pressure" element={<PressurePage />} />
          <Route path="/screens" element={<ScreensPage />} />
          <Route path="/radar" element={<RadarPage />} />
          <Route path="/etf" element={<EtfPage />} />
          <Route path="/live" element={<LivePage />} />
          <Route path="/replay" element={<ReplayPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </main>
    </div>
  );
}
