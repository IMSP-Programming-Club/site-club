const STATIC_PATH = window.__STATIC_PATH || "/static/home";

const ICON_PATH = "/static/home/assets/";
export function Clock() {
  const el = document.createElement("div");
  el.className = "clock";
  const img = document.createElement("img");
  img.className = "clock__icon";
  img.src = ICON_PATH + "clock-2.svg";
  img.alt = "clock icon";
  img.width = 16;
  img.height = 16;
  const time = document.createElement("span");
  time.className = "clock__time";
  time.textContent = new Date().toLocaleString("fr-FR", { hour: "2-digit", minute: "2-digit" });
  const now = document.createElement("p");
  now.className = "clock__date";
  now.textContent = new Date().toLocaleDateString("fr-FR", {
  weekday: "long",
  day: "numeric",
  month: "long",
});
  el.appendChild(img);
  el.appendChild(time);

  el.appendChild(now);

   setInterval(() => {
    time.textContent = new Date().toLocaleString("fr-FR", { hour: "2-digit", minute: "2-digit" });
  }, 60000);  return el;
}
