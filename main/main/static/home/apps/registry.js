import { Terminal } from "./terminal.js";
import { About } from "./about.js"
export const registry = {
  "Terminal": new Terminal(),
  "A propos": new About(),
};

export function launch(exeName, canvas) {
  const app = registry[exeName];
  if (app) app.init(canvas)
};
