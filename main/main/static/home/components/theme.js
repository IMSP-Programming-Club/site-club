export function ThemeToggle() {
  const btn = document.createElement("button");
  btn.className = "theme-toggle";
  btn.setAttribute("aria-label", "Basculer le thème");

  const saved = localStorage.getItem("theme");
  if (saved === "light") {
    document.body.classList.add("light");
  }

  function updateLabel() {
    const isLight = document.body.classList.contains("light");
    btn.textContent = isLight ? "\u263E" : "\u2600";
  }

  updateLabel();

  btn.addEventListener("click", () => {
    document.body.classList.toggle("light");
    const isLight = document.body.classList.contains("light");
    localStorage.setItem("theme", isLight ? "light" : "dark");
    updateLabel();
  });

  return btn;
}
