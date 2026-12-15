import { buildViews } from "./cpim-data.mjs";

const byId = (id) => document.getElementById(id);
const filters = [...document.querySelectorAll(".activity-filter")];
const chart = byId("zone-chart");
const labels = { all: "toutes les activités", awareness: "sensibilisation", psychosocial: "soutien collectif" };
const dataUrl = new URL("../data/cpim_demo.json", import.meta.url);

document.documentElement.classList.add("has-js");

function setText(id, value) {
  const element = byId(id);
  if (element) element.textContent = String(value);
}

function unavailable(message) {
  for (const button of filters) {
    button.disabled = true;
    button.setAttribute("aria-pressed", "false");
  }
  for (const id of ["participation-total", "sessions-total", "group-count", "cpim-feature-groups"]) setText(id, "—");
  if (chart) {
    for (const zone of ["A", "B", "C"]) {
      setText("zone-" + zone, "—");
      document.querySelector(`[data-zone="${zone}"]`).style.width = "0%";
    }
    chart.setAttribute("aria-label", "Participations par zone : données indisponibles");
    setText("chart-scale-note", "Échelle indisponible.");
  }
  byId("cpim-provenance").hidden = true;
  byId("cpim-status").className = "chart-caption";
  setText("cpim-status", "Données indisponibles");
  setText("cpim-message", message);
  setText("filter-announcement", "Données indisponibles.");
}

function render(model, filter) {
  const selected = model.views[filter];
  setText("participation-total", selected.participations);
  setText("sessions-total", selected.sessions);
  setText("group-count", `${selected.groups} groupes consolidés`);
  setText("cpim-feature-groups", `${model.views.all.groups} groupes`);
  for (const button of filters) button.setAttribute("aria-pressed", String(button.dataset.filter === filter));
  if (chart) {
    for (const zone of ["A", "B", "C"]) {
      const value = selected.zones[zone];
      setText("zone-" + zone, value);
      document.querySelector(`[data-zone="${zone}"]`).style.width = `${((value / model.scale) * 100).toFixed(2)}%`;
    }
    chart.setAttribute("aria-label", `Participations pour ${labels[filter]} : zone A ${selected.zones.A}, zone B ${selected.zones.B}, zone C ${selected.zones.C}`);
    setText("chart-scale-note", `Échelle commune de 0 à ${model.scale} participations pour tous les filtres.`);
    setText("filter-announcement", `${selected.participations} participations, ${selected.sessions} séances, ${selected.groups} groupes consolidés, pour ${labels[filter]}.`);
  }
}

async function loadData() {
  setText("cpim-status", "Chargement…");
  setText("cpim-message", "Chargement du fichier JSON consolidé.");
  try {
    if (!["http:", "https:"].includes(location.protocol)) {
      throw new Error("Ouvrir le portfolio via un serveur HTTP local.");
    }
    const response = await fetch(dataUrl, { cache: "no-store", signal: AbortSignal.timeout(15000) });
    if (!response.ok) throw new Error(`Chargement du JSON impossible (HTTP ${response.status}).`);
    const model = buildViews(await response.json());
    render(model, "all");
    const source = model.source;
    const link = byId("cpim-source-commit");
    link.href = `${source.repository}/commit/${source.commit}`;
    link.textContent = `Version du moteur Python : ${source.commit.slice(0, 7)}`;
    setText("cpim-source-hash", source.csv_sha256);
    byId("cpim-provenance").hidden = false;
    byId("cpim-status").className = "status";
    setText("cpim-status", "JSON chargé");
    setText("cpim-message", "Données synthétiques consolidées · contrat v1.");
    for (const button of filters) {
      button.addEventListener("click", () => render(model, button.dataset.filter));
      button.disabled = false;
    }
  } catch (error) {
    unavailable(`Impossible d’afficher les résultats. ${error instanceof Error ? error.message : "Erreur de chargement."}`);
  }
}

loadData();
