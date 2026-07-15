const ICON_PATH = "/static/home/assets/";

export function Drawer(webapps) {
  const wrapper = document.createElement("div");
  wrapper.className = "drawer-wrapper";
  wrapper.id = "app-drawer";
  wrapper.setAttribute("role", "navigation");
  wrapper.setAttribute("aria-label", "Applications");

  const toggle = document.createElement("button");
  toggle.className = "drawer-toggle";
  toggle.setAttribute("aria-label", "Ouvrir le menu");

  const toggleIcon = document.createElement("img");
  toggleIcon.className = "drawer-toggle__icon";
  toggleIcon.src = ICON_PATH + "chevron-up.svg";
  toggleIcon.alt = "";
  toggleIcon.width = 18;
  toggleIcon.height = 18;
  toggle.appendChild(toggleIcon);

  const list = document.createElement("ul");
  list.className = "drawer__list";

  webapps.forEach((app) => {
    const li = document.createElement("li");
    li.className = "drawer__item";

    const el = document.createElement("a");
    el.className = "drawer__link";
    el.href = app.url;
    el.target = "_blank";
    el.rel = "noopener";

    const img = document.createElement("img");
    img.className = "drawer__icon";
    img.src = ICON_PATH + app.icon;
    img.alt = app.name;
    img.width = 28;
    img.height = 28;

    const span = document.createElement("span");
    span.className = "drawer__label";
    span.textContent = app.name;

    el.appendChild(img);
    el.appendChild(span);
    li.appendChild(el);

    list.appendChild(li);
  });

  wrapper.appendChild(toggle);
  wrapper.appendChild(list);

  toggle.addEventListener("click", () => {
    wrapper.classList.toggle("drawer-wrapper--open");
    const isOpen = wrapper.classList.contains("drawer-wrapper--open");
    toggleIcon.src = isOpen
      ? ICON_PATH + "chevron-down.svg"
      : ICON_PATH + "chevron-up.svg";
    toggle.setAttribute("aria-label", isOpen ? "Fermer le menu" : "Ouvrir le menu");
  });

  return wrapper;
}
