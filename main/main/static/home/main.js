import { webapps, desktopApps } from "./config/apps.js";
import { Dock } from "./components/dock.js";
import { Drawer } from "./components/drawer.js";
import { Shortcuts } from "./components/shortcuts.js";
import { ThemeToggle } from "./components/theme.js";
import { Clock } from "./components/clock.js";
import { Exe } from "./components/exe.js";

function main() {
  const root = document.getElementById("app");
  if (!root) return;

  const desktop = document.createElement("div");
  desktop.className = "desktop";

  root.appendChild(desktop);
  root.appendChild(Clock());
  root.appendChild(Shortcuts(desktopApps, (exeName) => {
    Exe(exeName);
  }));
  root.appendChild(Dock(webapps));
  root.appendChild(Drawer(webapps));
  root.appendChild(ThemeToggle());
}

main();
