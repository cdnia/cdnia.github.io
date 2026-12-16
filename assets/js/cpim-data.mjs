// Contrat v1 du scénario synthétique de mars 2025.
const repository = "https://github.com/cdnia/child_protection_information_management";
const period = "2025-03";
const areas = ["ZONE_A", "ZONE_B", "ZONE_C"];
const activities = ["ACT_COMMUNITY_AWARENESS", "ACT_GROUP_PSYCHOSOCIAL"];
const indicators = ["IND_PARTICIPATIONS", "IND_SESSIONS_HELD"];
const rowFields = ["reporting_period", "area_code", "activity_code", "indicator_code", "total_value"];
const filterActivities = { all: null, awareness: activities[0], psychosocial: activities[1] };

function exactFields(value, fields) {
  return value !== null && typeof value === "object" && !Array.isArray(value) &&
    Object.keys(value).length === fields.length && fields.every((field) => Object.hasOwn(value, field));
}

function requireData(condition, message) {
  if (!condition) throw new Error(message);
}

function safeSum(left, right) {
  requireData(right <= Number.MAX_SAFE_INTEGER - left, "Somme supérieure à la valeur maximale autorisée.");
  return left + right;
}

function summarize(rows, activity) {
  const result = { participations: 0, sessions: 0, groups: 0, zones: { A: 0, B: 0, C: 0 } };
  for (const row of rows) {
    if (activity !== null && row.activity_code !== activity) continue;
    result.groups += 1;
    if (row.indicator_code === indicators[0]) {
      result.participations = safeSum(result.participations, row.total_value);
      const zone = row.area_code.slice(-1);
      result.zones[zone] = safeSum(result.zones[zone], row.total_value);
    } else {
      result.sessions = safeSum(result.sessions, row.total_value);
    }
  }
  return result;
}

export function buildViews(data) {
  requireData(exactFields(data, ["schema_version", "data_kind", "source", "rows"]), "Structure JSON invalide.");
  requireData(data.schema_version === 1 && data.data_kind === "synthetic", "Version du format ou type de données non pris en charge.");
  const source = data.source;
  requireData(exactFields(source, ["repository", "commit", "csv_sha256"]), "Informations sur la source invalides.");
  requireData(source.repository === repository && typeof source.commit === "string" && /^[0-9a-f]{40}$/.test(source.commit) && typeof source.csv_sha256 === "string" && /^[0-9a-f]{64}$/.test(source.csv_sha256), "Informations sur la source invalides.");
  requireData(Array.isArray(data.rows) && data.rows.length === 12, "Le fichier doit contenir un tableau de 12 lignes.");
  const keys = new Set();
  for (const row of data.rows) {
    requireData(exactFields(row, rowFields), "Les champs de la ligne ne correspondent pas au format attendu.");
    requireData(row.reporting_period === period && areas.includes(row.area_code) && activities.includes(row.activity_code) && indicators.includes(row.indicator_code), "Période ou code non autorisé.");
    requireData(Number.isSafeInteger(row.total_value) && row.total_value >= 0, "Le total doit être un entier positif ou nul, dans la plage autorisée.");
    const key = [row.reporting_period, row.area_code, row.activity_code, row.indicator_code].join("|");
    requireData(!keys.has(key), "Clé de consolidation en double.");
    keys.add(key);
  }
  // Les 12 clés autorisées sont présentes : 12 lignes distinctes sur 12 possibles.
  const views = Object.fromEntries(Object.entries(filterActivities).map(([name, activity]) => [name, summarize(data.rows, activity)]));
  // BigInt évite les arrondis intermédiaires à la limite des entiers sûrs.
  const max = BigInt(Math.max(...Object.values(views.all.zones)));
  const rounded = ((max + 99n) / 100n) * 100n;
  const scale = rounded < 100n ? 100n : rounded;
  requireData(scale <= BigInt(Number.MAX_SAFE_INTEGER), "Échelle du graphique supérieure à la valeur maximale autorisée.");
  return { views, scale: Number(scale), source: { ...source } };
}
