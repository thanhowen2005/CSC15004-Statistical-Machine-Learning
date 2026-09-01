import type { LucideIcon } from "lucide-react";

type NavItem = {
  id: "upload" | "tracking";
  label: string;
  icon: LucideIcon;
};

type HeaderProps = {
  activeRoute: "upload" | "tracking";
  navItems: NavItem[];
  onNavigate: (route: "upload" | "tracking") => void;
};

export function Header({ activeRoute, navItems, onNavigate }: HeaderProps) {
  return (
    <header className="topbar">
      <div className="brand">
        <span className="brandMark">PG</span>
        <div>
          <strong>PPE Gate</strong>
          <small>Protective equipment screening</small>
        </div>
      </div>

      <nav className="navTabs" aria-label="Main navigation">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <button
              className={activeRoute === item.id ? "navTab active" : "navTab"}
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
            >
              <Icon size={17} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </header>
  );
}
