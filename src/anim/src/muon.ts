// Muon's Newton-Schulz iteration. Left: the image of the unit circle by a 2 x 2 momentum matrix, an
// ellipse whose half-axes are its singular values; the iteration turns it into a circle without moving
// its axes. Right: what the iteration does to the singular values of a larger gradient matrix, through
// the polynomial applied k times. Python computes every step; this view interpolates between them.

namespace Anim {
  interface MuonStep extends Step {
    M: [[number, number], [number, number]]; // the 2 x 2 matrix
    s2: [number, number]; // its singular values
    curve: [number, number][]; // (sigma_in, sigma_out) samples of the map applied so far
    sig: number[]; // singular values of the large matrix, in the order of data.sig0
    label: string; // e.g. "after 3 iterations"
  }

  interface MuonData {
    U: [[number, number], [number, number]]; // left singular vectors of the 2 x 2 matrix (columns)
    sig0: number[]; // singular values of the large matrix, normalized (x positions)
    xmin: number;
    ymax: number;
    steps: MuonStep[];
  }

  const MW = 1500, MH = 560;
  const CX = 270, CY = 280, R = 105; // the unit circle
  const QX0 = 680, QX1 = 1460, QY0 = 40, QY1 = 470; // the panel of singular values

  function mountMuon(host: HTMLElement, raw: unknown): Player {
    const data = raw as MuonData;
    const svg = el("svg", { viewBox: `0 0 ${MW} ${MH}`, role: "img", "aria-label": "Newton-Schulz orthogonalization" });
    host.appendChild(svg);
    const lx = (s: number): number => QX0 + ((Math.log10(s) - Math.log10(data.xmin)) / -Math.log10(data.xmin)) * (QX1 - QX0);
    const ly = (s: number): number => QY1 - (Math.min(s, data.ymax) / data.ymax) * (QY1 - QY0);

    // Left: axes, unit circle, the ellipse and its half-axes
    el("line", { x1: CX - 2.4 * R, x2: CX + 2.4 * R, y1: CY, y2: CY, stroke: "#93a1a1", "stroke-opacity": 0.3 }, svg);
    el("line", { x1: CX, x2: CX, y1: CY - 2.4 * R, y2: CY + 2.4 * R, stroke: "#93a1a1", "stroke-opacity": 0.3 }, svg);
    el("circle", { cx: CX, cy: CY, r: R, fill: "none", stroke: "#eee8d5", "stroke-dasharray": "6 6", "stroke-opacity": 0.7 }, svg);
    el("text", { x: CX + 0.72 * R, y: CY + 0.95 * R, fill: "#eee8d5", "font-size": 18, "fill-opacity": 0.8 }, svg, "unit circle");
    const ellipse = el("path", { fill: "#cb4b16", "fill-opacity": 0.3, stroke: "#cb4b16", "stroke-width": 3 }, svg);
    const axis1 = el("line", { stroke: "#268bd2", "stroke-width": 4, "stroke-linecap": "round" }, svg);
    const axis2 = el("line", { stroke: "#859900", "stroke-width": 4, "stroke-linecap": "round" }, svg);
    const text1 = el("text", { x: 20, y: MH - 50, fill: "#268bd2", "font-size": 21 }, svg);
    const text2 = el("text", { x: 20, y: MH - 20, fill: "#859900", "font-size": 21 }, svg);
    const title = el("text", { x: 20, y: 28, fill: "#eee8d5", "font-size": 22 }, svg);

    // Right: frame, target band, identity, curve, dots
    el("rect", { x: QX0, y: ly(1.2), width: QX1 - QX0, height: ly(0.7) - ly(1.2), fill: "#859900", "fill-opacity": 0.12 }, svg);
    el("line", { x1: QX0, x2: QX1, y1: ly(1), y2: ly(1), stroke: "#859900", "stroke-dasharray": "8 6", "stroke-width": 2 }, svg);
    el("text", { x: QX0 + 10, y: ly(1) - 10, fill: "#859900", "font-size": 18 }, svg, "exact orthogonalization U Vᵀ: every singular value becomes 1");
    el("line", { x1: QX0, x2: QX1, y1: QY1, y2: QY1, stroke: "#93a1a1" }, svg);
    el("line", { x1: QX0, x2: QX0, y1: QY0, y2: QY1, stroke: "#93a1a1" }, svg);
    for (let e = Math.ceil(Math.log10(data.xmin)); e <= 0; e++) {
      const x = lx(10 ** e);
      el("line", { x1: x, x2: x, y1: QY1, y2: QY1 + 6, stroke: "#93a1a1" }, svg);
      el("text", { x, y: QY1 + 28, fill: "#93a1a1", "font-size": 17, "text-anchor": "middle" }, svg, e === 0 ? "1" : `0.${"0".repeat(-e - 1)}1`);
    }
    for (const v of [0, 0.5, 1]) {
      el("text", { x: QX0 - 10, y: ly(v) + 6, fill: "#93a1a1", "font-size": 17, "text-anchor": "end" }, svg, String(v));
    }
    el("text", { x: (QX0 + QX1) / 2, y: QY1 + 56, fill: "#93a1a1", "font-size": 18, "text-anchor": "middle" }, svg, "singular value of the normalized momentum (log scale)");
    el("text", { x: QX0 - 45, y: (QY0 + QY1) / 2, fill: "#93a1a1", "font-size": 18, "text-anchor": "middle", transform: `rotate(-90 ${QX0 - 45} ${(QY0 + QY1) / 2})` }, svg, "after the iterations");
    const curve = el("path", { fill: "none", stroke: "#cb4b16", "stroke-width": 3 }, svg);
    const dots = data.sig0.map(() => el("circle", { r: 4.5, fill: "#268bd2", stroke: "#fdf6e3", "stroke-width": 1 }, svg));
    const label = el("text", { x: QX1, y: QY0 - 10, fill: "#eee8d5", "font-size": 21, "text-anchor": "end" }, svg);

    const [[u11, u12], [u21, u22]] = data.U;
    let current: MuonStep | null = null;
    let anim = 0;

    const render = (M: number[][], s2: number[], cv: [number, number][], sig: number[]): void => {
      const pts: string[] = [];
      for (let k = 0; k <= 96; k++) {
        const t = (2 * Math.PI * k) / 96;
        const x = M[0][0] * Math.cos(t) + M[0][1] * Math.sin(t);
        const y = M[1][0] * Math.cos(t) + M[1][1] * Math.sin(t);
        pts.push(`${(CX + R * x).toFixed(1)} ${(CY - R * y).toFixed(1)}`);
      }
      ellipse.setAttribute("d", `M ${pts.join(" L ")} Z`);
      const ax = (line: SVGLineElement, ux: number, uy: number, s: number): void => {
        line.setAttribute("x1", String(CX)); line.setAttribute("y1", String(CY));
        line.setAttribute("x2", (CX + R * s * ux).toFixed(1)); line.setAttribute("y2", (CY - R * s * uy).toFixed(1));
      };
      ax(axis1, u11, u21, s2[0]);
      ax(axis2, u12, u22, s2[1]);
      text1.textContent = `σ₁ = ${s2[0].toFixed(2)}`;
      text2.textContent = `σ₂ = ${s2[1].toFixed(s2[1] < 0.1 ? 3 : 2)}`;
      curve.setAttribute("d", "M " + cv.map(([a, b]) => `${lx(a).toFixed(1)} ${ly(b).toFixed(1)}`).join(" L "));
      dots.forEach((dot, k) => {
        dot.setAttribute("cx", lx(data.sig0[k]).toFixed(1));
        dot.setAttribute("cy", ly(sig[k]).toFixed(1));
      });
    };

    const lerp = (a: number, b: number, u: number): number => a + u * (b - a);

    const draw = (i: number): void => {
      cancelAnimationFrame(anim);
      const s = data.steps[i];
      title.textContent = s.label;
      label.textContent = "";
      const from = current;
      current = s;
      if (!from) {
        render(s.M, s.s2, s.curve, s.sig);
        return;
      }
      const start = performance.now();
      const tick = (now: number): void => {
        const u = Math.min(1, (now - start) / 900);
        const e = u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2;
        const M = [0, 1].map((r) => [0, 1].map((c) => lerp(from.M[r][c], s.M[r][c], e)));
        const s2 = [0, 1].map((k) => lerp(from.s2[k], s.s2[k], e));
        const cv = s.curve.map(([a, b], k): [number, number] => [a, lerp(from.curve[k][1], b, e)]);
        const sig = s.sig.map((v, k) => lerp(from.sig[k], v, e));
        render(M, s2, cv, sig);
        if (u < 1) {
          anim = requestAnimationFrame(tick);
        }
      };
      anim = requestAnimationFrame(tick);
    };

    return new Player(host, data.steps, draw);
  }

  views["muon"] = mountMuon;
}
