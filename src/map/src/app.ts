// The interactive map: a step view (one question at a time, with the answers given so far)
// and an overview of the whole DAG (key M), in the spirit of a Flides overview, with the path
// highlighted. Clicking an earlier answer goes back to its question; clicking a node of the
// overview jumps to it, keeping the answers when the node lies ahead of the current one.
//
// A third view (key C) compares all the methods side by side, in a table with filters.
//
// The state lives in the URL hash (#path=labels/humans/imitate&p=lora&v=compare), so that the
// browser's Back button works and a position can be linked from the slides.

declare const dagre: any;
declare const katex: any;
declare function renderMathInElement(el: HTMLElement, options: object): void;

namespace MapApp {
  type Params = "full" | "lora" | "qlora";
  type View = "step" | "compare";
  type DataKind = "offline" | "online" | "none";
  type Density = "dense" | "sparse";

  interface Step {
    q: string; // question id
    a: string; // answer id
  }

  interface Box {
    x: number;
    y: number;
    w: number;
    h: number;
  }

  interface Edge {
    from: string;
    to: string;
    labels: string[];
    points: { x: number; y: number }[];
  }

  interface Layout {
    nodes: Map<string, Box>;
    edges: Edge[];
    width: number;
    height: number;
  }

  const Q = new Map(MapData.questions.map((q) => [q.id, q] as [string, MapData.Question]));
  const M = new Map(MapData.methods.map((m) => [m.id, m] as [string, MapData.Method]));
  const C = new Map(MapData.components.map((c) => [c.id, c] as [string, MapData.Component]));

  let path: Step[] = [];
  let params: Params = "full";
  const memory = new Map<string, string>(); // last answer given to each question
  let layout: Layout | null = null;
  let direction: "forward" | "back" = "forward";
  let view: View = "step";

  // Filters of the compare view: within a facet, a method matches any selected value; across
  // facets, it must match all of them. An empty facet keeps every method.
  const filters = {
    family: new Set<MapData.Family>(),
    data: new Set<DataKind>(),
    density: new Set<Density>(),
  };
  const expanded = new Set<string>(); // methods whose details are open in the compare view

  // ------------------------------------------------------------------ graph helpers

  function answer(step: Step): MapData.Answer {
    const q = Q.get(step.q)!;
    return q.answers.find((a) => a.id === step.a)!;
  }

  function current(): string {
    return path.length ? answer(path[path.length - 1]).to : MapData.root;
  }

  function successors(id: string): MapData.Answer[] {
    const q = Q.get(id);
    return q ? q.answers : [];
  }

  function reachableFrom(id: string): Set<string> {
    const seen = new Set<string>([id]);
    const stack = [id];
    while (stack.length) {
      for (const a of successors(stack.pop()!)) {
        if (!seen.has(a.to)) {
          seen.add(a.to);
          stack.push(a.to);
        }
      }
    }
    return seen;
  }

  // Shortest list of steps from `start` to `target` (breadth-first), preferring remembered answers.
  function route(start: string, target: string): Step[] | null {
    const parent = new Map<string, Step>();
    const queue = [start];
    const seen = new Set([start]);
    while (queue.length) {
      const id = queue.shift()!;
      if (id === target) break;
      const answers = successors(id).slice();
      const remembered = memory.get(id);
      answers.sort((x, y) => Number(y.id === remembered) - Number(x.id === remembered));
      for (const a of answers) {
        if (!seen.has(a.to)) {
          seen.add(a.to);
          parent.set(a.to, { q: id, a: a.id });
          queue.push(a.to);
        }
      }
    }
    if (!seen.has(target)) return null;
    const steps: Step[] = [];
    for (let id = target; id !== start; id = parent.get(id)!.q) steps.unshift(parent.get(id)!);
    return steps;
  }

  function nodesOnPath(): string[] {
    return [MapData.root, ...path.map((s) => answer(s).to)];
  }

  function check(): void {
    for (const q of MapData.questions) {
      for (const a of q.answers) {
        if (!Q.has(a.to) && !M.has(a.to)) console.error(`${q.id}.${a.id}: unknown target ${a.to}`);
        if (a.component && !C.has(a.component)) console.error(`${q.id}.${a.id}: unknown component ${a.component}`);
      }
    }
    const reach = reachableFrom(MapData.root);
    for (const id of [...Q.keys(), ...M.keys()]) if (!reach.has(id)) console.error(`${id} is not reachable`);
    for (const m of MapData.methods) {
      const steps = m.path ? parsePath(m.path.split("/")) : [];
      if (m.path && (!steps.length || answer(steps[steps.length - 1]).to !== m.id)) console.error(`${m.id}: bad path ${m.path}`);
    }
  }

  // ------------------------------------------------------------------ state and URL

  function writeHash(replace = false): void {
    const parts = [`path=${path.map((s) => s.a).join("/")}`];
    if (params !== "full") parts.push(`p=${params}`);
    if (view === "compare") parts.push("v=compare");
    const hash = "#" + parts.join("&");
    if (hash === location.hash) return;
    if (replace) history.replaceState(null, "", hash);
    else history.pushState(null, "", hash);
  }

  // Steps from the root along a list of answer ids, stopping at the first one that does not fit.
  function parsePath(ids: string[]): Step[] {
    const steps: Step[] = [];
    let id = MapData.root;
    for (const a of ids) {
      const q = Q.get(id);
      const ans = q && q.answers.find((x) => x.id === a);
      if (!q || !ans) break;
      steps.push({ q: id, a });
      id = ans.to;
    }
    return steps;
  }

  // The path shown for a method in the compare view: the current one if the method is the current
  // node, otherwise its typical path, otherwise the shortest one.
  function methodPath(id: string): Step[] {
    if (id === current()) return path;
    const m = M.get(id)!;
    if (m.path) {
      const steps = parsePath(m.path.split("/"));
      if (steps.length && answer(steps[steps.length - 1]).to === id) return steps;
      console.error(`${id}: the path ${m.path} does not lead to the method`);
    }
    return route(MapData.root, id) || [];
  }

  function readHash(): void {
    const args = new URLSearchParams(location.hash.slice(1));
    path = parsePath((args.get("path") || "").split("/").filter((x) => x));
    for (const s of path) memory.set(s.q, s.a);
    const p = args.get("p");
    params = p === "lora" || p === "qlora" ? p : "full";
    view = args.get("v") === "compare" ? "compare" : "step";
  }

  function choose(answerId: string): void {
    const id = current();
    const q = Q.get(id);
    if (!q || !q.answers.some((a) => a.id === answerId)) return;
    path.push({ q: id, a: answerId });
    memory.set(id, answerId);
    direction = "forward";
    view = "step";
    writeHash();
    render();
  }

  function goBackTo(index: number): void {
    if (index < 0 || index >= path.length) return;
    path = path.slice(0, index);
    direction = "back";
    view = "step";
    writeHash();
    render();
  }

  function restart(): void {
    if (!path.length && view === "step") return;
    path = [];
    direction = "back";
    view = "step";
    writeHash();
    render();
  }

  function setParams(p: Params): void {
    params = p;
    writeHash(true);
    renderParams();
  }

  // Jump to any node from the overview.
  function jumpTo(id: string): void {
    const onPath = nodesOnPath().indexOf(id);
    const here = current();
    if (id === here && view === "step") return;
    view = "step";
    if (id === here) {
      // only the view changes
    } else if (onPath >= 0) {
      path = path.slice(0, onPath);
      direction = "back";
    } else {
      const ahead = route(here, id);
      if (ahead) {
        path = path.concat(ahead);
        direction = "forward";
      } else {
        path = route(MapData.root, id) || [];
        direction = "forward";
        toast("The path was filled in with the shortest route from the start.");
      }
      for (const s of path) memory.set(s.q, s.a);
    }
    writeHash();
    render();
  }

  function setView(v: View): void {
    if (v === view) return;
    view = v;
    direction = "forward";
    writeHash();
    render();
    window.scrollTo(0, 0);
  }

  // From the compare view: open a method with the path shown in its details.
  function openMethod(id: string): void {
    path = methodPath(id);
    for (const s of path) memory.set(s.q, s.a);
    direction = "forward";
    view = "step";
    writeHash();
    render();
    window.scrollTo(0, 0);
  }

  // ------------------------------------------------------------------ text helpers

  function esc(s: string): string {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  // Escaped text with **bold**; $...$ is left for KaTeX.
  function rich(s: string): string {
    return esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  }

  function typeset(el: HTMLElement): void {
    if (typeof renderMathInElement === "function") {
      renderMathInElement(el, { delimiters: [{ left: "$", right: "$", display: false }], throwOnError: false });
    }
    el.querySelectorAll<HTMLElement>("[data-tex]").forEach((f) => {
      const tex = f.dataset.tex || "";
      if (typeof katex !== "undefined") katex.render(tex, f, { displayMode: true, throwOnError: false });
      else f.textContent = tex;
    });
  }

  function refsHtml(refs: MapData.Ref[]): string {
    return refs.map((r) => `<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.label)}</a>`).join("");
  }

  function slideLink(anchor: string, label: string): string {
    return `<a class="slide-link" href="05_post_training.html#/${esc(anchor)}" target="_blank" rel="noopener">${esc(label)}</a>`;
  }

  let toastTimer = 0;
  function toast(text: string): void {
    const el = document.getElementById("toast")!;
    el.textContent = text;
    el.classList.add("show");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => el.classList.remove("show"), 3500);
  }

  // ------------------------------------------------------------------ step view

  function render(): void {
    const comparing = view === "compare";
    document.getElementById("step-view")!.hidden = comparing;
    document.getElementById("compare")!.hidden = !comparing;
    document.getElementById("btn-compare")!.classList.toggle("on", comparing);
    if (comparing) {
      renderCompare();
      (document.getElementById("btn-back") as HTMLButtonElement).disabled = false;
      return;
    }
    renderTrail();
    renderCard();
    if (layout) {
      updateMap(document.getElementById("minimap-svg") as unknown as SVGSVGElement);
      updateMap(document.getElementById("overview-svg") as unknown as SVGSVGElement);
    }
    (document.getElementById("btn-back") as HTMLButtonElement).disabled = !path.length;
  }

  function renderTrail(): void {
    const trail = document.getElementById("trail")!;
    if (!path.length) {
      trail.innerHTML = `<span class="trail-empty">Your answers will appear here: click one to change it.</span>`;
    } else {
      trail.innerHTML = path
        .map((s, i) => {
          const q = Q.get(s.q)!;
          return `<button class="crumb" data-i="${i}" title="Change this answer"><span class="crumb-q">${esc(q.short)}</span><span class="crumb-a">${rich(answer(s).label)}</span></button>`;
        })
        .join("");
      trail.querySelectorAll<HTMLButtonElement>(".crumb").forEach((b) =>
        b.addEventListener("click", () => goBackTo(Number(b.dataset.i)))
      );
    }
    const tags: string[] = [];
    for (const s of path) for (const t of answer(s).tags || []) if (!tags.includes(t)) tags.push(t);
    document.getElementById("tags")!.innerHTML = tags.map((t) => `<span class="tag">${esc(t)}</span>`).join("");
    typeset(trail);
  }

  function renderCard(): void {
    const card = document.getElementById("card")!;
    const id = current();
    const q = Q.get(id);
    card.className = `card enter-${direction}`;
    if (q) {
      const previous = memory.get(id);
      card.classList.add("question");
      card.innerHTML = `
        <div class="kicker">Question ${path.length + 1}</div>
        <h1>${rich(q.text)}</h1>
        <p class="help">${rich(q.help)}</p>
        <ol class="answers">
          ${q.answers
            .map((a, i) => {
              const m = M.get(a.to);
              const dest = m ? `<span class="dest fam-${m.family}">${esc(m.short)}</span>` : "";
              return `<li><button class="answer${a.id === previous ? " previous" : ""}" data-a="${a.id}">
                <span class="key">${i + 1}</span>
                <span class="answer-text"><span class="answer-label">${rich(a.label)}</span>${a.hint ? `<span class="answer-hint">${rich(a.hint)}</span>` : ""}</span>
                ${dest}
              </button></li>`;
            })
            .join("")}
        </ol>`;
      card.querySelectorAll<HTMLButtonElement>(".answer").forEach((b) =>
        b.addEventListener("click", () => choose(b.dataset.a!))
      );
    } else {
      renderMethod(card, M.get(id)!);
    }
    typeset(card);
    void card.offsetWidth; // restart the entrance animation
  }

  function renderMethod(card: HTMLElement, m: MapData.Method): void {
    const keys = new Set(path.map((s) => `${s.q}.${s.a}`));
    keys.add(`method:${m.id}`);
    const comps = path.map((s) => answer(s).component).filter((c): c is string => !!c).map((c) => C.get(c)!);
    const recipes = MapData.recipes.filter((r) => r.when.every((k) => keys.has(k)));
    const grain = comps.find((c) => c.grain)?.grain || m.profile.grain;
    const signal = comps.length ? comps.map((c) => c.name).join(", ") : m.profile.signal;
    const points = m.id === "testTime" ? comps.filter((c) => c.search).map((c) => c.search).concat(m.points) : m.points;
    const title = comps.length ? `${esc(m.name)}<span class="with"> with ${comps.map((c) => esc(c.short)).join(" and ")}</span>` : esc(m.name);

    card.classList.add("method", `fam-${m.family}`);
    card.innerHTML = `
      <div class="kicker"><span class="dot fam-${m.family}"></span>Method · ${esc(MapData.familyNames[m.family])}</div>
      <h1>${title}</h1>
      ${recipes.map((r) => `<p class="recipe">${rich(r.text)}</p>`).join("")}
      <div class="method-grid">
        <div class="method-main">
          <p class="summary">${rich(m.summary)}</p>
          ${m.formula ? `<div class="formula" data-tex="${esc(m.formula)}"></div>` : ""}
          <ul class="points">${points.map((p) => `<li>${rich(p)}</li>`).join("")}</ul>
          ${comps
            .map(
              (c) => `<div class="component">
                <h2>${esc(c.name)}</h2>
                <p>${rich(c.summary)}</p>
                ${c.formula ? `<div class="formula small" data-tex="${esc(c.formula)}"></div>` : ""}
                <div class="refs">${refsHtml(c.refs)}${slideLink(c.slide, "Slide")}</div>
              </div>`
            )
            .join("")}
        </div>
        <div class="method-side">
          <table class="profile">
            <tr><th>Signal</th><td>${rich(signal)}</td></tr>
            <tr><th>Data</th><td>${rich(m.profile.data)}</td></tr>
            <tr><th>Answers</th><td>${rich(m.profile.answers)}</td></tr>
            <tr><th>Grain</th><td>${rich(grain)}</td></tr>
            <tr><th>In memory</th><td>${rich(m.models)}</td></tr>
          </table>
          ${m.lora === "none" ? "" : `<div class="params" id="params"></div>`}
          <div class="refs">${refsHtml(m.refs)}${slideLink(m.slide, "Slide")}</div>
          <button class="compare-link" title="All the methods side by side (C)">Compare with the other methods</button>
        </div>
      </div>`;
    card.querySelector(".compare-link")!.addEventListener("click", () => setView("compare"));
    renderParams();
  }

  function renderParams(): void {
    const el = document.getElementById("params");
    const m = M.get(current());
    if (!el || !m) return;
    const options: [Params, string][] = [
      ["full", "Full fine-tuning"],
      ["lora", "LoRA"],
      ["qlora", "QLoRA"],
    ];
    el.innerHTML = `
      <div class="params-title">Which parameters do you train?</div>
      <div class="params-options">${options
        .map(([p, label], i) => `<button data-p="${p}" class="${p === params ? "on" : ""}"><span class="key">${i + 1}</span>${label}</button>`)
        .join("")}</div>
      <p class="params-note">${rich(MapData.loraNotes[params][m.lora])}</p>
      <div class="refs">${refsHtml(MapData.loraRefs)}${slideLink("lora-in-rl", "Slide")}</div>`;
    el.querySelectorAll<HTMLButtonElement>("button").forEach((b) =>
      b.addEventListener("click", () => setParams(b.dataset.p as Params))
    );
    typeset(el);
  }

  // ------------------------------------------------------------------ compare view

  const familyOrder: MapData.Family[] = ["labels", "teacher", "self", "prefs", "rl", "inference"];
  const dataNames: [DataKind, string][] = [
    ["offline", "offline"],
    ["online", "online"],
    ["none", "no training"],
  ];
  const densityNames: [Density, string][] = [
    ["dense", "a target at every token"],
    ["sparse", "one score per answer"],
  ];

  function matches(m: MapData.Method): boolean {
    const f = filters;
    if (f.family.size && !f.family.has(m.family)) return false;
    if (f.data.size) {
      const d = m.axes.data;
      const ok = d === "both" ? f.data.has("offline") || f.data.has("online") : f.data.has(d);
      if (!ok) return false;
    }
    if (f.density.size && !f.density.has(m.axes.dense ? "dense" : "sparse")) return false;
    return true;
  }

  function chips<T extends string>(facet: string, set: Set<T>, options: [T, string][], cls?: (v: T) => string): string {
    return options
      .map(([v, label]) => {
        const extra = cls ? ` ${cls(v)}` : "";
        return `<button class="chip${set.has(v) ? " on" : ""}${extra}" data-facet="${facet}" data-v="${v}" aria-pressed="${set.has(v)}">${cls ? `<span class="dot"></span>` : ""}${esc(label)}</button>`;
      })
      .join("");
  }

  function pathHtml(id: string): string {
    const steps = methodPath(id);
    return `<ol class="cmp-path">${steps
      .map((s) => `<li><span class="crumb-q">${esc(Q.get(s.q)!.short)}</span> ${rich(answer(s).label)}</li>`)
      .join("")}</ol>`;
  }

  function renderCompare(): void {
    const el = document.getElementById("compare")!;
    const here = current();
    const shown = MapData.methods.filter(matches);
    const any = filters.family.size + filters.data.size + filters.density.size > 0;
    const head = `<tr><th>Method</th><th>Signal</th><th>Data</th><th>Answers</th><th>Grain</th><th>In memory</th></tr>`;
    const groups = familyOrder
      .map((fam) => {
        const rows = shown.filter((m) => m.family === fam);
        if (!rows.length) return "";
        return `<tbody class="fam-${fam}">
          <tr class="cmp-group"><th colspan="6"><span class="dot"></span>${esc(MapData.familyNames[fam])}</th></tr>
          ${rows.map((m) => rowHtml(m, m.id === here)).join("")}
        </tbody>`;
      })
      .join("");
    el.innerHTML = `
      <div class="kicker">${shown.length} of ${MapData.methods.length} methods</div>
      <h1>Compare the methods</h1>
      <p class="help">Every method of the map, side by side. Click a row for its formula and for the answers that lead to it in the map. A method must match every filter; within a filter, any of the selected values.</p>
      <div class="filters">
        <div class="filter"><span class="filter-name">Family</span>${chips("family", filters.family, familyOrder.map((f) => [f, MapData.familyNames[f]] as [MapData.Family, string]), (f) => `fam-${f}`)}</div>
        <div class="filter"><span class="filter-name">Data</span>${chips("data", filters.data, dataNames)}</div>
        <div class="filter"><span class="filter-name">Signal</span>${chips("density", filters.density, densityNames)}</div>
        <button class="chip clear"${any ? "" : " disabled"}>Clear the filters</button>
      </div>
      ${shown.length
        ? `<div class="cmp-wrap"><table class="cmp"><thead>${head}</thead>${groups}</table></div>`
        : `<p class="cmp-empty">No method matches all the filters.</p>`}`;

    el.querySelectorAll<HTMLButtonElement>(".chip[data-facet]").forEach((b) =>
      b.addEventListener("click", () => {
        const set = filters[b.dataset.facet as keyof typeof filters] as Set<string>;
        const v = b.dataset.v!;
        if (set.has(v)) set.delete(v);
        else set.add(v);
        renderCompare();
      })
    );
    el.querySelector(".chip.clear")!.addEventListener("click", () => {
      filters.family.clear();
      filters.data.clear();
      filters.density.clear();
      renderCompare();
    });
    el.querySelectorAll<HTMLTableRowElement>("tr.cmp-row").forEach((r) =>
      r.addEventListener("click", (ev) => {
        if ((ev.target as HTMLElement).closest("a")) return;
        const id = r.dataset.m!;
        if (expanded.has(id)) expanded.delete(id);
        else expanded.add(id);
        renderCompare();
      })
    );
    el.querySelectorAll<HTMLTableRowElement>("tr.cmp-row").forEach((r) =>
      r.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          r.click();
        }
      })
    );
    el.querySelectorAll<HTMLButtonElement>(".open-method").forEach((b) =>
      b.addEventListener("click", () => openMethod(b.dataset.m!))
    );
    typeset(el);
  }

  function rowHtml(m: MapData.Method, isHere: boolean): string {
    const here = current();
    const id = m.id;
    const open = expanded.has(m.id);
    const cell = (label: string, html: string) => `<td data-label="${label}">${html}</td>`;
    const row = `<tr class="cmp-row fam-${m.family}${open ? " open" : ""}${isHere ? " here" : ""}" data-m="${m.id}" tabindex="0" aria-expanded="${open}">
      <td class="cmp-name"><span class="cmp-short">${esc(m.short)}</span>${m.short !== m.name ? `<span class="cmp-full">${esc(m.name)}</span>` : ""}${isHere ? `<span class="cmp-here">current method</span>` : ""}</td>
      ${cell("Signal", rich(m.profile.signal))}
      ${cell("Data", rich(m.profile.data))}
      ${cell("Answers", rich(m.profile.answers))}
      ${cell("Grain", rich(m.profile.grain))}
      ${cell("In memory", rich(m.models))}
    </tr>`;
    if (!open) return row;
    return (
      row +
      `<tr class="cmp-detail fam-${m.family}"><td colspan="6">
        <div class="cmp-detail-grid">
          <div>
            <p class="summary">${rich(m.summary)}</p>
            ${m.formula ? `<div class="formula small" data-tex="${esc(m.formula)}"></div>` : ""}
            <div class="refs">${refsHtml(m.refs)}${slideLink(m.slide, "Slide")}</div>
          </div>
          <div>
            <div class="params-title">${id === here ? "Your answers" : "Answers that lead to it"}</div>
            ${pathHtml(m.id)}
            <button class="primary open-method" data-m="${m.id}">Open in the map</button>
          </div>
        </div>
      </td></tr>`
    );
  }

  // ------------------------------------------------------------------ the map

  function textWidth(text: string, font: string): number {
    const ctx = document.createElement("canvas").getContext("2d")!;
    ctx.font = font;
    return ctx.measureText(text).width;
  }

  function label(id: string): string {
    return Q.get(id)?.short || M.get(id)!.short;
  }

  function computeLayout(): Layout {
    const g = new dagre.graphlib.Graph();
    g.setGraph({ rankdir: "TB", nodesep: 22, ranksep: 46, edgesep: 12, marginx: 24, marginy: 24 });
    g.setDefaultEdgeLabel(() => ({}));
    for (const id of [...Q.keys(), ...M.keys()]) {
      const font = Q.has(id) ? "600 15px Lato, sans-serif" : "700 15px Lato, sans-serif";
      g.setNode(id, { width: Math.ceil(textWidth(label(id), font)) + 30, height: 34 });
    }
    const merged = new Map<string, string[]>();
    for (const q of MapData.questions) {
      for (const a of q.answers) {
        const key = `${q.id}>${a.to}`;
        merged.set(key, (merged.get(key) || []).concat(a.label));
      }
    }
    for (const key of merged.keys()) {
      const [from, to] = key.split(">");
      g.setEdge(from, to);
    }
    dagre.layout(g);
    const nodes = new Map<string, Box>();
    for (const id of g.nodes()) {
      const n = g.node(id);
      nodes.set(id, { x: n.x - n.width / 2, y: n.y - n.height / 2, w: n.width, h: n.height });
    }
    const edges: Edge[] = [];
    for (const [key, labels] of merged) {
      const [from, to] = key.split(">");
      edges.push({ from, to, labels, points: g.edge(from, to).points });
    }
    const graph = g.graph();
    return { nodes, edges, width: graph.width, height: graph.height };
  }

  function curve(points: { x: number; y: number }[]): string {
    let d = `M${points[0].x},${points[0].y}`;
    for (let i = 1; i < points.length - 1; i++) {
      const p = points[i];
      const n = points[i + 1];
      d += ` Q${p.x},${p.y} ${(p.x + n.x) / 2},${(p.y + n.y) / 2}`;
    }
    const last = points[points.length - 1];
    return d + ` L${last.x},${last.y}`;
  }

  const SVG_NS = "http://www.w3.org/2000/svg";

  function svgEl<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>): SVGElementTagNameMap[K] {
    const el = document.createElementNS(SVG_NS, tag);
    for (const k of Object.keys(attrs)) el.setAttribute(k, String(attrs[k]));
    return el;
  }

  // Height of the band below the graph that says that LoRA applies to every method.
  const BAND = 64;

  function drawMap(svg: SVGSVGElement, interactive: boolean): void {
    const L = layout!;
    svg.innerHTML = "";
    const defs = svgEl("defs", {});
    const marker = svgEl("marker", { id: `${svg.id}-arrow`, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 9, markerHeight: 9, markerUnits: "userSpaceOnUse", orient: "auto-start-reverse" });
    marker.appendChild(svgEl("path", { d: "M0,0 L10,5 L0,10 z", class: "arrow" }));
    defs.appendChild(marker);
    svg.appendChild(defs);

    const edges = svgEl("g", { class: "edges" });
    for (const e of L.edges) {
      const p = svgEl("path", { d: curve(e.points), class: "edge", "data-from": e.from, "data-to": e.to, "marker-end": `url(#${svg.id}-arrow)` });
      if (interactive) {
        const t = svgEl("title", {});
        t.textContent = e.labels.join("\n");
        p.appendChild(t);
      }
      edges.appendChild(p);
    }
    svg.appendChild(edges);

    const nodes = svgEl("g", { class: "nodes" });
    for (const [id, b] of L.nodes) {
      const m = M.get(id);
      const g = svgEl("g", { class: `node ${m ? `method fam-${m.family}` : "question"}`, "data-node": id, transform: `translate(${b.x},${b.y})` });
      g.appendChild(svgEl("rect", { width: b.w, height: b.h, rx: m ? 17 : 6 }));
      const t = svgEl("text", { x: b.w / 2, y: b.h / 2 + 1, "dominant-baseline": "middle", "text-anchor": "middle" });
      t.textContent = label(id);
      g.appendChild(t);
      if (interactive) {
        const tip = svgEl("title", {});
        tip.textContent = m ? m.name : Q.get(id)!.text;
        g.appendChild(tip);
        g.addEventListener("click", (ev) => {
          ev.stopPropagation();
          if (dragged) return;
          closeOverview(id);
        });
      }
      nodes.appendChild(g);
    }
    svg.appendChild(nodes);

    // LoRA is orthogonal to the choice of the method: one band for all of them.
    const band = svgEl("g", { class: "band", transform: `translate(24,${L.height + 8})` });
    band.appendChild(svgEl("rect", { width: L.width - 48, height: BAND - 24, rx: 8 }));
    const bt = svgEl("text", { x: (L.width - 48) / 2, y: (BAND - 24) / 2 + 1, "dominant-baseline": "middle", "text-anchor": "middle" });
    bt.textContent = "For every trained method: full fine-tuning, LoRA or QLoRA";
    band.appendChild(bt);
    svg.appendChild(band);
  }

  function updateMap(svg: SVGSVGElement | null): void {
    if (!svg || !layout) return;
    const onPath = nodesOnPath();
    const here = current();
    const ahead = reachableFrom(here);
    const pathEdges = new Set(path.map((s) => `${s.q}>${answer(s).to}`));
    svg.querySelectorAll<SVGGElement>(".node").forEach((g) => {
      const id = g.dataset.node!;
      g.classList.toggle("on-path", onPath.includes(id));
      g.classList.toggle("current", id === here);
      g.classList.toggle("ahead", ahead.has(id) && id !== here);
      g.classList.toggle("dim", !ahead.has(id) && !onPath.includes(id));
    });
    svg.querySelectorAll<SVGPathElement>(".edge").forEach((e) => {
      const key = `${e.dataset.from}>${e.dataset.to}`;
      e.classList.toggle("on-path", pathEdges.has(key));
      e.classList.toggle("ahead", ahead.has(e.dataset.from!) && !pathEdges.has(key));
    });
  }

  // ------------------------------------------------------------------ overview: pan, zoom, animation

  let vb: Box = { x: 0, y: 0, w: 100, h: 100 };
  let dragged = false;
  let animation = 0;

  function overviewSvg(): SVGSVGElement {
    return document.getElementById("overview-svg") as unknown as SVGSVGElement;
  }

  function setViewBox(b: Box): void {
    vb = b;
    overviewSvg().setAttribute("viewBox", `${b.x} ${b.y} ${b.w} ${b.h}`);
  }

  // A view box of the aspect ratio of the screen around the box `b`, with a margin.
  function frame(b: Box, margin: number): Box {
    const rect = overviewSvg().getBoundingClientRect();
    const ratio = rect.width / Math.max(rect.height, 1);
    let w = b.w + 2 * margin;
    let h = b.h + 2 * margin;
    if (w / h > ratio) h = w / ratio;
    else w = h * ratio;
    return { x: b.x + b.w / 2 - w / 2, y: b.y + b.h / 2 - h / 2, w, h };
  }

  function fitAll(): Box {
    const L = layout!;
    return frame({ x: 0, y: 0, w: L.width, h: L.height + BAND }, 10);
  }

  function nodeFrame(id: string): Box {
    const b = layout!.nodes.get(id)!;
    return frame({ x: b.x - 120, y: b.y - 60, w: b.w + 240, h: b.h + 120 }, 0);
  }

  function animateTo(target: Box, ms: number, done?: () => void): void {
    window.cancelAnimationFrame(animation);
    const start = { ...vb };
    const t0 = performance.now();
    const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
    const tick = (now: number) => {
      const t = Math.min(1, (now - t0) / ms);
      const k = ease(t);
      setViewBox({
        x: start.x + (target.x - start.x) * k,
        y: start.y + (target.y - start.y) * k,
        w: start.w + (target.w - start.w) * k,
        h: start.h + (target.h - start.h) * k,
      });
      if (t < 1) animation = window.requestAnimationFrame(tick);
      else if (done) done();
    };
    animation = window.requestAnimationFrame(tick);
  }

  let closing: number[] = [];

  function overviewOpen(): boolean {
    return !document.getElementById("overview")!.hidden;
  }

  function openOverview(): void {
    if (!layout) {
      toast("The map needs the dagre library, which could not be loaded.");
      return;
    }
    const el = document.getElementById("overview")!;
    closing.forEach((t) => window.clearTimeout(t));
    closing = [];
    el.hidden = false;
    updateMap(overviewSvg());
    setViewBox(nodeFrame(current()));
    void el.offsetWidth; // apply the hidden state first, so that the fade-in runs
    el.classList.add("visible");
    animateTo(fitAll(), 700);
  }

  // Timers rather than animation frames end the closing: a page in the background gets no
  // frames, and the overlay must never stay in front of the page, invisible.
  function closeOverview(target?: string): void {
    const el = document.getElementById("overview")!;
    const ms = target ? 550 : 450;
    if (target) jumpTo(target);
    animateTo(nodeFrame(target || current()), ms);
    closing = [
      window.setTimeout(() => el.classList.remove("visible"), ms),
      window.setTimeout(() => (el.hidden = true), ms + 250),
    ];
  }

  function setupPanZoom(): void {
    const svg = overviewSvg();
    svg.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        window.cancelAnimationFrame(animation);
        const rect = svg.getBoundingClientRect();
        const px = vb.x + ((ev.clientX - rect.left) / rect.width) * vb.w;
        const py = vb.y + ((ev.clientY - rect.top) / rect.height) * vb.h;
        const k = Math.exp(ev.deltaY * 0.0015);
        const w = Math.min(Math.max(vb.w * k, 200), layout!.width * 3);
        const s = w / vb.w;
        setViewBox({ x: px - (px - vb.x) * s, y: py - (py - vb.y) * s, w, h: vb.h * s });
      },
      { passive: false }
    );
    let start: { x: number; y: number; vb: Box } | null = null;
    svg.addEventListener("pointerdown", (ev) => {
      start = { x: ev.clientX, y: ev.clientY, vb: { ...vb } };
      dragged = false;
    });
    window.addEventListener("pointermove", (ev) => {
      if (!start) return;
      const rect = svg.getBoundingClientRect();
      const dx = ((ev.clientX - start.x) / rect.width) * start.vb.w;
      const dy = ((ev.clientY - start.y) / rect.height) * start.vb.h;
      if (Math.abs(ev.clientX - start.x) + Math.abs(ev.clientY - start.y) > 4) {
        if (!dragged) svg.setPointerCapture(ev.pointerId);
        dragged = true;
      }
      if (dragged) setViewBox({ ...start.vb, x: start.vb.x - dx, y: start.vb.y - dy });
    });
    window.addEventListener("pointerup", () => {
      start = null;
      window.setTimeout(() => (dragged = false), 0);
    });
  }

  // ------------------------------------------------------------------ setup

  function onKey(ev: KeyboardEvent): void {
    if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    const key = ev.key.toLowerCase();
    if (key === "c" && !overviewOpen()) {
      setView(view === "compare" ? "step" : "compare");
    } else if (view === "compare" && !overviewOpen()) {
      if (key === "escape") setView("step");
      else if (key === "m" || key === "o") openOverview();
    } else if (key === "m" || key === "o") {
      if (overviewOpen()) closeOverview();
      else openOverview();
    } else if (key === "escape") {
      if (overviewOpen()) closeOverview();
    } else if (overviewOpen()) {
      if (key === "0" || key === "f") animateTo(fitAll(), 400);
      return;
    } else if (key === "backspace" || key === "arrowleft") {
      ev.preventDefault();
      goBackTo(path.length - 1);
    } else if (key === "arrowright") {
      const remembered = memory.get(current());
      if (remembered) choose(remembered);
    } else if (key === "r") {
      restart();
    } else if (/^[1-9]$/.test(key)) {
      const i = Number(key) - 1;
      const q = Q.get(current());
      if (q && q.answers[i]) choose(q.answers[i].id);
      else if (!q) {
        const options: Params[] = ["full", "lora", "qlora"];
        if (options[i] && document.getElementById("params")) setParams(options[i]);
      }
    }
  }

  export function start(): void {
    check();
    readHash();
    render();
    document.getElementById("btn-back")!.addEventListener("click", () => {
      if (view === "compare") setView("step");
      else goBackTo(path.length - 1);
    });
    document.getElementById("btn-compare")!.addEventListener("click", () => setView(view === "compare" ? "step" : "compare"));
    document.getElementById("btn-restart")!.addEventListener("click", restart);
    document.getElementById("btn-map")!.addEventListener("click", openOverview);
    document.getElementById("btn-close")!.addEventListener("click", () => closeOverview());
    document.getElementById("btn-fit")!.addEventListener("click", () => animateTo(fitAll(), 400));
    document.getElementById("minimap")!.addEventListener("click", openOverview);
    window.addEventListener("keydown", onKey);
    window.addEventListener("popstate", () => {
      const before = path.length;
      readHash();
      direction = path.length < before ? "back" : "forward";
      render();
    });
    const ready = (document as any).fonts ? (document as any).fonts.ready : Promise.resolve();
    ready.then(() => {
      if (typeof dagre === "undefined") return;
      layout = computeLayout();
      const L = layout;
      for (const id of ["minimap-svg", "overview-svg"]) {
        const svg = document.getElementById(id) as unknown as SVGSVGElement;
        drawMap(svg, id === "overview-svg");
        updateMap(svg);
      }
      document.getElementById("minimap-svg")!.setAttribute("viewBox", `0 0 ${L.width} ${L.height + BAND}`);
      setupPanZoom();
    });
  }
}

// The libraries (KaTeX, dagre) are loaded with `defer`: they run before DOMContentLoaded.
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", MapApp.start);
else MapApp.start();
