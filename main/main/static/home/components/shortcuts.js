const ICON_PATH = "/static/home/assets/";

export function Shortcuts(apps, onLaunch) {
  const section = document.createElement("section");
  section.className = "shortcuts";

  apps.forEach((app) => {
    const btn = document.createElement("button");
    btn.className = "shortcut";
    btn.dataset.exe = app.name;

    const img = document.createElement("img");
    img.className = "shortcut__icon";
    img.src = ICON_PATH + app.icon;
    img.alt = app.name;
    img.width = 64;
    img.height = 64;

    const label = document.createElement("span");
    label.className = "shortcut__label";
    label.textContent = app.name;

    btn.appendChild(img);
    btn.appendChild(label);

    btn.addEventListener("click", () => onLaunch(app.name));

    section.appendChild(btn);
  });

  return section;
}
