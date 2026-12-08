/* Dashboard-Logik. Jede Ansicht ruft genau die Abfragen aus teil2/queries.py auf.
   Diagramme: Plotly.js (MIT-Lizenz, https://plotly.com/javascript/), lokal eingebunden.
   KI-Unterstuetzung: siehe KI_NUTZUNG.md. */
"use strict";

const zahl = (v, stellen = 0) => v == null ? "–" : new Intl.NumberFormat("de-CH", { minimumFractionDigits: stellen, maximumFractionDigits: stellen }).format(v);
const prozent = v => v == null ? "–" : (v > 0 ? "+" : "") + zahl(v, 1) + " %";
const datum = iso => iso ? iso.slice(8, 10) + "." + iso.slice(5, 7) + "." + iso.slice(0, 4) : "–";
const TAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"];
const el = id => document.getElementById(id);
// Daten aus Tabellen nie ungeprueft ins HTML schreiben (Review B-09).
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const farbe = name => getComputedStyle(document.documentElement).getPropertyValue("--" + name).trim();
const ART_FARBE = { "Werktag": "werktag", "Samstag": "samstag", "Sonn-/Feiertag": "sonntag" };
let STATUS = null;

async function api(pfad, parameter = {}) {
  const url = pfad + "?" + new URLSearchParams(parameter);
  const antwort = await fetch(url);
  let inhalt;
  try { inhalt = await antwort.json(); } catch (fehler) { throw new Error(`Der Server hat nicht verständlich geantwortet (HTTP ${antwort.status}).`); }
  if (!antwort.ok) throw new Error(inhalt.error || "Abfrage fehlgeschlagen");
  const ziel = STATUS ? STATUS.defaults.slo_ms : 100;
  el("abfragezeit").textContent = `Letzte Abfrage ${pfad.replace("/api/", "")}: ${zahl(inhalt.meta.query_ms, 1)} ms auf dem Server (Ziel ≤ ${zahl(ziel)} ms)`;
  return inhalt.data;
}

// Steht eine Meldung, gilt der sichtbare Inhalt nicht fuer die aktuelle Auswahl: abblenden statt alte Zahlen zeigen.
function meldung(text) { const h = el("hinweis"); h.hidden = !text; h.textContent = text || ""; document.querySelector("main").classList.toggle("ungueltig", Boolean(text) && !(STATUS && !STATUS.contract.ok && text === STATUS.contract.message)); }

function kacheln(ziel, eintraege) {
  el(ziel).innerHTML = eintraege.map(e => `<div class="kachel"><div class="name">${e.name}</div><div class="wert">${e.wert}</div><div class="zusatz">${e.zusatz || ""}</div></div>`).join("");
}

function layout(extra = {}) {
  const achse = { gridcolor: farbe("linie"), linecolor: farbe("linie"), zerolinecolor: farbe("linie"), tickfont: { color: farbe("text-2"), size: 12 }, title: { font: { color: farbe("text-2"), size: 12 } } };
  return Object.assign({
    margin: { l: 64, r: 24, t: 10, b: 44 }, paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    font: { family: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif", color: farbe("text") },
    separators: ".’", hovermode: "x unified", showlegend: true,
    legend: { orientation: "h", y: 1.12, x: 0, font: { color: farbe("text-2") } },
    hoverlabel: { bgcolor: farbe("flaeche"), bordercolor: farbe("linie"), font: { color: farbe("text") } },
    xaxis: Object.assign({}, achse), yaxis: Object.assign({}, achse),
  }, extra);
}
const PLOT = { displayModeBar: false, responsive: true, locale: "de-CH" };
const xDatum = extra => Object.assign({}, layout().xaxis, { type: "date", tickformat: "%d.%m.%Y", hoverformat: "%d.%m.%Y" }, extra);
const yAchse = titel => Object.assign({}, layout().yaxis, { title: { text: titel, font: { color: farbe("text-2"), size: 12 } }, tickformat: ",.0f" });
function leer(ziel, text) { Plotly.purge(ziel); el(ziel).innerHTML = `<div class="leer">${text}</div>`; }

/* ---------- Ansicht 1: Auffaellige Zeitfenster ---------- */
async function ladeFenster() {
  const start = el("f-start").value, end = el("f-end").value, schwelle = Number(el("f-schwelle").value);
  el("f-schwelle-wert").textContent = "± " + zahl(schwelle, 1) + " %";
  const [tage, fenster] = await Promise.all([api("/api/daily", { start, end }), api("/api/windows", { start, end, threshold: schwelle })]);
  el("f-detail").hidden = true;
  const gueltig = tage.filter(t => t.deviation_pct != null);
  if (!gueltig.length) { leer("f-chart", "Für diesen Zeitraum liegen keine Daten vor."); el("f-tabelle").innerHTML = ""; kacheln("f-kacheln", []); return; }
  const auffaellig = gueltig.filter(t => Math.abs(t.deviation_pct) >= schwelle);
  const groesstes = fenster[0];
  kacheln("f-kacheln", [
    { name: "Zeitfenster", wert: zahl(fenster.length), zusatz: `bei Schwelle ± ${zahl(schwelle, 1)} %` },
    { name: "Auffällige Tage", wert: zahl(auffaellig.length), zusatz: `von ${zahl(gueltig.length)} Tagen mit Erwartungswert` },
    { name: "Grösstes Fenster", wert: groesstes ? prozent(groesstes.mean_deviation_pct) : "–", zusatz: groesstes ? `${datum(groesstes.start)} bis ${datum(groesstes.end)}, ${zahl(groesstes.energy_gap_gwh, 0)} GWh` : "kein Fenster" },
    { name: "Median der absoluten Abweichung", wert: zahl(median(gueltig.map(t => Math.abs(t.deviation_pct))), 1) + " %", zusatz: "so weit weicht ein üblicher Tag ab" },
  ]);
  const gruppen = [
    { name: "unter Erwartung", farbe: farbe("unter"), filter: t => t.deviation_pct <= -schwelle },
    { name: "über Erwartung", farbe: farbe("ueber"), filter: t => t.deviation_pct >= schwelle },
    { name: "innerhalb der Schwelle", farbe: farbe("neutral"), filter: t => Math.abs(t.deviation_pct) < schwelle },
  ];
  const spuren = gruppen.map(g => {
    const teil = gueltig.filter(g.filter);
    return { type: "bar", name: g.name, x: teil.map(t => t.date), y: teil.map(t => t.deviation_pct), marker: { color: g.farbe },
      customdata: teil.map(t => [TAGE[t.weekday], t.day_type, zahl(t.mean_mw), zahl(t.expected_mw), t.holiday_name ? `${t.holiday_name} (${zahl(t.holiday_share * 100)} % der Bevölkerung)` : "kein Feiertag"]),
      hovertemplate: "%{customdata[0]}, %{customdata[1]}<br>Abweichung %{y:+.1f} %<br>Ist %{customdata[2]} MW, erwartet %{customdata[3]} MW<br>%{customdata[4]}<extra></extra>" };
  });
  const linie = y => ({ type: "line", xref: "paper", x0: 0, x1: 1, y0: y, y1: y, line: { color: farbe("text-2"), width: 1, dash: "dot" } });
  Plotly.purge("f-chart"); el("f-chart").innerHTML = "";
  Plotly.react("f-chart", spuren, layout({ barmode: "overlay", bargap: 0.15, hovermode: "closest", shapes: [linie(schwelle), linie(-schwelle)],
    xaxis: xDatum(), yaxis: Object.assign(yAchse("Abweichung vom Erwartungswert (%)"), { tickformat: "+.0f" }) }), PLOT);

  const kopf = "<tr><th>Von</th><th>Bis</th><th class='zahl'>Tage</th><th>Richtung</th><th class='zahl'>Mittlere Abweichung</th><th class='zahl'>Stärkster Tag</th><th class='zahl'>Energiedifferenz</th><th>Feiertage im Fenster</th></tr>";
  el("f-tabelle").innerHTML = fenster.length ? kopf + fenster.map((f, i) => `<tr class="waehlbar" data-i="${i}" tabindex="0"><td>${datum(f.start)}</td><td>${datum(f.end)}</td><td class="zahl">${f.days}</td>
    <td><span class="marke" style="background:${farbe(f.mean_deviation_pct > 0 ? "ueber" : "unter")}"></span>${f.direction}</td>
    <td class="zahl">${prozent(f.mean_deviation_pct)}</td><td class="zahl">${prozent(f.max_abs_deviation_pct)}</td><td class="zahl">${(f.energy_gap_gwh > 0 ? "+" : "") + zahl(f.energy_gap_gwh, 0)} GWh</td>
    <td>${esc(f.holidays.join(", ")) || "–"}</td></tr>`).join("") : "<tr><td class='leer'>Kein Tag überschreitet die Schwelle. Schwelle senken oder Zeitraum vergrössern.</td></tr>";
  el("f-tabelle").querySelectorAll("tr.waehlbar").forEach(zeile => {
    const oeffnen = () => { el("f-tabelle").querySelectorAll("tr").forEach(z => z.classList.remove("gewaehlt")); zeile.classList.add("gewaehlt"); zeigeDetail(fenster[Number(zeile.dataset.i)], tage); };
    zeile.addEventListener("click", oeffnen);
    zeile.addEventListener("keydown", e => { if (e.key === "Enter") oeffnen(); });
  });
}

function median(werte) { const s = [...werte].sort((a, b) => a - b), m = Math.floor(s.length / 2); return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }

function zeigeDetail(fenster, tage) {
  const imFenster = tage.filter(t => t.date >= fenster.start && t.date <= fenster.end);
  el("f-detail").hidden = false;
  el("f-detail-titel").textContent = `Viertelstunden im Fenster ${datum(fenster.start)} bis ${datum(fenster.end)}`;
  const auswahl = el("f-detail-tag");
  auswahl.innerHTML = imFenster.map(t => `<option value="${t.date}">${TAGE[t.weekday]}, ${datum(t.date)} (${prozent(t.deviation_pct)})</option>`).join("");
  const staerkster = imFenster.reduce((a, b) => Math.abs(b.deviation_pct) > Math.abs(a.deviation_pct) ? b : a);
  auswahl.value = staerkster.date;
  auswahl.onchange = () => ladeTag(auswahl.value);
  ladeTag(auswahl.value);
  el("f-detail").scrollIntoView({ behavior: "smooth", block: "nearest" });
}

async function ladeTag(tag) {
  const d = await api("/api/day", { date: tag });
  if (!d.day) { leer("f-detail-chart", "Für diesen Tag liegen keine Daten vor."); return; }
  const erwartet = Object.fromEntries(d.expected_profile.map(p => [p.hour, p.expected_mw]));
  const x = d.quarter_hours.map((_, i) => i / 4);
  const uhr = d.quarter_hours.map(q => q.interval_start_local.slice(11, 16));
  const ticks = x.filter(v => Number.isInteger(v) && v % 3 === 0);
  Plotly.purge("f-detail-chart"); el("f-detail-chart").innerHTML = "";
  Plotly.react("f-detail-chart", [
    { type: "scatter", mode: "lines", name: "Erwartung (Median vergleichbarer Tage, je Stunde)", x, y: d.quarter_hours.map(q => erwartet[q.hour] ?? null), line: { color: farbe("erwartung"), width: 2, dash: "dash", shape: "hv" }, customdata: uhr, hovertemplate: "erwartet %{y:,.0f} MW<extra></extra>" },
    { type: "scatter", mode: "lines", name: `Ist am ${datum(tag)}`, x, y: d.quarter_hours.map(q => q.end_use_mw), line: { color: farbe("werktag"), width: 2 }, customdata: d.quarter_hours.map(q => [q.interval_start_local.slice(11, 16), q.source_row]), hovertemplate: "%{customdata[0]} Uhr: %{y:,.0f} MW (Quellzeile %{customdata[1]})<extra></extra>" },
  ], layout({ xaxis: Object.assign({}, layout().xaxis, { tickvals: ticks, ticktext: ticks.map(v => uhr[v * 4]), title: { text: "Lokale Uhrzeit des Intervallbeginns", font: { color: farbe("text-2"), size: 12 } } }), yaxis: yAchse("Mittlere Viertelstundenleistung (MW)") }), PLOT);
  const t = d.day;
  el("f-detail-text").textContent = `${TAGE[t.weekday]}, ${datum(t.date)}: Tagesart ${t.day_type}, ${t.intervals} Viertelstunden (${t.hours} Stunden), mittlere Leistung ${zahl(t.mean_mw)} MW, erwartet ${zahl(t.expected_mw)} MW aus ${t.comparable_days} vergleichbaren Tagen, Abweichung ${prozent(t.deviation_pct)}.` + (t.holiday_name ? ` Feiertag: ${t.holiday_name} für ${zahl(t.holiday_share * 100)} % der Bevölkerung.` : "") + " Jede Viertelstunde verweist auf ihre Zeile in der Swissgrid-Datei.";
}

/* ---------- Ansicht 2: Jahresverlauf ---------- */
async function ladeVerlauf() {
  const p = { start: el("v-start").value, end: el("v-end").value, day_type: el("v-art").value };
  const [tage, s] = await Promise.all([api("/api/daily", p), api("/api/summary", p)]);
  if (!tage.length) { leer("v-chart", "Keine passenden Tage im gewählten Zeitraum."); kacheln("v-kacheln", []); return; }
  kacheln("v-kacheln", [
    { name: "Energie Endverbrauch", wert: zahl(s.energy_gwh, 0) + " GWh", zusatz: `${zahl(s.days)} Tage, ${zahl(s.hours)} Stunden` },
    { name: "Mittlere Leistung", wert: zahl(s.mean_mw) + " MW", zusatz: "Energie durch tatsächliche Dauer" },
    { name: "Höchste Viertelstunde", wert: zahl(s.peak_mw) + " MW", zusatz: "Mittel über 15 Minuten" },
    { name: "Differenz zur Erwartung", wert: s.energy_gap_gwh == null ? "–" : (s.energy_gap_gwh > 0 ? "+" : "") + zahl(s.energy_gap_gwh, 0) + " GWh", zusatz: "Summe über die gewählten Tage" },
  ]);
  const info = tage.map(t => [TAGE[t.weekday], t.day_type, t.holiday_name || ""]);
  Plotly.purge("v-chart"); el("v-chart").innerHTML = "";
  Plotly.react("v-chart", [
    { type: "scatter", mode: "lines", name: "Erwartungswert", x: tage.map(t => t.date), y: tage.map(t => t.expected_mw), line: { color: farbe("erwartung"), width: 1.5, dash: "dash" }, hovertemplate: "erwartet %{y:,.0f} MW<extra></extra>" },
    { type: "scatter", mode: p.day_type === "Alle" ? "lines" : "lines+markers", name: "Mittlere Tagesleistung", x: tage.map(t => t.date), y: tage.map(t => t.mean_mw), line: { color: farbe("werktag"), width: 2 }, marker: { size: 5 }, customdata: info, hovertemplate: "%{customdata[0]}, %{customdata[1]} %{customdata[2]}<br>Ist %{y:,.0f} MW<extra></extra>" },
  ], layout({ xaxis: xDatum(), yaxis: yAchse("Mittlere Leistung (MW)") }), PLOT);
}

/* ---------- Ansicht 3: Vergleich ---------- */
async function ladeVergleich() {
  const d = await api("/api/compare", { a_start: el("a-start").value, a_end: el("a-end").value, b_start: el("b-start").value, b_end: el("b-end").value, day_type: el("c-art").value });
  kacheln("c-kacheln", [
    { name: "Mittlere Leistung A", wert: zahl(d.a.mean_mw) + (d.a.mean_mw == null ? "" : " MW"), zusatz: `${datum(d.a.start)} bis ${datum(d.a.end)}` },
    { name: "Mittlere Leistung B", wert: zahl(d.b.mean_mw) + (d.b.mean_mw == null ? "" : " MW"), zusatz: `${datum(d.b.start)} bis ${datum(d.b.end)}` },
    { name: "Differenz B minus A", wert: d.difference_mw == null ? "–" : (d.difference_mw > 0 ? "+" : "") + zahl(d.difference_mw) + " MW", zusatz: d.difference_pct == null ? "mindestens ein Zeitraum ohne passende Tage" : prozent(d.difference_pct) + " gegenüber A" },
  ]);
  const zeile = (name, a, b, f) => `<tr><td>${name}</td><td class="zahl">${f(a)}</td><td class="zahl">${f(b)}</td></tr>`;
  el("c-tabelle").innerHTML = "<tr><th>Kennzahl</th><th class='zahl'>Zeitraum A</th><th class='zahl'>Zeitraum B</th></tr>" +
    zeile("Tage", d.a.days, d.b.days, v => zahl(v)) + zeile("Dauer (Stunden)", d.a.hours, d.b.hours, v => zahl(v, 2)) +
    zeile("Energie Endverbrauch (GWh)", d.a.energy_gwh, d.b.energy_gwh, v => zahl(v, 1)) +
    zeile("Mittlere Leistung (MW)", d.a.mean_mw, d.b.mean_mw, v => zahl(v)) + zeile("Höchste Viertelstunde (MW)", d.a.peak_mw, d.b.peak_mw, v => zahl(v));
}

/* ---------- Ansicht 4: Tagesprofile ---------- */
async function ladeProfile() {
  const zeilen = await api("/api/profile", { start: el("p-start").value, end: el("p-end").value });
  if (!zeilen.length) { leer("p-chart", "Keine Daten im gewählten Zeitraum."); el("p-tabelle").innerHTML = ""; return; }
  const arten = STATUS.defaults.day_types.filter(a => zeilen.some(z => z.day_type === a));
  const spuren = arten.map(a => { const z = zeilen.filter(r => r.day_type === a);
    return { type: "scatter", mode: "lines+markers", name: a, x: z.map(r => r.hour), y: z.map(r => r.mean_mw), line: { color: farbe(ART_FARBE[a]), width: 2 }, marker: { size: 6 }, hovertemplate: a + ": %{y:,.0f} MW<extra></extra>" }; });
  Plotly.purge("p-chart"); el("p-chart").innerHTML = "";
  Plotly.react("p-chart", spuren, layout({ xaxis: Object.assign({}, layout().xaxis, { dtick: 2, range: [-0.5, 23.5], ticksuffix: " Uhr", title: { text: "Lokale Uhrstunde des Intervallbeginns", font: { color: farbe("text-2"), size: 12 } } }), yaxis: yAchse("Mittlere Leistung (MW)") }), PLOT);
  const tage = a => Math.max(...zeilen.filter(r => r.day_type === a).map(r => r.days));
  const wert = (a, f) => { const z = zeilen.filter(r => r.day_type === a).map(r => r.mean_mw); return f(z); };
  el("p-tabelle").innerHTML = "<tr><th>Tagesart</th><th class='zahl'>Tage</th><th class='zahl'>Tiefste Stunde (MW)</th><th class='zahl'>Höchste Stunde (MW)</th></tr>" +
    arten.map(a => `<tr><td><span class="marke" style="background:${farbe(ART_FARBE[a])}"></span>${a}</td><td class="zahl">${zahl(tage(a))}</td><td class="zahl">${zahl(wert(a, z => Math.min(...z)))}</td><td class="zahl">${zahl(wert(a, z => Math.max(...z)))}</td></tr>`).join("");
}

/* ---------- Ansicht 5: Daten ---------- */
function zeigeDaten() {
  const m = STATUS.metadata, quelle = JSON.parse(m.source_files || "[]");
  const zeilen = [
    ["Vertragsprüfung beim Start", STATUS.contract.message],
    ["Vertragsversion", m.contract_version], ["Serving-Tabellen erstellt (UTC)", m.built_at_utc],
    ["Zeitraum", `${datum(m.first_date)} bis ${datum(m.last_date)}, ${zahl(Number(m.days))} Tage, ${zahl(Number(m.intervals))} Viertelstunden`],
    ["Endverbrauch im Bestand", zahl(Number(m.end_use_mwh) / 1e6, 3) + " TWh"],
    ...quelle.map(q => ["Quelldatei", `${q.title}, abgerufen ${q.retrieved_at_utc.slice(0, 10)}, SHA-256 ${q.sha256}`]),
    ["Prüfsumme Datenbank Teil 1", m.core_db_sha256], ["Prüfsumme Feiertagstabelle", m.holidays_csv_sha256], ["Prüfsumme Bevölkerungstabelle", m.population_csv_sha256],
    ["Feiertag ab Bevölkerungsanteil", zahl(Number(m.holiday_threshold) * 100) + " %"], ["Vergleichsfenster", `± ${m.window_days} Tage, mindestens ${m.min_comparable_days} vergleichbare Tage`],
    ["Rechenregeln", m.definitions],
  ];
  el("d-tabelle").innerHTML = zeilen.map(z => `<tr><th>${esc(z[0])}</th><td class="umbruch">${esc(z[1])}</td></tr>`).join("");
}

/* ---------- Start ---------- */
const LADEN = { fenster: ladeFenster, verlauf: ladeVerlauf, vergleich: ladeVergleich, profile: ladeProfile, daten: async () => zeigeDaten() };
async function zeige(tab) {
  document.querySelectorAll("nav button").forEach(b => b.setAttribute("aria-selected", String(b.dataset.tab === tab)));
  document.querySelectorAll("main section").forEach(s => { s.hidden = s.id !== "tab-" + tab; });
  try { meldung(STATUS.contract.ok ? "" : STATUS.contract.message); await LADEN[tab](); } catch (fehler) { meldung(fehler.message); }
}

async function start() {
  try { STATUS = await api("/api/status"); } catch (fehler) { meldung(fehler.message); return; }
  const m = STATUS.metadata, erster = m.first_date, letzter = m.last_date, jahr = letzter.slice(0, 4);
  el("stand").innerHTML = `Daten <b>${datum(erster)} bis ${datum(letzter)}</b><br>Serving-Vertrag ${esc(m.contract_version)}, erstellt ${esc(m.built_at_utc.slice(0, 10))}`;
  document.querySelectorAll("input[type=date]").forEach(i => { i.min = erster; i.max = letzter; });
  for (const id of ["f", "v", "p"]) { el(id + "-start").value = erster; el(id + "-end").value = letzter; }
  el("a-start").value = `${jahr}-01-01`; el("a-end").value = `${jahr}-01-31`; el("b-start").value = `${jahr}-07-01`; el("b-end").value = `${jahr}-07-31`;
  el("f-schwelle").value = STATUS.defaults.threshold_pct;
  for (const id of ["v-art", "c-art"]) el(id).innerHTML = ["Alle", ...STATUS.defaults.day_types].map(a => `<option>${a}</option>`).join("");
  document.querySelectorAll("nav button").forEach(b => b.addEventListener("click", () => zeige(b.dataset.tab)));
  const bei = (ids, fn) => ids.forEach(id => el(id).addEventListener("change", () => fn().catch(f => meldung(f.message)).then(() => {})));
  bei(["f-start", "f-end", "f-schwelle"], async () => { meldung(""); await ladeFenster(); });
  el("f-schwelle").addEventListener("input", () => { el("f-schwelle-wert").textContent = "± " + zahl(Number(el("f-schwelle").value), 1) + " %"; });
  bei(["v-start", "v-end", "v-art"], async () => { meldung(""); await ladeVerlauf(); });
  bei(["a-start", "a-end", "b-start", "b-end", "c-art"], async () => { meldung(""); await ladeVergleich(); });
  bei(["p-start", "p-end"], async () => { meldung(""); await ladeProfile(); });
  zeige("fenster");
}
start();
