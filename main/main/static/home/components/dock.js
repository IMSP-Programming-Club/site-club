
const ICON_PATH = "/static/home/assets/";

export function Dock(apps) {
  const nav = document.createElement("nav");
  nav.className = "dock";

  apps.forEach((app) => {
    const a = document.createElement("a");
    a.className = "dock__item";
    a.href = app.url;
    a.target = "_blank";
    a.rel = "noopener";

    const img = document.createElement("img");
    img.className = "dock__icon";
    img.src = ICON_PATH + app.icon;
    img.alt = app.name;
    img.width = 24;
    img.height = 24;

    const span = document.createElement("span");
    span.className = "dock__label";
    span.textContent = app.name;

    a.appendChild(img);
    a.appendChild(span);
    nav.appendChild(a);
  });


  return nav;
}
