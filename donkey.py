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
  <canvas id="game" width="640" height="450"></canvas>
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

// Schräge Ebenen (y1 = links, y2 = rechts, dir = Rollrichtung der Fässer)
const platforms = [
  { x1: 60, y1: 68,  x2: 240, y2: 68,  dir: 0  }, // Ziel-Podest ganz oben
  { x1: 20, y1: 112, x2: 560, y2: 142, dir: 1  }, // Ebene 4: fällt nach rechts ab
  { x1: 80, y1: 232, x2: 620, y2: 202, dir: -1 }, // Ebene 3: fällt nach links ab
  { x1: 20, y1: 292, x2: 560, y2: 322, dir: 1  }, // Ebene 2: fällt nach rechts ab
  { x1: 20, y1: 422, x2: 620, y2: 392, dir: -1 }  // Boden: fällt nach links ab
];

function getPlatformY(p, x) {
  const t = (x - p.x1) / (p.x2 - p.x1);
  return p.y1 + t * (p.y2 - p.y1);
}

const ladders = [
  { x: 185, yTop: 68,  yBot: 122 }, // Zum Ziel-Podest
  { x: 480, yTop: 138, yBot: 210 }, // Ebene 3 -> 4
  { x: 140, yTop: 228, yBot: 299 }, // Ebene 2 -> 3
  { x: 490, yTop: 318, yBot: 399 }  // Boden -> Ebene 2
];

const goal = { x: 100, y: 36, w: 22, h: 32 };
const dk   = { x: 45,  y: 74, w: 34, h: 36 };

const keys = { left: false, right: false, up: false, down: false };
let player, barrels, score, statusText, gameOver, barrelTimer;

function resetGame() {
  player = { x: 65, y: 390, w: 18, h: 28, vx: 0, vy: 0, grounded: true, climbing: false };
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
    player.vy = -7.6;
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
    x: dk.x + dk.w + 8,
    y: 102,
    r: 9,
    vx: 2.3,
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
  if (barrelTimer >= 155) {
    barrelTimer = 0;
    spawnBarrel();
  }

  const centerX = player.x + player.w / 2;
  const activeLadder = ladders.find(l =>
    Math.abs(centerX - (l.x + 12)) < 14 &&
    player.y + player.h >= l.yTop - 4 &&
    player.y + player.h <= l.yBot + 8
  );

  if (activeLadder && (keys.up || keys.down)) {
    player.climbing = true;
    player.vy = 0;
  } else if (!activeLadder) {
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
    const footX = player.x + player.w / 2;
    const prevBottom = player.y + player.h - player.vy;
    const currBottom = player.y + player.h;
    for (const p of platforms) {
      if (footX >= p.x1 && footX <= p.x2) {
        const surfY = getPlatformY(p, footX);
        if (prevBottom <= surfY + 7 && currBottom >= surfY - 2) {
          player.y = surfY - player.h;
          player.vy = 0;
          player.grounded = true;
        }
      }
    }
  }

  // Ziel erreicht
  if (overlaps(player.x, player.y, player.w, player.h, goal.x, goal.y, goal.w, goal.h)) {
    score += 500;
    statusText = "GEWONNEN! Klick auf 'Neu' für eine neue Runde.";
    gameOver = true;
  }

  // Fässer rollen & fallen durch
  for (let i = barrels.length - 1; i >= 0; i--) {
    const b = barrels[i];
    b.vy += 0.34;
    b.x += b.vx;
    b.y += b.vy;

    for (const p of platforms) {
      if (b.x >= p.x1 && b.x <= p.x2 && b.vy >= 0) {
        const surfY = getPlatformY(p, b.x);
        const prevBottom = b.y + b.r - b.vy;
        if (prevBottom <= surfY + 8 && b.y + b.r >= surfY) {
          b.y = surfY - b.r;
          b.vy = 0;
          if (p.dir !== 0) {
            b.vx = p.dir * 2.4;
          }
        }
      }
    }

    // Punkte fürs Überspringen
    if (!b.scored && Math.abs(b.x - (player.x + player.w / 2)) < 12 && player.y + player.h < b.y - b.r) {
      b.scored = true;
      score += 100;
    }

    // Kollision mit Spieler
    const closestX = Math.max(player.x, Math.min(b.x, player.x + player.w));
    const closestY = Math.max(player.y, Math.min(b.y, player.y + player.h));
    const dx = b.x - closestX;
    const dy = b.y - closestY;
    if (dx * dx + dy * dy < b.r * b.r) {
      statusText = "GETROFFEN! Klick auf 'Neu' zum Neustart.";
      gameOver = true;
    }

    // Unten links ins Aus rollen
    if (b.x < -20 || b.y > canvas.height + 30) {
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
    ctx.strokeRect(l.x, l.yTop, 24, l.yBot - l.yTop);
    for (let y = l.yTop + 12; y < l.yBot; y += 14) {
      ctx.beginPath();
      ctx.moveTo(l.x, y);
      ctx.lineTo(l.x + 24, y);
      ctx.stroke();
    }
  }

  // Schräge Stahlträger
  ctx.strokeStyle = "#e11d48";
  ctx.lineWidth = 10;
  for (const p of platforms) {
    ctx.beginPath();
    ctx.moveTo(p.x1, p.y1 + 5);
    ctx.lineTo(p.x2, p.y2 + 5);
    ctx.stroke();
  }

  // Ziel oben auf dem Podest
  ctx.fillStyle = "#f472b6";
  ctx.fillRect(goal.x, goal.y, goal.w, goal.h);

  // Donkey Kong oben links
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
  ctx.fillText(`PUNKTE: ${score}`, 20, 26);

  if (statusText) {
    ctx.font = "19px monospace";
    ctx.fillStyle = "#facc15";
    ctx.fillText(statusText, 65, 52);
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

components.html(dk_html, height=570)
