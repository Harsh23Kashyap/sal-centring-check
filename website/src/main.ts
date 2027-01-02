import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Primary { mean: string; lo: string; hi: string; half: string; verdict: string; mean_num: number; lo_num: number; hi_num: number }
interface RatioRow { ratio: string; primary: Primary; gaps: Record<string, string> }
interface SiteData extends StudyData {
  ratios: RatioRow[];
  band: string;
  seeds: string;
  test_rows: string;
  level: string;
  acc_08: Record<string, string>;
  paper_08: Record<string, string>;
}

const PREFS_KEY = "sal-centring-bench";
const METHOD_LABELS: [string, string][] = [
  ["original", "No removal"],
  ["released_k1", "Released SAL, k = 1"],
  ["released_k2", "Released SAL, k = 2 (control)"],
  ["centred_k1", "Centred SAL, k = 1"],
];
const RATIO_CLAIMS: Record<string, string[]> = { "0.8": ["C1", "C2", "C3"], default: ["C1", "C2", "C4"] };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

let data: SiteData;
let current = "0.8";
let playback: Playback | undefined;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// The band chart: x runs from -0.04 to 0.04 so the 0.03 edges sit inside the frame with room for labels.
function bandChart(target: HTMLElement, rows: RatioRow[], selected: string | null, compact: boolean): void {
  const band = Number(data.band);
  const span = 0.04;
  const width = 560, left = compact ? 12 : 64, right = 12;
  const rowH = compact ? 28 : 44, top = compact ? 8 : 16;
  const height = top + rows.length * rowH + (compact ? 8 : 40);
  const x = (v: number) => left + ((v + span) / (2 * span)) * (width - left - right);
  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, role: compact ? "presentation" : "img", "aria-hidden": compact ? "true" : "false" });
  if (!compact) root.setAttribute("aria-label", "Interval chart of the four ratios; the same numbers are in the table under Our extension");
  root.append(svg("rect", { x: x(-band), y: top - 6, width: x(band) - x(-band), height: rows.length * rowH + 4, class: "band" }));
  for (const edge of [-band, band]) root.append(svg("line", { x1: x(edge), x2: x(edge), y1: top - 6, y2: top + rows.length * rowH - 2, class: "band-edge" }));
  root.append(svg("line", { x1: x(0), x2: x(0), y1: top - 6, y2: top + rows.length * rowH - 2, class: "zero" }));
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const on = selected === null || r.ratio === selected;
    const g = svg("g", { class: on ? "row on" : "row" });
    if (!compact) {
      const label = svg("text", { x: left - 12, y: y + 5, "text-anchor": "end", class: "tick-label" });
      label.textContent = r.ratio;
      g.append(label);
    }
    g.append(svg("line", { x1: x(r.primary.lo_num), x2: x(r.primary.hi_num), y1: y, y2: y, class: "interval" }));
    g.append(svg("line", { x1: x(r.primary.mean_num), x2: x(r.primary.mean_num), y1: y - 8, y2: y + 8, class: "mean" }));
    root.append(g);
  });
  if (!compact) {
    const axisY = top + rows.length * rowH + 20;
    for (const [v, label] of [[-band, `-${data.band}`], [0, "0"], [band, data.band]] as [number, string][]) {
      const t = svg("text", { x: x(v), y: axisY, "text-anchor": "middle", class: "tick-label" });
      t.textContent = label;
      root.append(t);
    }
    const yl = svg("text", { x: 4, y: top + 4, class: "tick-label ratio-axis-title" });
    yl.textContent = "ratio";
    root.append(yl);
  }
  target.replaceChildren(root);
}

function fillFields(): void {
  const r08 = data.ratios.find((r) => r.ratio === "0.8")!;
  const values: Record<string, string> = {};
  for (const [m] of METHOD_LABELS) values[`g08-${m}`] = r08.gaps[m];
  for (const [k, v] of Object.entries(data.paper_08)) values[`p08-${k}`] = v;
  for (const [k, v] of Object.entries(data.acc_08)) values[`a08-${k}`] = v;
  document.querySelectorAll<HTMLElement>("[data-f]").forEach((node) => { node.textContent = values[node.dataset.f!] ?? ""; });
}

function fillTables(): void {
  const primaryBody = document.querySelector("#primary-table tbody")!;
  primaryBody.replaceChildren();
  for (const r of data.ratios) {
    const b = el("tr");
    b.append(el("th", r.ratio), el("td", r.primary.mean), el("td", `${r.primary.lo} to ${r.primary.hi}`), el("td", r.primary.half), el("td", r.primary.verdict));
    b.firstElementChild!.setAttribute("scope", "row");
    primaryBody.append(b);
  }
  const list = document.querySelector("#claim-list")!;
  list.replaceChildren(...data.claims.map((c) => { const li = el("li"); li.append(el("strong", c.id), document.createTextNode(` ${c.text}`)); return li; }));
}

function wirePicker(): void {
  document.querySelectorAll<HTMLInputElement>("#ratio-group input").forEach((input) => {
    input.addEventListener("change", () => select(input.value, true));
  });
}

function select(ratio: string, save: boolean): void {
  const row = data.ratios.find((r) => r.ratio === ratio) ?? data.ratios[data.ratios.length - 1];
  current = row.ratio;
  document.querySelectorAll<HTMLInputElement>("#ratio-group input").forEach((i) => { i.checked = i.value === current; });
  document.querySelector("#case-gaps-title")!.textContent = `Mean TPR-gap at ratio ${current}, our run, ${data.seeds} seeds`;
  const dl = document.querySelector("#case-gaps")!;
  dl.replaceChildren(...METHOD_LABELS.flatMap(([m, label]) => {
    const dt = el("dt", label);
    const dd = el("dd", row.gaps[m], m === "released_k2" || m === "centred_k1" ? "fig strong" : "fig");
    return [dt, dd];
  }));
  const p = row.primary;
  document.querySelector("#result")!.textContent = `Ratio ${current}: centred k = 1 minus released k = 2 is ${p.mean} (90 percent interval ${p.lo} to ${p.hi}), ${p.verdict} within plus or minus ${data.band}.`;
  document.querySelector("#evidence")!.textContent = `Claims ${claimsFor(current).join(", ")}; ${data.test_rows} test rows per seed.`;
  bandChart(document.querySelector("#mini-band")!, [row], null, true);
  bandChart(document.querySelector("#chart")!, data.ratios, current, false);
  if (save) writePrefs(PREFS_KEY, { ratio: current });
}

function claimsFor(ratio: string): string[] {
  return RATIO_CLAIMS[ratio] ?? RATIO_CLAIMS.default;
}

function exportNote(): void {
  const row = data.ratios.find((r) => r.ratio === current)!;
  downloadJson(`sal-centring-ratio-${current}.json`, {
    kind: "sal-centring-bench-note",
    ratio: row.ratio,
    band: data.band,
    primary: { mean: row.primary.mean, lo: row.primary.lo, hi: row.primary.hi, half: row.primary.half, verdict: row.primary.verdict },
    gaps: row.gaps,
  }, data, claimsFor(current));
}

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const syncMotion = () => { const reduce = reducedMotion.matches; play.hidden = reduce; if (reduce) { pause.hidden = true; state.textContent = ""; } };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(data.ratios.length, 1200, (i) => select(data.ratios[i].ratio, false), (s) => {
    state.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : "done";
    pause.hidden = s !== "playing";
    play.textContent = s === "playing" ? "Walk through the ratios" : "Walk through again";
    if (s !== "playing") writePrefs(PREFS_KEY, { ratio: current });
  });
  play.addEventListener("click", () => { if (playback) { playback.reset(); playback.play(); } });
  pause.addEventListener("click", () => playback?.pause());
}

let wired = false;
function render(d: StudyData): void {
  data = d as SiteData;
  if (!Array.isArray(data.ratios) || data.ratios.length === 0) throw new Error("no ratios in data");
  fillFields();
  fillTables();
  const prefs = readPrefs<{ ratio: string }>(PREFS_KEY, { ratio: "0.8" });
  select(typeof prefs.ratio === "string" ? prefs.ratio : "0.8", false);
  if (!wired) {
    wirePicker();
    setupPlayback();
    document.querySelector("#export")!.addEventListener("click", exportNote);
    wired = true;
  }
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
