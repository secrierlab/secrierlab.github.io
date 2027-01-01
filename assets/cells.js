/* The tissue on the home page. Cells rest (navy) until a neighbour or the
   visitor wakes them (red); they divide for a moment and go back to rest. */
(function () {
  var canvas = document.getElementById("cells"), ctx = canvas && canvas.getContext("2d");
  if (!ctx) return;
  var still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NAVY = [0, 29, 66], RED = [238, 27, 82], W = 100, H = 92, cells = [], running = false, last = 0;

  var seed = 11;
  function random() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }

  // Pack circles into a round section of tissue, large ones first.
  var cx = 51, cy = 46, R = 44;
  [[5.4, 7], [3.7, 26], [2.5, 80], [1.6, 190], [0.95, 260]].forEach(function (size) {
    for (var made = 0, tries = 0; made < size[1] && tries < 9000; tries++) {
      var r = size[0] * (0.88 + random() * 0.24), x = random() * W, y = random() * H;
      var d = Math.hypot(x - cx, y - cy);
      if (d + r > R) continue;
      // A channel runs through the tissue, as in the lab's logo.
      if (Math.abs((x - cx) * 0.7 + (y - cy) * 0.714 + 5) < r + 1.1) continue;
      if (cells.some(function (c) { return Math.hypot(c.x - x, c.y - y) < c.r + r + 0.5; })) continue;
      cells.push({ x: x, y: y, r: r, on: 0, heat: 0, wake: 0, rest: 0 });
      made++;
    }
  });
  cells.forEach(function (c) {
    c.near = cells.filter(function (o) { return o !== c && Math.hypot(o.x - c.x, o.y - c.y) < c.r + o.r + 2.2; });
  });
  // A few cells never go to sleep.
  cells.filter(function (c, i) { return i % 17 === 3; }).forEach(function (c) { c.always = true; c.on = 1; });

  function draw() {
    var k = canvas.width / W;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    cells.forEach(function (c) {
      var t = c.on, rgb = NAVY.map(function (v, i) { return Math.round(v + (RED[i] - v) * t); });
      var r = c.r * (1 + 0.09 * (c.always ? 0 : t)) * k, x = c.x * k, y = c.y * k;
      ctx.fillStyle = "rgb(" + rgb + ")";
      ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
      if (c.r > 2.2) {               // nucleus; two of them while dividing
        var gap = c.always ? 0 : t * r * 0.36;
        ctx.fillStyle = "rgba(255,255,255," + (0.16 + 0.5 * t) + ")";
        ctx.beginPath(); ctx.arc(x - gap, y, r * (0.36 - 0.1 * (gap ? t : 0)), 0, 7); ctx.fill();
        if (gap > 1) { ctx.beginPath(); ctx.arc(x + gap, y, r * (0.36 - 0.1 * t), 0, 7); ctx.fill(); }
      }
    });
  }

  function wake(c, delay, reach) {
    if (c.always || c.heat > 0 || c.wake > 0 || c.rest > 0) return;
    c.wake = delay; c.reach = reach;
  }

  function step(time) {
    var dt = Math.min(0.05, (time - last) / 1000 || 0.016), busy = false;
    last = time;
    cells.forEach(function (c) {
      if (c.rest > 0) c.rest -= dt;
      if (c.wake > 0) {
        c.wake -= dt; busy = true;
        if (c.wake <= 0) {
          c.heat = 1.1 + Math.random() * 0.9;
          if (c.reach > 0) c.near.forEach(function (n) { if (Math.random() < 0.55) wake(n, 0.08 + Math.random() * 0.2, c.reach - 1); });
        }
      }
      if (c.heat > 0) { c.heat -= dt; busy = true; if (c.heat <= 0) c.rest = 0.8; }
      if (!c.always) {
        var goal = c.heat > 0 ? 1 : 0;
        c.on += (goal - c.on) * Math.min(1, dt * (goal ? 9 : 3));
        if (c.on < 0.004) c.on = 0; else busy = true;
      }
    });
    draw();
    running = busy;
    if (busy) requestAnimationFrame(step);
  }
  function start() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(step); } }

  function size() {
    var box = canvas.getBoundingClientRect(), ratio = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(box.width * ratio); canvas.height = Math.round(box.width * H / W * ratio);
    draw();
  }
  new ResizeObserver(size).observe(canvas);
  size();
  if (still) return;

  function touch(e, reach) {
    var b = canvas.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * W, y = (e.clientY - b.top) / b.width * W;
    cells.forEach(function (c) { if (Math.hypot(c.x - x, c.y - y) < c.r + 2) wake(c, 0.001, reach); });
    start();
  }
  canvas.addEventListener("pointermove", function (e) { if (e.pointerType === "mouse") touch(e, 1); });
  canvas.addEventListener("pointerdown", function (e) { touch(e, 4); });

  // One wave when the page opens, then the tissue is quiet until someone touches it.
  setTimeout(function () { wake(cells.find(function (c) { return !c.always && c.x > 55 && c.y > 40; }), 0.001, 5); start(); }, 900);
})();
