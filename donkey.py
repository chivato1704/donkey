import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Retro Donkey Kong", layout="centered")
st.title("🦍 Retro Donkey Kong")
st.caption("Steuerung: Links/Rechts laufen, Hoch/Runter Leitern, Leertaste springen – oder Touch-Buttons nutzen")

dk_html = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  body { margin: 0; background: #111; color: #fff; font-family: monospace; text-align: center; }
  canvas { background: #000; border: 2px solid #e11d48; display: block; margin: 10px auto; max-width: 100%; height: auto; }
  .controls { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 8px; }
  button { font-family: monospace; font-size: 15px; padding: 10px 14px; cursor: pointer; }
</style>
</head>
<body>
  <canvas id="game" width="640" height="440"></canvas>
  <div class="controls">
    <button onmousedown="setKey('left', true)" onmouseup="setKey('left', false)" ontouchstart="setKey('left', true)" ontouchend="setKey('left', false)">◀ Links</button>
    <button onmousedown="setKey('right', true)" onmouseup="setKey('right', false)" ontouchstart="setKey('right', true)" ontouchend="setKey('right', false)">Rechts ▶</button>
    <button onmousedown="setKey('up', true)" onmouseup="setKey('up', false)" ontouchstart="setKey('up', true)" ontouchend="setKey('up', false)">▲ Leiter</button>
    <button onmousedown="setKey('down', true)" onmouseup="setKey('down', false)" ontouchstart="setKey('down', true)" ontouchend="setKey('down', false)">▼ Leiter</button>
    <button onmousedown="triggerJump()" ontouchstart="triggerJump()">⤒ Sprung</button>
    <button onclick="resetGame()">Neu</button>
  </div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const platforms = [
  { x: 40, y: 110, w: 500, h: 12 },
  { x: 100, y: 205, w: 500, h: 12 },
  { x: 40, y: 300, w: 500, h: 12 },
  { x: 20, y: 395, w: 600, h: 14 }
];

const ladders = [
  { x: 460, y: 110, w: 24, h: 95 },
  { x: 160, y: 205, w: 24, h: 95 },
  { x: 440, y: 300, w: 24, h: 95 }
];

const goal = { x: 80, y: 78, w: 24, h: 32 };
const dk = { x: 500, y: 74, w: 34, h: 36 };

const keys = { left: false, right: false, up: false, down: false };
let player, barrels, score, statusText, gameOver, barrelTimer;

function resetGame() {
  player = { x: 50, y: 365, w: 18, h: 28, vx: 0, vy: 0, grounded: true, climbing: false };
  barrels = [];
  score = 0;
  statusText = "";
  gameOver = false;
  barrelTimer = 0;
  spawnBarrel();
}

function setKey(k, state) {
  keys[k] = state;
}

function triggerJump() {
  if (!gameOver && player.grounded && !player.climbing) {
    player.vy = -7.5;
    player.grounded = false;
  }
}

document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") keys.left = true;
  if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") keys.right = true;
  if (e.key === "ArrowUp" || e.key === "w" || e.key === "W") keys.up = true;
  if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") keys.down = true;
  if (e.code === "Space") {
    e.preventDefault();
    triggerJump();
  }
});

document.addEventListener("keyup", (e) => {
  if (e.key === "ArrowLeft" || e.key === "a" || e.key === "A") keys.left = false;
  if (e.key === "ArrowRight" || e.key === "d" || e.key === "D") keys.right = false;
  if (e.key === "ArrowUp" || e.key === "w" || e.key === "W") keys.up = false;
  if (e.key === "ArrowDown" || e.key === "s" || e.key === "S") keys.down = false;
});

function spawnBarrel() {
  barrels.push({
    x: dk.x - 10,
    y: 94,
    r: 9,
    vx: -2.4,
    vy: 0,
    scored: false
  });
}

function overlaps(ax, ay, aw, ah, bx, by, bw, bh) {
  return ax < bx + bw && ax + aw > bx && ay < by + bh && ay + ah > by;
}

function update() {
  if (gameOver) return;

  barrelTimer++;
  if (barrelTimer >= 165) {
    barrelTimer = 0;
    spawnBarrel();
  }

  const onLadder = ladders.some(l =>
    player.x + player.w > l.x + 2 &&
    player.x < l.x + l.w - 2 &&
    player.y + player.h >= l.y &&
    player.y <= l.y + l.h
  );

  if (onLadder && (keys.up || keys.down)) {
    player.climbing = true;
    player.vy = 0;
  } else if (!onLadder) {
    player.climbing = false;
  }

  if (player.climbing) {
    player.vy = 0;
    if (keys.up) player.y -= 2.6;
    if (keys.down) player.y += 2.6;
    player.grounded = true;
  } else {
    player.vy += 0.36;
  }

  player.vx = 0;
  if (keys.left) player.vx = -3.1;
  if (keys.right) player.vx = 3.1;

  player.x += player.vx;
  player.y += player.vy;
  player.x = Math.max(10, Math.min(canvas.width - player.w - 10, player.x));

  player.grounded = false;
  if (!player.climbing && player.vy >= 0) {
    for (const p of platforms) {
      const prevBottom = player.y + player.h - player.vy;
      const currBottom = player.y + player.h;
      if (player.x + player.w > p.x && player.x < p.x + p.w && prevBottom <= p.y + 4 && currBottom >= p.y) {
        player.y = p.y - player.h;
        player.vy = 0;
        player.grounded = true;
      }
    }
  }

  // Ziel oben links erreicht
  if (overlaps(player.x, player.y, player.w, player.h, goal.x, goal.y, goal.w, goal.h)) {
    score += 500;
    statusText = "GEWONNEN! Klick auf 'Neu' für eine neue Runde.";
    gameOver = true;
  }

  // Fässer bewegen
  for (let i = barrels.length - 1; i >= 0; i--) {
    const b = barrels[i];
    b.vy += 0.32;
    b.x += b.vx;
    b.y += b.vy;

    for (const p of platforms) {
      if (b.x + b.r > p.x && b.x - b.r < p.x + p.w && b.vy >= 0 && b.y + b.r >= p.y && b.y - b.r < p.y + p.h) {
        b.y = p.y - b.r;
        b.vy = 0;
        if (b.x <= p.x + 6) b.vx = Math.abs(b.vx);
        if (b.x >= p.x + p.w - 6) b.vx = -Math.abs(b.vx);
      }
    }

    // Punkte für Überspringen
    if (!b.scored && Math.abs((b.x) - (player.x + player.w / 2)) < 12 && player.y + player.h < b.y - b.r) {
      b.scored = true;
      score += 100;
    }

    // Treffer
    const closestX = Math.max(player.x, Math.min(b.x, player.x + player.w));
    const closestY = Math.max(player.y, Math.min(b.y, player.y + player.h));
    const dx = b.x - closestX;
    const dy = b.y - closestY;
    if (dx * dx + dy * dy < b.r * b.r) {
      statusText = "GETROFFEN! Klick auf 'Neu' zum Neustart.";
      gameOver = true;
    }

    if (b.y > canvas.height + 30) {
      barrels.splice(i, 1);
    }
  }
}

function draw() {
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Leitern
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 3;
  for (const l of ladders) {
    ctx.strokeRect(l.x, l.y, l.w, l.h);
    for (let y = l.y + 12; y < l.y + l.h; y += 14) {
      ctx.beginPath();
      ctx.moveTo(l.x, y);
      ctx.lineTo(l.x + l.w, y);
      ctx.stroke();
    }
  }

  // Plattformen
  ctx.fillStyle = "#e11d48";
  for (const p of platforms) {
    ctx.fillRect(p.x, p.y, p.w, p.h);
  }

  // Ziel oben links
  ctx.fillStyle = "#f472b6";
  ctx.fillRect(goal.x, goal.y, goal.w, goal.h);

  // Donkey Kong
  ctx.fillStyle = "#92400e";
  ctx.fillRect(dk.x, dk.y, dk.w, dk.h);

  // Spieler
  ctx.fillStyle = "#22c55e";
  ctx.fillRect(player.x, player.y, player.w, player.h);

  // Fässer
  ctx.fillStyle = "#f59e0b";
  for (const b of barrels) {
    ctx.beginPath();
    ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2);
    ctx.fill();
  }

  // Anzeige
  ctx.fillStyle = "#fff";
  ctx.font = "18px monospace";
  ctx.fillText(`PUNKTE: ${score}`, 20, 32);

  if (statusText) {
    ctx.font = "20px monospace";
    ctx.fillStyle = "#facc15";
    ctx.fillText(statusText, 60, 62);
  }
}

function loop() {
  update();
  draw();
  requestAnimationFrame(loop);
}

resetGame();
loop();
</script>
</body>
</html>
"""

components.html(dk_html, height=560)
