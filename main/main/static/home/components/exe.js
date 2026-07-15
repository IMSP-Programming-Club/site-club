import { registry } from "../apps/registry.js";

let zIndex = 100;
let openWindows = {};

export function Exe(exeName) {
  if (openWindows[exeName]) {
    openWindows[exeName].style.zIndex = ++zIndex;
    return openWindows[exeName];
  }

  const win = document.createElement("div");
  win.className = "exe";
  win.style.zIndex = ++zIndex;

  const titlebar = document.createElement("header");
  titlebar.className = "exe__titlebar";

  const title = document.createElement("span");
  title.className = "exe__title";
  title.textContent = exeName;

  const closeBtn = document.createElement("button");
  closeBtn.className = "exe__close";
  closeBtn.textContent = "\u2715";
  closeBtn.setAttribute("aria-label", "Fermer");

  titlebar.appendChild(title);
  titlebar.appendChild(closeBtn);

  const canvas = document.createElement("canvas");
  canvas.className = "exe__canvas";
  canvas.width = 640;
  canvas.height = 400;

  win.appendChild(titlebar);
  win.appendChild(canvas);

  let offsetX, offsetY, isDragging = false;

  function startDrag(clientX, clientY) {
    const rect = win.getBoundingClientRect();
    offsetX = clientX - rect.left;
    offsetY = clientY - rect.top;
    isDragging = true;
    win.style.zIndex = ++zIndex;
  }

  function moveDrag(clientX, clientY) {
    if (!isDragging) return;
    win.style.left = clientX - offsetX + "px";
    win.style.top = clientY - offsetY + "px";
  }

  function stopDrag() {
    isDragging = false;
  }

  titlebar.addEventListener("mousedown", (e) => {
    startDrag(e.clientX, e.clientY);
  });

  titlebar.addEventListener("touchstart", (e) => {
    const touch = e.touches[0];
    startDrag(touch.clientX, touch.clientY);
  }, { passive: true });

  document.addEventListener("mousemove", (e) => {
    moveDrag(e.clientX, e.clientY);
  });

  document.addEventListener("touchmove", (e) => {
    moveDrag(e.touches[0].clientX, e.touches[0].clientY);
  }, { passive: true });

  document.addEventListener("mouseup", stopDrag);
  document.addEventListener("touchend", stopDrag);

  closeBtn.addEventListener("click", () => {
    const app = registry[exeName];
    if (app && app.close) app.close();
    win.remove();
    delete openWindows[exeName];
  });

  win.addEventListener("mousedown", () => {
    win.style.zIndex = ++zIndex;
  });

  const app = registry[exeName];
  if (app) app.init(canvas, win);

  document.body.appendChild(win);
  openWindows[exeName] = win;

  return win;
}
