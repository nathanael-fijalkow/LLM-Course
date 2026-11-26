// Optimizers on 2D loss landscapes. Python computes the landscape (filled contour bands, as SVG paths
// in data coordinates) and the trajectory of every optimizer; this view only draws them. Each step of
// the player shows a scene (a landscape) and, for every run, how many iterations are drawn: when the
// presenter clicks Next, the new iterations are drawn progressively, so that the optimizers race.

namespace Anim {
  type P = [number, number];

  interface OptRun {
    name: string;
    color: string;
    points: P[]; // iterates, starting point first
    gap: number[]; // loss minus the minimum, one value per iterate
  }

  interface OptScene {
    title: string;
    box: [number, number, number, number]; // x0, x1, y0, y1
    bands: { d: string; t: number }[]; // filled contours, t in [0, 1] from low to high loss
    lines: string[]; // contour lines
    minima: P[];
    runs: OptRun[];
    gapRange: [number, number]; // log10 range of the loss panel
    xlabel?: string; // x axis of the loss panel
  }

  interface OptStep extends Step {
    scene: number;
    n: number[]; // iterations shown, per run of the scene (0: hidden, 1: starting point only)
  }

  interface OptData {
    scenes: OptScene[];
    steps: OptStep[];
  }

  const OW = 1500, OH = 600, PANEL_W = 860, PANEL_H = 540, OX = 20, OY = 30;
  const OPT_STYLE = `
.anim .op-legend { transition: opacity 0.4s ease; }
`;

  function mountOptim(host: HTMLElement, raw: unknown): Player {
    const data = raw as OptData;
    if (!document.getElementById("optim-style")) {
      const style = document.createElement("style");
      style.id = "optim-style";
      style.textContent = OPT_STYLE;
      document.head.appendChild(style);
    }
    const svg = el("svg", { viewBox: `0 0 ${OW} ${OH}`, role: "img", "aria-label": "Optimizers on a loss landscape" });
    host.appendChild(svg);
    const uid = Math.random().toString(36).slice(2, 8);
    const defs = el("defs", {}, svg);
    const clip = el("clipPath", { id: `op-clip-${uid}` }, defs);
    const clipRect = el("rect", {}, clip);
    const land = el("g", {}, svg);
    const trails = el("g", { "clip-path": `url(#op-clip-${uid})` }, svg);
    const curves = el("g", {}, svg);
    const frame = el("g", {}, svg);

    let scene = -1;
    let shown: number[] = []; // iterations currently drawn, per run
    let lastStep = -1;
    let anim = 0; // requestAnimationFrame handle
    // Geometry of the current scene
    let px = OX, py = OY, pw = PANEL_W, ph = PANEL_H, lx0 = 0, lx1 = 0, ly0 = 0, ly1 = 0;
    let toX = (x: number): number => x, toY = (y: number): number => y;
    let gx = (k: number): number => k, gy = (g: number): number => g;
    let trailNodes: { path: SVGPathElement; dot: SVGCircleElement; curve: SVGPathElement; label: SVGTextElement }[] = [];

    const setScene = (k: number): void => {
      scene = k;
      const s = data.scenes[k];
      clear(land); clear(trails); clear(curves); clear(frame);
      const [x0, x1, y0, y1] = s.box;
      // the landscape panel keeps the aspect ratio of the box, inside PANEL_W x PANEL_H
      const scale = Math.min(PANEL_W / (x1 - x0), PANEL_H / (y1 - y0));
      pw = scale * (x1 - x0); ph = scale * (y1 - y0);
      px = OX + (PANEL_W - pw) / 2; py = OY + (PANEL_H - ph) / 2;
      toX = (x: number): number => px + (x - x0) * scale;
      toY = (y: number): number => py + (y1 - y) * scale;
      for (const [key, value] of Object.entries({ x: px, y: py, width: pw, height: ph })) {
        clipRect.setAttribute(key, String(value));
      }
      const inner = el("g", { "clip-path": `url(#op-clip-${uid})` }, land);
      el("rect", { x: px, y: py, width: pw, height: ph, fill: "#002b36" }, inner);
      const g = el("g", { transform: `translate(${px - x0 * scale} ${py + y1 * scale}) scale(${scale} ${-scale})` }, inner);
      for (const band of s.bands) {
        el("path", { d: band.d, fill: "#2aa198", "fill-opacity": (0.05 + 0.55 * (1 - band.t) ** 1.4).toFixed(3), "fill-rule": "evenodd", stroke: "none" }, g);
      }
      for (const d of s.lines) {
        el("path", { d, fill: "none", stroke: "#93a1a1", "stroke-opacity": 0.28, "stroke-width": 1, "vector-effect": "non-scaling-stroke" }, g);
      }
      el("rect", { x: px, y: py, width: pw, height: ph, fill: "none", stroke: "#93a1a1", "stroke-opacity": 0.5 }, land);
      el("text", { x: px + 10, y: py + 26, fill: "#eee8d5", "font-size": 22, stroke: "#002b36", "stroke-width": 5, "paint-order": "stroke" }, land, s.title);
      const [sx, sy] = s.runs[0].points[0]; // every run starts there
      el("circle", { cx: toX(sx), cy: toY(sy), r: 8, fill: "#fdf6e3", stroke: "#002b36", "stroke-width": 2 }, land);
      for (const [mx, my] of s.minima) {
        el("polygon", { points: star(toX(mx), toY(my), 12), fill: "#eee8d5", stroke: "#002b36", "stroke-width": 1.5 }, land);
      }

      // loss panel: iterations against log10(loss - minimum)
      lx0 = OX + PANEL_W + 110; lx1 = OW - 20; ly0 = OY + 20; ly1 = OY + PANEL_H - 40;
      const nmax = Math.max(...s.runs.map((r) => r.points.length - 1));
      const [g0, g1] = s.gapRange;
      gx = (k: number): number => lx0 + (k / nmax) * (lx1 - lx0);
      gy = (v: number): number => {
        const l = Math.log10(Math.max(v, 10 ** (g0 - 1)));
        return ly1 - ((Math.min(Math.max(l, g0), g1) - g0) / (g1 - g0)) * (ly1 - ly0);
      };
      el("line", { x1: lx0, x2: lx1, y1: ly1, y2: ly1, stroke: "#93a1a1" }, frame);
      el("line", { x1: lx0, x2: lx0, y1: ly0, y2: ly1, stroke: "#93a1a1" }, frame);
      const every = g1 - g0 > 6 ? 2 : 1;
      for (let e = Math.ceil(g0); e <= g1; e += every) {
        const y = gy(10 ** e);
        el("line", { x1: lx0, x2: lx1, y1: y, y2: y, stroke: "#93a1a1", "stroke-opacity": 0.15 }, frame);
        el("text", { x: lx0 - 8, y: y + 6, fill: "#93a1a1", "font-size": 17, "text-anchor": "end" }, frame, `10${superscript(e)}`);
      }
      for (const k of [0, nmax / 2, nmax]) {
        el("text", { x: gx(k), y: ly1 + 24, fill: "#93a1a1", "font-size": 17, "text-anchor": "middle" }, frame, String(Math.round(k)));
      }
      el("text", { x: (lx0 + lx1) / 2, y: ly1 + 50, fill: "#93a1a1", "font-size": 18, "text-anchor": "middle" }, frame, s.xlabel ?? "iteration");
      el("text", { x: lx0 - 70, y: (ly0 + ly1) / 2, fill: "#93a1a1", "font-size": 18, "text-anchor": "middle", transform: `rotate(-90 ${lx0 - 70} ${(ly0 + ly1) / 2})` }, frame, "loss − minimum (log scale)");

      trailNodes = s.runs.map((r, j) => {
        const path = el("path", { fill: "none", stroke: r.color, "stroke-width": 3, "stroke-linejoin": "round", "stroke-linecap": "round" }, trails);
        const dot = el("circle", { r: 7, fill: r.color, stroke: "#fdf6e3", "stroke-width": 2 }, trails);
        const curve = el("path", { fill: "none", stroke: r.color, "stroke-width": 3, "stroke-linejoin": "round" }, curves);
        const label = el("text", { class: "op-legend", x: lx1 - 4, y: ly0 + 4 + 28 * j, fill: r.color, "font-size": 20, "text-anchor": "end", "font-weight": "bold", stroke: "#002b36", "stroke-width": 5, "paint-order": "stroke" }, curves, r.name);
        return { path, dot, curve, label };
      });
      shown = s.runs.map(() => 0);
    };

    // Draw run j up to iteration t (fractional: the last segment is drawn in part)
    const drawRun = (j: number, t: number): void => {
      const r = data.scenes[scene].runs[j];
      const node = trailNodes[j];
      const visible = t > 0;
      for (const n of [node.path, node.dot, node.curve, node.label]) {
        n.style.opacity = visible ? "1" : "0";
      }
      if (!visible) {
        return;
      }
      // 0 < t < 1 (the first frames of a run that grows from 0) shows the starting point only
      const last = Math.max(0, Math.min(Math.floor(t - 1), r.points.length - 1));
      const frac = Math.max(0, Math.min(t - 1 - last, 1));
      const pts: P[] = r.points.slice(0, last + 1);
      const gaps: number[] = r.gap.slice(0, last + 1);
      if (frac > 0 && last + 1 < r.points.length) {
        const [ax, ay] = r.points[last], [bx, by] = r.points[last + 1];
        pts.push([ax + frac * (bx - ax), ay + frac * (by - ay)]);
        gaps.push(Math.exp(Math.log(Math.max(r.gap[last], 1e-300)) * (1 - frac) + Math.log(Math.max(r.gap[last + 1], 1e-300)) * frac));
      }
      node.path.setAttribute("d", "M " + pts.map(([x, y]) => `${toX(x).toFixed(1)} ${toY(y).toFixed(1)}`).join(" L "));
      const [ex, ey] = pts[pts.length - 1];
      node.dot.setAttribute("cx", toX(ex).toFixed(1));
      node.dot.setAttribute("cy", toY(ey).toFixed(1));
      node.curve.setAttribute("d", "M " + gaps.map((g, k) => `${gx(k).toFixed(1)} ${gy(g).toFixed(1)}`).join(" L "));
    };

    const draw = (i: number): void => {
      cancelAnimationFrame(anim);
      const s = data.steps[i];
      const forward = i === lastStep + 1 && s.scene === scene;
      if (s.scene !== scene) {
        setScene(s.scene);
      }
      const from = forward ? shown.slice() : s.n.map(() => 0);
      const target = s.n.map((n) => n);
      lastStep = i;
      const growing = target.some((n, j) => n > from[j] + 1);
      if (!forward || !growing) {
        target.forEach((n, j) => drawRun(j, n));
        shown = target;
        return;
      }
      // Animate: about 1.6 s for the longest growth, with an ease-in-out
      const span = Math.max(...target.map((n, j) => n - from[j]));
      const duration = Math.min(2600, 700 + 12 * span);
      const start = performance.now();
      const tick = (now: number): void => {
        const u = Math.min(1, (now - start) / duration);
        const e = u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2;
        target.forEach((n, j) => drawRun(j, n > from[j] ? from[j] + e * (n - from[j]) : n));
        if (u < 1) {
          anim = requestAnimationFrame(tick);
        }
      };
      shown = target;
      anim = requestAnimationFrame(tick);
    };

    return new Player(host, data.steps, draw);
  }

  function superscript(e: number): string {
    const digits = "⁰¹²³⁴⁵⁶⁷⁸⁹";
    return (e < 0 ? "⁻" : "") + String(Math.abs(e)).split("").map((c) => digits[Number(c)]).join("");
  }

  views["optim"] = mountOptim;
}
