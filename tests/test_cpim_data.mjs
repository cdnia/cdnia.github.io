import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { test } from "node:test";
import { buildViews } from "../assets/js/cpim-data.mjs";

const fixture = JSON.parse(readFileSync(new URL("../assets/data/cpim_demo.json", import.meta.url), "utf8"));
const copy = () => structuredClone(fixture);
const max = Number.MAX_SAFE_INTEGER;
const zero = () => {
  const data = copy();
  for (const row of data.rows) row.total_value = 0;
  return data;
};

test("reference views and shared scale", () => {
  const { views, scale, source } = buildViews(copy());
  assert.deepEqual(views, {
    all: { participations: 652, sessions: 28, groups: 12, zones: { A: 295, B: 225, C: 132 } },
    awareness: { participations: 500, sessions: 18, groups: 6, zones: { A: 220, B: 180, C: 100 } },
    psychosocial: { participations: 152, sessions: 10, groups: 6, zones: { A: 75, B: 45, C: 32 } },
  });
  assert.equal(scale, 300);
  assert.deepEqual(source, fixture.source);
});

test("changed input changes results, not hardcoded totals", () => {
  const data = copy();
  data.rows[0].total_value = 320;
  const { views, scale } = buildViews(data);
  assert.equal(views.all.participations, 752);
  assert.equal(views.awareness.participations, 600);
  assert.equal(views.psychosocial.participations, 152);
  assert.equal(views.all.zones.A, 395);
  assert.equal(scale, 400);
});

test("row order does not affect calculations", () => {
  const data = copy();
  data.rows.reverse();
  assert.deepEqual(buildViews(data), buildViews(fixture));
});

test("zero values are valid and scale is at least 100", () => {
  const { views, scale } = buildViews(zero());
  assert.deepEqual(views.all, { participations: 0, sessions: 0, groups: 12, zones: { A: 0, B: 0, C: 0 } });
  assert.equal(scale, 100);
});

test("invalid root, schema, or data kind", () => {
  for (const data of [null, [], 0, { ...fixture, extra: 1 }, { ...fixture, schema_version: "1" }, { ...fixture, schema_version: 2 }, { ...fixture, data_kind: "real" }]) assert.throws(() => buildViews(data));
});

test("invalid provenance fields and types", () => {
  for (const source of [null, [], { ...fixture.source, extra: 1 }, { ...fixture.source, repository: "https://example.invalid" }, { ...fixture.source, commit: "0" }, { ...fixture.source, commit: "A".repeat(40) }, { ...fixture.source, csv_sha256: 123 }, { ...fixture.source, csv_sha256: "g".repeat(64) }]) assert.throws(() => buildViews({ ...fixture, source }));
});

test("missing, extra, or duplicate rows", () => {
  for (const rows of [null, {}, fixture.rows.slice(1), [...fixture.rows, fixture.rows[0]], [fixture.rows[1], ...fixture.rows.slice(1)]]) assert.throws(() => buildViews({ ...fixture, rows }));
});

test("invalid row shape", () => {
  for (const row of [null, [], { ...fixture.rows[0], extra: 0 }, { ...fixture.rows[0], total_value: undefined }]) {
    const data = copy();
    data.rows[0] = row;
    assert.throws(() => buildViews(data));
  }
});

test("invalid period, area, activity, and indicator", () => {
  for (const key of ["reporting_period", "area_code", "activity_code", "indicator_code"]) {
    const data = copy();
    data.rows[0][key] = "UNKNOWN";
    assert.throws(() => buildViews(data));
  }
});

test("reject invalid totals", () => {
  for (const value of [null, true, "220", -1, 0.5, Infinity, NaN, max + 1]) {
    const data = copy();
    data.rows[0].total_value = value;
    assert.throws(() => buildViews(data));
  }
});

test("reject unsafe aggregate for each indicator", () => {
  for (const indices of [[0, 2], [1, 3]]) {
    const data = zero();
    data.rows[indices[0]].total_value = max;
    data.rows[indices[1]].total_value = 1;
    assert.throws(() => buildViews(data), /Somme/);
  }
});

test("accept maximum safe session sum", () => {
  const data = zero();
  data.rows[1].total_value = max;
  assert.equal(buildViews(data).views.all.sessions, max);
});

test("scale rounding near safe integer boundary", () => {
  const data = zero();
  const lastScale = Number((BigInt(max) / 100n) * 100n);
  data.rows[0].total_value = lastScale;
  assert.equal(buildViews(data).scale, lastScale);
  data.rows[0].total_value = lastScale + 1;
  assert.throws(() => buildViews(data), /Échelle/);
});

test("scale rounding at exact and adjacent hundreds", () => {
  for (const [value, scale] of [[1, 100], [100, 100], [101, 200], [200, 200], [201, 300]]) {
    const data = zero();
    data.rows[0].total_value = value;
    assert.equal(buildViews(data).scale, scale);
  }
});

// Exercise the shared UI module with a minimal DOM and controlled fetch responses.
// These tests do not replace a real browser or visual accessibility audit.
let run = 0;
async function simulatedPage(response, { chart = true, protocol = "http:" } = {}) {
  const element = () => ({ textContent: "—", hidden: true, disabled: true, style: {}, attributes: {}, dataset: {}, setAttribute(key, value) { this.attributes[key] = value; }, addEventListener(key, callback) { this[key] = callback; } });
  const ids = Object.fromEntries(["cpim-status", "cpim-message", "cpim-provenance", "cpim-source-commit", "cpim-source-hash", "participation-total", "sessions-total", "group-count", ...(chart ? ["zone-chart", "zone-A", "zone-B", "zone-C", "chart-scale-note", "filter-announcement", "cpim-feature-groups"] : [])].map(id => [id, element()]));
  const bars = Object.fromEntries(["A", "B", "C"].map(zone => [zone, element()]));
  const buttons = chart ? ["all", "awareness", "psychosocial"].map(filter => Object.assign(element(), { dataset: { filter } })) : [];
  const original = { document: globalThis.document, location: globalThis.location, fetch: globalThis.fetch };
  const originalConsoleError = console.error;
  const diagnostics = [];
  try {
    globalThis.document = { documentElement: { classList: { add() {} } }, getElementById: id => ids[id] ?? null, querySelectorAll: () => buttons, querySelector: selector => bars[selector.match(/"([ABC])"/)[1]] };
    globalThis.location = { protocol };
    console.error = (...args) => diagnostics.push(args);
    globalThis.fetch = async () => {
      if (response instanceof Error) throw response;
      return response;
    };
    await import(`../assets/js/site.js?test=${++run}`);
    await new Promise(resolve => setImmediate(resolve));
    const document = globalThis.document;
    for (const button of buttons) {
      if (!button.click) continue;
      const click = button.click;
      button.click = () => {
        const previous = globalThis.document;
        try { globalThis.document = document; click(); }
        finally { globalThis.document = previous; }
      };
    }
    return { ids, bars, buttons, diagnostics };
  } finally {
    console.error = originalConsoleError;
    Object.assign(globalThis, original);
  }
}
const goodResponse = () => ({ ok: true, json: async () => copy() });

test("home UI renders and switches filters after successful load", async () => {
  const { ids, bars, buttons, diagnostics } = await simulatedPage(goodResponse());
  assert.deepEqual(diagnostics, []);
  assert.equal(ids["cpim-message"].textContent, "Données fictives.");
  assert.equal(ids["group-count"].textContent, "12 lignes consolidées");
  assert.equal(ids["cpim-status"].textContent, "Données chargées");
  assert.equal(ids["participation-total"].textContent, "652");
  assert.equal(bars.A.style.width, "98.33%");
  assert.ok(buttons.every(b => !b.disabled));
  buttons[1].click();
  assert.equal(ids["participation-total"].textContent, "500");
  assert.equal(bars.A.style.width, "73.33%");
  buttons[2].click();
  assert.equal(ids["participation-total"].textContent, "152");
  assert.equal(bars.A.style.width, "25.00%");
  assert.equal(ids["group-count"].textContent, "6 lignes consolidées");
  assert.match(ids["filter-announcement"].textContent, /soutien psychosocial/);
  assert.match(ids["zone-chart"].attributes["aria-label"], /soutien psychosocial/);
  assert.equal(ids["cpim-feature-groups"].textContent, "12 lignes");
  assert.equal(ids["cpim-provenance"].hidden, false);
  assert.ok(ids["cpim-source-commit"].href.endsWith(fixture.source.commit));
  assert.equal(ids["cpim-source-hash"].textContent, fixture.source.csv_sha256);
});

test("case study UI uses the same data without requiring chart elements", async () => {
  const { ids } = await simulatedPage(goodResponse(), { chart: false });
  assert.equal(ids["cpim-status"].textContent, "Données chargées");
  assert.equal(ids["participation-total"].textContent, "652");
  assert.equal(ids["sessions-total"].textContent, "28");
  assert.equal(ids["group-count"].textContent, "12 lignes consolidées");
});

test("UI reflects changed valid input", async () => {
  const data = copy();
  data.rows[0].total_value = 320;
  const { ids } = await simulatedPage({ ok: true, json: async () => data });
  assert.equal(ids["participation-total"].textContent, "752");
  assert.match(ids["chart-scale-note"].textContent, /400/);
});

test("UI refuses missing, malformed and invalid JSON on both pages", async () => {
  const cases = [
    [{ ok: false, status: 404 }, /HTTP 404/],
    [{ ok: true, json: async () => { throw new SyntaxError("Invalid JSON"); } }, /Invalid JSON/],
    [{ ok: true, json: async () => ({}) }, /Structure JSON invalide/],
    [{ ok: true, json: async () => ({ ...copy(), rows: [] }) }, /12 lignes/],
    [new TypeError("Failed to fetch"), /Failed to fetch/],
  ];
  for (const [response, expectedDiagnostic] of cases) {
    for (const chart of [true, false]) {
      const { ids, buttons, diagnostics } = await simulatedPage(response, { chart });
      assert.equal(ids["cpim-message"].textContent, "Impossible d’afficher les résultats.");
      assert.equal(diagnostics.length, 1);
      assert.ok(diagnostics[0][1] instanceof Error);
      assert.match(diagnostics[0][1].message, expectedDiagnostic);
      assert.equal(ids["cpim-status"].textContent, "Données indisponibles");
      for (const id of ["participation-total", "sessions-total", "group-count"]) assert.equal(ids[id].textContent, "—");
      assert.ok(buttons.every(b => b.disabled));
      assert.equal(ids["cpim-provenance"].hidden, true);
    }
  }
});

test("UI refuses file protocol when the module is executed", async () => {
  const { ids, buttons, diagnostics } = await simulatedPage(goodResponse(), { protocol: "file:" });
  assert.equal(ids["cpim-message"].textContent, "Impossible d’afficher les résultats.");
  assert.equal(diagnostics.length, 1);
  assert.match(diagnostics[0][1].message, /serveur web/);
  assert.equal(ids["cpim-status"].textContent, "Données indisponibles");
  assert.ok(buttons.every(b => b.disabled));
});
