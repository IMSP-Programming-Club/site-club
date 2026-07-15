export class About {
  init(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.font = "30px Arial";
    ctx.fillStyle = "#1a1a1a";
    ctx.fillText("Uncle sam veux que tu rejoigne le club de programmation", 50, 150);
  }
  close() {}
}
