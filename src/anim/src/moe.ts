// Mixture of Experts (deck 02). Two views:
// - "moe": the routing of one batch of tokens, step by step: router probabilities, top-k selection,
//   dispatch to the expert queues with a capacity, combination with the gates; then a collapsed router.
// - "moeload": the load of each expert during training, for several balancing strategies side by side.
// The traces are computed in Python when the deck is rendered; these views only draw them.

namespace Anim {
  interface Routing {
    probs: number[][]; // tokens x experts
    chosen: number[][]; // tokens x k, experts by decreasing probability
    gates: number[][]; // tokens x k
    slot: number[][]; // tokens x k: position of the token in the queue of its expert
    dropped: boolean[][]; // tokens x k: beyond the capacity
    load: number[];
  }

  interface MoeStep extends Step {
    scenario: number;
    level: number; // 0 tokens, 1 probabilities, 2 top-k and gates, 3 dispatch, 4 capacity, 5 combine
  }

  interface MoeData {
    tokens: string[];
    n_experts: number;
    k: number;
    capacity: number;
    scenarios: Routing[];
    steps: MoeStep[];
  }

  const MOE_STYLE = `
.moe-move { transition: transform 0.8s ease, opacity 0.5s ease; }
.moe-fade { transition: opacity 0.5s ease, fill-opacity 0.5s ease, stroke-opacity 0.5s ease; }
.moe-fill { transition: fill-opacity 0.5s ease, fill 0.4s ease; }
.moe-seg { transform-box: fill-box; transform-origin: left center; transition: transform 0.7s ease, opacity 0.4s ease; }
`;

  // Layout: tokens, heatmap of the router, gates, expert queues
  const MW = 1200, MH = 452, TOP = 56, PITCH = 36, ROW_H = 30;
  const X_TOK = 108, X_HM = 122, CELL = 42, X_GATE = 474, GATE_W = 92;
  const X_Q = 630, QCOL = 71, CHIP_W = 66, CHIP_H = 28, CHIP_PITCH = 32.5;
  const DIM = "#586e75";

  function mountMoe(host: HTMLElement, raw: unknown): Player {
    const data = raw as MoeData;
    addStyle("moe-style", MOE_STYLE);
    const T = data.tokens.length, E = data.n_experts;
    const rowY = (t: number): number => TOP + t * PITCH;
    const qBottom = rowY(T - 1) + ROW_H; // the queues stand on the line of the last token
    const qX = (e: number): number => X_Q + e * QCOL;
    const chipY = (slot: number): number => qBottom - (slot + 1) * CHIP_PITCH + (CHIP_PITCH - CHIP_H);

    const svg = el("svg", { viewBox: `0 0 ${MW} ${MH}`, role: "img", "aria-label": "Routing of a batch of tokens through a Mixture of Experts layer" });
    host.appendChild(svg);
    const head = (x: number, anchor: string, text: string): SVGTextElement =>
      el("text", { x, y: 20, fill: "#93a1a1", "font-size": 17, "text-anchor": anchor }, svg, text);
    head(X_TOK, "end", "token");
    head(X_HM + (E * CELL) / 2, "middle", "router probabilities");
    const headGate = head(X_GATE + GATE_W / 2, "middle", "gates");
    head(X_Q + (E * QCOL) / 2, "middle", "expert queues");

    // expert labels, above the heatmap and below the queues
    for (let e = 0; e < E; e++) {
      el("text", { x: X_HM + e * CELL + CELL / 2, y: TOP - 8, fill: PALETTE[e], "font-size": 16, "font-weight": "bold", "text-anchor": "middle" }, svg, `E${e + 1}`);
      el("line", { x1: qX(e) + 1, x2: qX(e) + CHIP_W - 1, y1: qBottom + 3, y2: qBottom + 3, stroke: PALETTE[e], "stroke-width": 3 }, svg);
      el("text", { x: qX(e) + CHIP_W / 2, y: qBottom + 24, fill: PALETTE[e], "font-size": 16, "font-weight": "bold", "text-anchor": "middle" }, svg, `E${e + 1}`);
    }

    // tokens and heatmap cells
    const cells: { rect: SVGRectElement; text: SVGTextElement; ring: SVGRectElement }[][] = [];
    const gateRows: { segs: SVGRectElement[]; labels: SVGTextElement[]; frame: SVGRectElement }[] = [];
    data.tokens.forEach((tok, t) => {
      const y = rowY(t);
      el("text", { x: X_TOK, y: y + ROW_H / 2 + 6, fill: "#eee8d5", "font-size": 18, "text-anchor": "end", "font-family": "monospace" }, svg, tok);
      const row = [];
      for (let e = 0; e < E; e++) {
        const x = X_HM + e * CELL;
        const rect = el("rect", { class: "moe-fill", x: x + 1, y, width: CELL - 2, height: ROW_H, rx: 3, fill: C.accent, "fill-opacity": 0.04 }, svg);
        const ring = el("rect", { class: "moe-fade", x: x + 1, y, width: CELL - 2, height: ROW_H, rx: 3, fill: "none", stroke: "#fdf6e3", "stroke-width": 2.5, "stroke-opacity": 0 }, svg);
        const text = el("text", { class: "moe-fade", x: x + CELL / 2, y: y + ROW_H / 2 + 5, fill: "#eee8d5", "font-size": 14, "text-anchor": "middle", "font-family": "monospace", opacity: 0 }, svg, "");
        row.push({ rect, text, ring });
      }
      cells.push(row);
      const frame = el("rect", { class: "moe-fade", x: X_GATE, y: y + 3, width: GATE_W, height: ROW_H - 6, rx: 3, fill: "rgba(255,255,255,0.05)", stroke: DIM, "stroke-opacity": 0, opacity: 0 }, svg);
      const segs: SVGRectElement[] = [], labels: SVGTextElement[] = [];
      for (let j = 0; j < data.k; j++) {
        segs.push(el("rect", { class: "moe-seg", x: X_GATE, y: y + 3, width: GATE_W, height: ROW_H - 6, rx: 2, fill: C.accent, opacity: 0 }, svg));
        labels.push(el("text", { class: "moe-fade", x: X_GATE, y: y + ROW_H / 2 + 5, fill: "#002b36", "font-size": 13, "font-weight": "bold", "text-anchor": "middle", opacity: 0 }, svg, ""));
      }
      gateRows.push({ segs, labels, frame });
    });

    // capacity line
    const capY = qBottom - data.capacity * CHIP_PITCH + (CHIP_PITCH - CHIP_H) / 2 - 1;
    const capacity = el("g", { class: "moe-fade", opacity: 0 }, svg);
    el("line", { x1: X_Q - 8, x2: qX(E - 1) + CHIP_W + 8, y1: capY, y2: capY, stroke: C.probe, "stroke-width": 2, "stroke-dasharray": "7 5" }, capacity);
    el("text", { x: X_Q - 12, y: capY + 5, fill: C.probe, "font-size": 15, "text-anchor": "end" }, capacity, `C = ${data.capacity}`);

    // the chips of the token slots, one set per scenario; they fly from the heatmap to the queues
    const chips = data.scenarios.map((r) => data.tokens.map((tok, t) => r.chosen[t].map((e, j) => {
      const g = el("g", { class: "moe-move", opacity: 0 }, svg);
      const box = el("rect", { x: 0, y: 0, width: CHIP_W, height: CHIP_H, rx: 5, fill: PALETTE[e], "fill-opacity": 0.9, stroke: "#002b36", "stroke-width": 1 }, g);
      const label = el("text", { x: CHIP_W / 2, y: CHIP_H / 2 + 5, fill: "#002b36", "font-size": 14, "font-weight": "bold", "text-anchor": "middle", "font-family": "monospace" }, g, tok);
      const cross = el("path", { d: `M 6 6 L ${CHIP_W - 6} ${CHIP_H - 6} M ${CHIP_W - 6} 6 L 6 ${CHIP_H - 6}`, stroke: C.miss, "stroke-width": 2.5, opacity: 0 }, g);
      return { g, box, label, cross, e, t, j };
    })).flat());

    const place = (g: SVGGElement, x: number, y: number): void => {
      g.style.transform = `translate(${x}px, ${y}px)`;
    };

    const draw = (i: number): void => {
      const s = data.steps[i];
      const r = data.scenarios[s.scenario];
      const lv = s.level;
      headGate.style.opacity = lv >= 5 ? "1" : "0.35";
      for (let t = 0; t < T; t++) {
        const chosen = r.chosen[t];
        for (let e = 0; e < E; e++) {
          const p = r.probs[t][e];
          const j = chosen.indexOf(e);
          const c = cells[t][e];
          const picked = lv >= 2 && j >= 0;
          c.rect.setAttribute("fill", picked ? PALETTE[e] : C.accent);
          c.rect.setAttribute("fill-opacity", String(lv >= 1 ? (lv >= 2 && !picked ? 0.12 : 0.1 + 0.85 * Math.sqrt(p)) * (picked ? 1 : 0.9) : 0.04));
          c.ring.setAttribute("stroke-opacity", picked ? "1" : "0");
          c.text.textContent = picked ? r.gates[t][j].toFixed(2) : p.toFixed(2).replace(/^0/, "");
          c.text.setAttribute("fill", picked ? "#002b36" : "#eee8d5");
          c.text.setAttribute("font-weight", picked ? "bold" : "normal");
          c.text.setAttribute("opacity", lv >= 1 && (picked || (lv < 2 && p >= 0.1)) ? "1" : "0");
        }
        // gates of the combination: one segment per chosen expert, a dropped slot is greyed out
        const row = gateRows[t];
        row.frame.setAttribute("opacity", lv >= 5 ? "1" : "0");
        let x = X_GATE;
        chosen.forEach((e, j) => {
          const w = r.gates[t][j] * GATE_W;
          const dropped = r.dropped[t][j];
          const seg = row.segs[j];
          seg.setAttribute("x", String(x));
          seg.setAttribute("width", String(Math.max(0, w - 1)));
          seg.setAttribute("fill", dropped ? DIM : PALETTE[e]);
          seg.style.opacity = lv >= 5 ? (dropped ? "0.35" : "1") : "0";
          seg.style.transform = lv >= 5 ? "scaleX(1)" : "scaleX(0)";
          const label = row.labels[j];
          label.setAttribute("x", String(x + w / 2));
          label.textContent = w > 26 ? `E${e + 1}` : "";
          label.setAttribute("fill", dropped ? "#93a1a1" : "#002b36");
          label.setAttribute("opacity", lv >= 5 ? "1" : "0");
          x += w;
        });
      }
      capacity.setAttribute("opacity", lv >= 4 ? "1" : "0");
      chips.forEach((list, sc) => {
        for (const c of list) {
          const here = sc === s.scenario;
          const slot = data.scenarios[sc].slot[c.t][c.j];
          const dropped = data.scenarios[sc].dropped[c.t][c.j];
          if (here && lv >= 3) {
            place(c.g, qX(c.e), chipY(slot));
            c.g.style.opacity = lv >= 4 && dropped ? "0.75" : "1";
          } else {
            place(c.g, X_HM + c.e * CELL + (CELL - CHIP_W) / 2, rowY(c.t) + (ROW_H - CHIP_H) / 2);
            c.g.style.opacity = "0";
          }
          const out = here && lv >= 4 && dropped;
          c.box.setAttribute("fill", out ? "#073642" : PALETTE[c.e]);
          c.box.setAttribute("stroke", out ? C.miss : "#002b36");
          c.box.setAttribute("stroke-dasharray", out ? "5 3" : "none");
          c.box.setAttribute("stroke-width", out ? "2" : "1");
          c.label.setAttribute("fill", out ? "#93a1a1" : "#002b36");
          c.cross.setAttribute("opacity", out ? "0.8" : "0");
        }
      });
    };

    return new Player(host, data.steps, draw);
  }

  views["moe"] = mountMoe;

  // ---------------------------------------------------------------------------------------------------
  // Load of the experts during training: one panel of bars per strategy, one step per checkpoint.

  interface LoadStep extends Step {
    checkpoint: number;
  }

  interface LoadData {
    names: string[]; // one panel per strategy
    steps_trained: number[]; // training step of each checkpoint
    load: number[][][]; // checkpoint x strategy x expert, fractions of the token slots
    ymax: number;
    steps: LoadStep[];
  }

  const LW = 1200, LH = 360, PANEL_W = 350, PANEL_GAP = 55, BASE = 330, BAR_TOP = 70;

  function mountMoeLoad(host: HTMLElement, raw: unknown): Player {
    const data = raw as LoadData;
    addStyle("moe-style", MOE_STYLE);
    const E = data.load[0][0].length;
    const svg = el("svg", { viewBox: `0 0 ${LW} ${LH}`, role: "img", "aria-label": "Load of the experts during training" });
    host.appendChild(svg);
    const counter = el("text", { x: LW / 2, y: 22, fill: "#eee8d5", "font-size": 19, "text-anchor": "middle" }, svg, "");
    const yOf = (f: number): number => BASE - ((BASE - BAR_TOP) * f) / data.ymax;
    const bars: SVGRectElement[][] = [];
    data.names.forEach((name, s) => {
      const x0 = 22 + s * (PANEL_W + PANEL_GAP);
      el("text", { x: x0 + PANEL_W / 2, y: 52, fill: C.accent, "font-size": 19, "font-weight": "bold", "text-anchor": "middle" }, svg, name);
      const uniform = yOf(1 / E);
      el("line", { x1: x0 - 4, x2: x0 + PANEL_W + 4, y1: BASE, y2: BASE, stroke: C.node, "stroke-width": 1 }, svg);
      const bw = PANEL_W / E;
      const row: SVGRectElement[] = [];
      for (let e = 0; e < E; e++) {
        const bar = el("rect", { class: "moe-seg", x: x0 + e * bw + 4, y: BAR_TOP, width: bw - 8, height: BASE - BAR_TOP, rx: 2, fill: PALETTE[e] }, svg);
        bar.style.transformOrigin = "center bottom";
        row.push(bar);
        el("text", { x: x0 + e * bw + bw / 2, y: BASE + 20, fill: PALETTE[e], "font-size": 14, "text-anchor": "middle" }, svg, `E${e + 1}`);
      }
      bars.push(row);
      el("line", { x1: x0 - 4, x2: x0 + PANEL_W + 4, y1: uniform, y2: uniform, stroke: "#fdf6e3", "stroke-width": 1.5, "stroke-dasharray": "6 4" }, svg);
      if (s === 0) {
        el("text", { x: x0 + PANEL_W + 2, y: uniform - 6, fill: "#fdf6e3", "font-size": 13, "text-anchor": "end" }, svg, "uniform 1/E");
      }
    });

    const draw = (i: number): void => {
      const c = data.steps[i].checkpoint;
      counter.textContent = `training step ${data.steps_trained[c]}`;
      data.names.forEach((_, s) => {
        bars[s].forEach((bar, e) => {
          bar.style.transform = `scaleY(${Math.min(1, data.load[c][s][e] / data.ymax)})`;
        });
      });
    };

    return new Player(host, data.steps, draw);
  }

  views["moeload"] = mountMoeLoad;
}
