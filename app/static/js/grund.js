"use strict";
/* Grundlagen: Ansicht und Zustand im Browser, Zahlen, Zeiten, Links, Deal-Güte, Signale (Teil der Oberfläche, Reihenfolge in index.html) */
/* Ansicht je Browser: Reiter, Titelansicht, Filter, aufgeklappte Kästen */
function loadView(){ try{ return JSON.parse(localStorage.getItem("ek.view") || "{}") || {}; }catch(e){ return {}; } }
function saveView(){ try{ localStorage.setItem("ek.view", JSON.stringify({tab:S.tab, tview:S.tview, vf:S.vf, folds:S.folds, mDetails:S.mDetails, sorts:S.sorts, colOrder:S.colOrder, noDlc:S.noDlc, dense:S.dense, lsort:S.lsort, cview:S.cview})); }catch(e){} }
/* Hell, dunkel oder wie das Gerät. Gemerkt je Browser (ek.theme); das Skript im Kopf setzt es
   vor dem ersten Zeichnen, damit nichts aufblitzt. */
const ICO = d => `<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">${d}</svg>`;
/* Leiste über Listen (1.7.77, wie im VR-Navigator 0.11.78): „alle aufklappen“ und „alle zuklappen“ als zwei Symbole vor den Ansichten,
   Pfeile auseinander: aufklappen, zueinander: zuklappen. o.attr hängt weitere Attribute an (etwa data-scope) */
const FOLD_SVG = d => `<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
const FOLD_OPEN = FOLD_SVG("M5 5.5 8 2.5l3 3M5 10.5l3 3 3-3M3 8h10"), FOLD_SHUT = FOLD_SVG("M5 2.5l3 3 3-3M5 13.5l3-3 3 3M3 8h10");
const foldIcons = (act, o = {}) => `<span class="seg gfold" role="group" aria-label="Alle auf- oder zuklappen"><button data-act="${act}" data-v="1"${o.attr || ""} aria-label="alle aufklappen" title="${esc(o.tipOpen || "Alle aufklappen")}"${o.noOpen ? " disabled" : ""}>${FOLD_OPEN}</button><button data-act="${act}" data-v=""${o.attr || ""} aria-label="alle zuklappen" title="${esc(o.tipShut || "Alle zuklappen")}"${o.noShut ? " disabled" : ""}>${FOLD_SHUT}</button></span>`;
/* 1.7.78: Die Symbole für Klappgruppen (data-act foldall) zeigen, was geht: „alle aufklappen“ grau, wenn schon alles
   offen ist, „alle zuklappen“ grau, wenn nichts offen ist. Nach jedem Zeichnen und jedem Auf- oder Zuklappen */
function foldSync(){
  document.querySelectorAll('main .gfold button[data-act="foldall"]').forEach(b => {
    const box = b.dataset.scope ? document.querySelector(b.dataset.scope) : b.closest("details.box") || b.closest(".box");
    const ds = box ? [...box.querySelectorAll("details.cgd, details.npf")] : [];
    b.disabled = !ds.length || (b.dataset.v ? ds.every(d => d.open) : !ds.some(d => d.open));
  });
  // 1.7.82: DLC-Gruppen der Wishlist sind Zeilen mit Knopf, ihr Stand steht in aria-expanded
  const dl = [...document.querySelectorAll("main .radar .dlctog")].map(b => b.getAttribute("aria-expanded") === "true");
  document.querySelectorAll('main .gfold button[data-act="wlfoldall"]').forEach(b => { b.disabled = !dl.length || (b.dataset.v ? dl.every(Boolean) : !dl.some(Boolean)); });
}
const THEMES = [
  ["system", ICO(`<circle cx="8" cy="8" r="6"/><path d="M8 2a6 6 0 0 1 0 12z" fill="currentColor"/>`), "System", "wie dein Gerät"],
  ["light", ICO(`<circle cx="8" cy="8" r="3"/><path d="M8 1v1.5M8 13.5V15M1 8h1.5M13.5 8H15M3 3l1 1M12 12l1 1M3 13l1-1M12 4l1-1"/>`), "Hell", ""],
  ["dark", ICO(`<path d="M13.5 10A6 6 0 0 1 6 2.5a6 6 0 1 0 7.5 7.5z"/>`), "Dunkel", ""]];
function themeNow(){ const t = document.documentElement.dataset.theme; return t === "light" || t === "dark" ? t : "system"; }
/* Farbwahl in den Einstellungen eines Gasts: dieselben drei Knöpfe wie im Menü, der gewählte ist markiert */
const themeWahl = () => `<div class="seg" id="thmWahl">${THEMES.map(([k, ic, l]) => `<button type="button" aria-pressed="${k === themeNow()}" class="${k === themeNow() ? "on" : ""}" data-act="thmset" data-v="${k}">${ic} ${l}</button>`).join("")}</div>`;
const themeName = () => THEMES.find(x => x[0] === themeNow())[2];
function renderTheme(){
  const cur = THEMES.find(x => x[0] === themeNow()), b = $("thmBtn");
  b.innerHTML = cur[1];
  b.title = `Ansicht: ${cur[2]}${cur[3] ? ` (${cur[3]})` : ""}. Klick zum Ändern`;
  b.setAttribute("aria-label", b.title);
  $("thmMenu").innerHTML = THEMES.map(([k, ic, l, h]) =>
    `<button role="menuitemradio" aria-checked="${k === cur[0]}" class="${k === cur[0] ? "on" : ""}" data-act="thmset" data-v="${k}"><span class="ic">${ic}</span>${l}${h ? ` <small class="mut">${h}</small>` : ""}</button>`).join("");
}
function themeMenu(open){ $("thmMenu").hidden = !open; $("thmBtn").setAttribute("aria-expanded", open); }
function setTheme(k){
  if(k === "system") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = k;
  try{ if(k === "system") localStorage.removeItem("ek.theme"); else localStorage.setItem("ek.theme", k); }catch(e){}
  renderTheme(); themeMenu(false);
  if($("thmWahl")){ $("thmWahl").outerHTML = themeWahl(); $("thmName").textContent = themeName(); }
}
/* Reihenfolge (0.61): erst was zu tun ist, dann Wunschliste, Korb und Länder (Einkauf), dann was du hast */
// Der Korb ist ab 0.73 eine Ansicht der Wishlist (Liste | Tabelle | Korb), kein eigener Reiter mehr
// Ab 0.74 vier Reiter: Die Länderkarten (intern weiter `laender`) öffnen sich aus dem Kaufplan, kein eigener Reiter
const TABS = [["jetzt","Jetzt"],["titel","Wishlist"],["sammlung","Sammlung"],["settings","Einstellungen"]];
const V0 = loadView();
if(V0.tab === "korb"){ V0.tab = "titel"; V0.tview = "korb"; }
if(V0.vf === "coll"){ V0.vf = "all"; if(V0.tab === "titel") V0.tab = "sammlung"; }   // bis 0.27 ein Filter im Reiter Titel
const S = {state:null, plans:[], ui:null, tab:TABS.some(t => t[0] === V0.tab) ? V0.tab : "jetzt",
           onlySale:false, collMissing:false, rq:"", vf:V0.vf || "all", tview:["table", "korb"].includes(V0.tview) ? V0.tview : "list",
           cview:V0.cview === "spiele" ? "spiele" : "dlc",     // Sammlung: DLC | Spiele (1.6.1)
           openTitle:null, folds:V0.folds || {}, mDetails:!!V0.mDetails, noDlc:!!V0.noDlc,
           sorts:V0.sorts && typeof V0.sorts === "object" ? V0.sorts : {}, colOrder:V0.colOrder || "tierbest",
           // Ansicht und Sortierung der Länder merkt sich der Browser (0.65), früher der Server
           dense:typeof V0.dense === "boolean" ? V0.dense : null, lsort:V0.lsort || null,
           timer:null, step:"", lastSync:null};
const $ = id => document.getElementById(id);
/* Zahlen in Eingabefeldern mit Komma (0.65): dc zeigt, num0 liest beides */
const dc = v => v === null || v === undefined || v === "" ? "" : String(v).replace(".", ",");
const num0 = v => parseFloat(String(v ?? "").replace(",", "."));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
/* Sortieren per Klick auf Spaltenköpfe: S.sorts[Tabelle] = {k, dir}. Erster Klick aufsteigend,
   zweiter absteigend, dritter zurück zur gewohnten Reihenfolge. Leere Werte stehen immer am Ende. */
function sth(t, k, label, title = "", cls = ""){
  const s = S.sorts[t], on = !!(s && s.k === k);
  return `<th class="sth ${on ? "on" : ""} ${cls}" tabindex="0" data-act="tsort" data-t="${t}" data-k="${esc(k)}" title="${esc(title ? title + " · " : "")}Klick sortiert"${on ? ` aria-sort="${s.dir > 0 ? "ascending" : "descending"}"` : ""}>${label}<span class="sa">${on ? (s.dir > 0 ? "▲" : "▼") : ""}</span></th>`;
}
function sortRows(t, arr, keys){
  const s = S.sorts[t], f = s && keys[s.k];
  if(!f) return arr;
  const empty = v => v === null || v === undefined || v === "" || (typeof v === "number" && !isFinite(v));
  return arr.map((x, i) => [x, f(x), i]).sort((a, b) => {
    const ea = empty(a[1]), eb = empty(b[1]);
    if(ea || eb) return (ea - eb) || (a[2] - b[2]);
    const c = typeof a[1] === "string" ? a[1].localeCompare(b[1], "de") : a[1] - b[1];
    return c * s.dir || (a[2] - b[2]);
  }).map(x => x[0]);
}

// 1.7.55: Reißt die Verbindung ab (WLAN, VPN, Namensauflösung), liest die Oberfläche bis zu zweimal neu, statt gleich einen
// Fehler zu zeigen. Nur beim Lesen: ein POST könnte schon angekommen sein
const API_WAIT = [700, 2500];
async function apiText(path, opt, again){
  for(let i = 0; ; i++){
    try{ const r = await fetch(path, opt); return [r, await r.text()]; }
    catch(e){
      if(!again || i >= API_WAIT.length) throw new Error("Server nicht erreichbar, die Verbindung brach ab");
      await new Promise(done => setTimeout(done, API_WAIT[i]));
    }
  }
}
async function api(path, body){
  const [r, text] = await apiText(path, body === undefined ? {} :
    {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)}, body === undefined);
  const j = JSON.parse(text);
  if(!r.ok){
    // Gast-Modus (1.7.61): eine Meldung für alle Wege; wer den Fehler fängt, zeigt mit `gast` keine zweite (failed)
    if(j.gast) Zugang.abgelehnt(j.error);
    throw Object.assign(new Error(j.error || r.status), {gast: j.gast});
  }
  return j;
}
const failed = (err, text = "Fehler") => { if(!err.gast) toast(`${text}: ${err.message}`); };

/* ---------- Zahlen, Zeiten, Links ---------- */
const DIGITS = {};
function digits(cur){
  if(!(cur in DIGITS)){
    try{ DIGITS[cur] = new Intl.NumberFormat("de-DE",{style:"currency",currency:cur}).resolvedOptions().maximumFractionDigits; }
    catch(e){ DIGITS[cur] = 2; }
  }
  return DIGITS[cur];
}
// Ein Format je Währung, einmal gebaut (1.7.5): neu je Aufruf kostete die Tabelle der Wishlist über eine Sekunde
const MONEY = {};
function money(n, cur){
  if(n === null || n === undefined) return "–";
  cur = cur || "EUR";
  try{ return (MONEY[cur] = MONEY[cur] || new Intl.NumberFormat("de-DE",{style:"currency",currency:cur})).format(n); }
  catch(e){ return n.toFixed(2).replace(".",",") + " " + cur; }
}
function num(n, cur){   // Landeswährung ohne Zeichen, für enge Spalten; Euro immer mit €
  if(n === null || n === undefined) return "–";
  if(!cur || cur === "EUR") return eur(n);
  const d = digits(cur);
  return n.toLocaleString("de-DE",{minimumFractionDigits:d, maximumFractionDigits:d});
}
const eur = n => money(n, "EUR");
const APPROX = `<span class="approx" title="geschätzt: Guthaben zum Kurs plus pauschalem Aufschlag, weil für das Land kein Kartenpreis lesbar ist">≈</span>`;
const ax = x => x && x.est ? APPROX : "";   // Kennzeichen für geschätzte Europreise
// Sprachfassung: DE✓ bestätigt (oder dasselbe Produkt wie im deutschen eShop), sonst Hinweis
function langTag(x, all){
  if(!x) return "";
  if(x.lang === "de") return `<span class="lgt de" title="Deutsche Fassung in dieser Region bestätigt">DE✓</span>`;
  if(x.lang === "same" && all) return `<span class="lgt de" title="Dieselbe Fassung wie im deutschen eShop">DE✓</span>`;
  if(x.lang === "no") return `<span class="lgt no" title="Andere Fassung als im deutschen eShop, ohne Deutsch">andere Fassung</span>`;
  return "";
}
function endCell(iso, prefix, more, mark){
  if(!iso) return "";
  const d = new Date(iso);
  if(isNaN(d)) return "";
  const full = d.toLocaleString("de-DE",{weekday:"short",day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit"});
  const day = x => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const diff = Math.round((day(d) - day(new Date())) / 86400000);
  let text = d.toLocaleDateString("de-DE",{day:"2-digit",month:"2-digit"}), cls = "";
  if(diff <= 0){ text = "heute"; cls = "today"; }
  else if(diff === 1){ text = "morgen"; cls = "soon"; }
  else if(diff === 2 || mark){ cls = "soon"; }   // mark (1.5.1): jedes Datum hervorgehoben, etwa in „enden bald“
  return `<span class="${cls}" title="Angebot endet ${esc(full)}${esc(more || "")}">${diff <= 1 ? "" : (prefix || "")}${text}</span>`;
}
function ago(iso){
  if(!iso) return "noch nie";
  const min = Math.max(0, Math.round((Date.now() - new Date(iso)) / 60000));
  if(min < 2) return "gerade eben";
  if(min < 90) return `vor ${min} Min.`;
  if(min < 48 * 60) return `vor ${Math.round(min / 60)} Std.`;
  return `vor ${Math.round(min / 1440)} Tagen`;
}
const clock = d => d.toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
/* "morgen " oder "15.10. " vor einer Uhrzeit, die nicht mehr heute ist */
function whenDay(d){
  const day = x => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
  const n = Math.round((day(d) - day(new Date())) / 86400000);
  return n <= 0 ? "" : n === 1 ? "morgen " : d.toLocaleDateString("de-DE", {day:"2-digit", month:"2-digit"}) + " ";
}
function toast(msg, undo){
  document.querySelectorAll(".toast").forEach(t => t.remove());
  const t = document.createElement("div");
  t.className = "toast"; t.textContent = msg;
  if(undo){
    const b = document.createElement("button");
    b.textContent = "Rückgängig";
    b.onclick = () => { t.remove(); undo(); };
    t.appendChild(b);
  }
  document.body.appendChild(t);
  setTimeout(() => t.remove(), undo ? 7000 : 2600);
}
const country = code => S.state.countries.find(c => c.code === code) || {name: code, lang: "en"};
const shopOf = code => code ? (country(code).shop || code) : "DE";   // DG nutzt den deutschen eShop
// Ohne Land (0.82.3) zeigt DekuDeals die dort eingestellte Länderansicht; mit Land (Preis in einer
// Länderspalte) die Ansicht dieses Shops
/* Namen vergleichen wie der Server (planner.short, 1.1.9): ohne Groß- und Kleinschreibung, typografische
   und gerade Apostrophe gleich („Luigi’s“ und „Luigi's“) */
const sameT = t => String(t || "").toLowerCase().replace(/[’‘`´]/g, "'");
/* DLC zweizeilig wie in Liste und Karten (in der Liste seit 1.1.10, in Tabelle und Korb seit 1.2.0):
   oben klein das Spiel, darunter der DLC ohne den Namen des Spiels davor */
function dlcLabel(r){
  const t = r.title || "", g = r.dlc_of;
  if(!g) return esc(t);
  const rest = sameT(t).startsWith(sameT(g)) ? t.slice(g.length).replace(/^[\s:–\-+]+/, "") : "";
  return rest.length > 2 ? `<small class="gm">${esc(g)}:</small><br>${esc(rest)}` : r.extra ? `<small class="gm">${esc(g)}:</small><br>${esc(t)}` : esc(t);
}
const deku = (slug, code) => `https://www.dekudeals.com/items/${encodeURIComponent(slug)}${code ? `?country=${shopOf(code).toLowerCase()}` : ""}`;
// Suche bei eShop-Prices nur mit Buchstaben und Ziffern: Zeichen wie & oder : finden dort nichts
const epSearch = title => `https://eshop-prices.com/games?q=${String(title).replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(" ").map(encodeURIComponent).join("+")}&currency=EUR`;
function shopUrl(code, nsuid){   // Produktseite im eShop des Landes
  if(!nsuid) return null;
  const kind = String(nsuid).startsWith("7001") ? "titles" : String(nsuid).startsWith("7007") ? "bundles" : null;
  return kind ? `https://ec.nintendo.com/${shopOf(code)}/${country(code).lang}/${kind}/${nsuid}` : null;
}
/* Landespreis verlinkt den Verlauf bei DekuDeals, der Europreis die eShop-Seite */
function priceLink(slug, code, text, x, cur){
  const tip = (x && x.eur !== undefined && String(text).includes("€") ? compose(code, x) + " · " : "") +
    "Klick öffnet den Preisverlauf bei DekuDeals" + (x && x.low !== null && x.low !== undefined ? ` · Landestief ${money(x.low, cur)}` : "");
  return `<a class="pl" href="${deku(slug, code)}" target="_blank" rel="noopener" title="${esc(tip)}">${text}</a>`;
}
/* Woraus sich ein Europreis zusammensetzt: Shop-Preis, Steuer, Kurs, Zahlweg */
function compose(code, x){
  const p = S.state.pay[code];
  if(!p || x.eur === null || x.eur === undefined) return "";
  // Eigenes Angebot (ab 0.62): Code beim Händler, mit Kreditkarte bezahlt, im Konto des Landes eingelöst
  if(x.own) return `${x.own.src}-Code ${money(x.local, p.currency)} (${x.own.read ? `gelesen ${stamp(x.own.read)}` : "von dir eingetragen"}) · Kreditkarte zum Mittelkurs plus ${pctTxt(S.state.settings.card_fee_pct)} Gebühr = ${eur(x.eur)} · einlösen im Konto ${country(code).name}` +
    (x.own.eshop !== null && x.own.eshop !== undefined ? ` · im eShop ${eur(x.own.eshop)}` : " · im eShop dort nicht kaufbar");
  const cur = p.currency, parts = [];
  const net = x.net ?? x.local;
  parts.push(`eShop ${money(net, cur)}` + (p.tax ? ` + ${String(p.tax).replace(".", ",")} % Steuer = ${money(x.local, cur)}` : ""));
  if(p.via === "eur") return parts[0] + ", exakter Betrag";
  if(cur === "EUR" && x.alone && x.alone.cards.length){
    const a = x.alone, cards = a.cards.map(c => `${c.count}× ${eur(c.face)}`).join(" + ");
    return parts.concat(`Guthaben passend gekauft: ${cards} für ${eur(a.eur)}` + (a.rest ? `, ${eur(a.rest)} bleiben als Rest auf dem Konto` : "")).join(" · ") + ` · anteilig ${eur(x.eur)}`;
  }
  if(cur === "EUR" && p.card) return parts.concat(`Guthabenkarte ${eur(p.card.face)} für ${eur(p.card.cost)}${cardSrc(p.card)}, Faktor ${fac(p.card.factor)}, ein Rest bleibt auf dem Konto`).join(" · ") + ` · ergibt ${eur(x.eur)}`;
  parts.push(`Mittelkurs 1 € = ${p.rate.toLocaleString("de-DE", {maximumFractionDigits: p.rate > 20 ? 1 : 3})} ${cur}` +
    (S.state.fx_updated ? ` (Stand ${fxDate()})` : ""));
  if(p.via === "card") parts.push(`Kartenzahlung plus ${pctTxt(p.fee)} Fremdwährungsgebühr, die Bank rechnet mit eigenem Kurs`);
  else if(x.alone && x.alone.cards.length){
    // Guthaben passend zu diesem Titel gekauft; der Rest bleibt auf dem Konto und zählt nicht
    const a = x.alone, cards = a.cards.map(c => `${c.count}× ${money(c.face, cur)}`).join(" + ");
    return parts.concat(`Guthaben passend gekauft: ${cards} für ${eur(a.eur)}` +
      (a.rest ? `, davon ${money(x.local, cur)} für den Titel, ${money(a.rest, cur)} bleiben als Rest` : "")).join(" · ") +
      ` · anteilig ${x.est ? "ungefähr " : ""}${eur(x.eur)}`;
  }
  else if(p.card) parts.push(`Guthabenkarte ${money(p.card.face, cur)} (Wert ${eur(p.card.value)}) für ${eur(p.card.cost)}${cardSrc(p.card)}, Faktor ${fac(p.card.factor)}`);
  else if(p.at_rate) parts.push(`Guthaben in festen Werten zum Kurs${p.fee ? ` plus ${pctTxt(p.fee)} Gebühr deiner Karte` : ""}`);
  else parts.push(`Guthaben geschätzt mit Kurs ${p.markup >= 0 ? "+" : ""}${pctTxt(p.markup)}, weil kein Kartenpreis bekannt ist`);
  return parts.join(" · ") + ` · ergibt ${x.est ? "ungefähr " : ""}${eur(x.eur)}` + aloneTxt(x, cur);
}
/* Woher ein Kartenpreis stammt, für Tooltips */
const cardSrc = k => k.live ? ` (Shop-Preis vom ${stamp(k.live)}${feeTxt(k.fee, k.fee_eur)})` : "";
const feeTxt = (pct, fix) => pct || fix ? ` mit Servicegebühr ${[fix ? eur(fix) : "", pct ? pctTxt(pct) : ""].filter(Boolean).join(" + ")}` : "";
const stamp = sec => new Date(sec * 1000).toLocaleString("de-DE", {day:"2-digit", month:"2-digit", hour:"2-digit", minute:"2-digit"});
/* Faktor einer Guthabenkarte: Preis ÷ Wert zum Mittelkurs (0.53) */
const fac = f => f === null || f === undefined ? "–" : f.toLocaleString("de-DE", {minimumFractionDigits: 2, maximumFractionDigits: 2});
const RATE_CLS = {top: "gn", good: "gn", cheaper: "gn", ok: "", same: "", bad: "warnc", dearer: "abv"};
const rateCls = r => r && r.level ? RATE_CLS[r.level] ?? "" : "";
const rateHtml = r => r ? `<span class="${r.level ? RATE_CLS[r.level] ?? "" : "mut"}"${r.best ? ` title="Maßstab: ${r.level === "cheaper" || r.level === "dearer" || r.level === "same" ? "Faktor deiner Kreditkarte" : "bester Faktor dieser Karte in 90 Tagen"} ${fac(r.best)}"` : ""}>${esc(r.text)}</span>` : "";
/* Guthabenkarten eines Landes für die Einstellungen: Wert, Preis, Faktor, Bewertung */
function cardRows(code){ return (S.state.card_status || {})[code] || []; }
// Kartenpreise prüfen (1.7.31): Erinnert nur, wenn eine lieferbare Karte von Hand eingetragene Werte nutzt, also
// in den letzten 14 Tagen keinen Preis aus ihrem Shop-Link bekam. Gelesene Links halten sich selbst aktuell.
// Karten nur mit Wert, ohne Preis und ohne Link (1.7.36) gelten zum Kurs des Tages, etwa Guthaben-Codes mit
// festem Yen-Betrag: Da gibt es nichts zu prüfen
function cardsOld(code){
  const x = S.state.settings.countries[code] || {};
  // 1.7.75: Eine Karte, die seit 30 Tagen durchgehend auffällig teuer ist (Faktor über 1,60), auch bei jüngerem Stand der Kartenliste
  if(cardRows(code).some(r => r.stock && r.dear_days >= r.dear_after)) return true;
  if(!x.cards || !x.cards_checked || Date.now() - new Date(x.cards_checked) <= 30 * 86400000) return false;
  const rows = cardRows(code).filter(r => r.stock);
  const fresh = r => (r.live && Date.now() / 1000 - r.live < 14 * 86400) || (!r.url && r.cost === null);
  return !rows.length || rows.some(r => !fresh(r));
}
// Warum „Kartenpreise prüfen“ (1.7.75): der Grund der ersten Karte ohne frischen Shop-Preis, nicht pauschal
// „von Hand eingetragen“. Eine Karte mit Link nennt den Fehler ihres letzten Abrufs
function cardsWhy(code){
  const rows = cardRows(code).filter(r => r.stock), cur = (S.state.pay[code] || {}).currency || "";
  const d = rows.find(r => r.dear_days >= r.dear_after);
  const name = r => `${String(r.face).replace(".", ",")} ${cur}`.trim();
  if(d) return `${name(d)}: seit ${d.dear_days} Tagen auffällig teuer (Faktor ${d.factor.toFixed(2).replace(".", ",")}), Link oder Shop prüfen`;
  const r = rows.find(r => !((r.live && Date.now() / 1000 - r.live < 14 * 86400) || (!r.url && r.cost === null)));
  if(!r) return rows.length ? "" : "keine lieferbare Karte";
  const face = name(r);
  if(!r.url) return "von Hand eingetragen, älter als 30 Tage";
  if(r.error) return `${face}: ${r.error}`;
  return r.live ? `${face}: Shop-Preis älter als 14 Tage` : `${face}: noch kein Shop-Preis`;
}
function cardSummary(code){
  const rows = cardRows(code).filter(r => r.stock && r.factor !== null), pi = S.state.pay[code] || {};
  if(!rows.length) return "";
  const best = rows.reduce((a, r) => r.factor < a.factor ? r : a);
  const x = S.state.settings.countries[code] || {};
  const verdict = x.pay === "auto" || x.pay === "card" ? (best.rating && best.rating.level === "cheaper" ? "Guthaben günstiger" : "Kreditkarte günstiger")
    : pi.rating && pi.rating.text ? pi.rating.text.split(",")[0] : "";
  const vc = verdict === "Guthaben günstiger" ? "gn" : verdict === "Kreditkarte günstiger" ? "" : pi.rating && pi.rating.level ? rateCls(pi.rating) : "mut";
  return ` · bester Faktor <span class="${rateCls(best.rating)}">${fac(best.factor)}</span>${verdict ? ` · <span class="${vc}">${esc(verdict)}</span>` : ""}`;
}
function cardTable(code, cur){
  const rows = cardRows(code);
  if(!rows.length) return "";
  const price = r => {
    if(r.live) return `<span title="Shop-Preis vom ${stamp(r.live)}${feeTxt(r.fee, r.fee_eur)}">${eur(r.cost)}</span> <small class="mut">Shop, ${new Date(r.live * 1000).toLocaleDateString("de-DE", {day:"2-digit", month:"2-digit"})}${r.fee || r.fee_eur ? ", mit Gebühr" : ""}</small>` +
      (r.error ? ` <small class="warnc" title="Der letzte Abruf scheiterte. Der zuletzt gelesene Preis gilt bis zu 14 Tage weiter.">letzter Abruf: ${esc(r.error)}</small>` : "");
    if(r.url && r.checked) return `${r.manual === null ? "–" : `${eur(r.manual)} <small class="mut">eingetragen</small>`} <small class="warnc">${esc(r.error || "kein Preis")}</small>`;
    if(r.url && r.manual === null) return `<small class="mut">wird beim nächsten Abgleich gelesen</small>`;
    if(r.cost !== null) return `${eur(r.cost)} <small class="mut">eingetragen</small>`;
    return `<small class="mut">zum Kurs</small>`;
  };
  return `<table class="cards"><thead><tr><th>Karte</th><th title="Wert zum Mittelkurs">Wert</th><th>Preis</th><th title="Preis ÷ Wert. 1,00 heißt: Guthaben zum Kurs. 0,85 heißt: 100 € Guthaben kosten 85 €.">Faktor</th><th>Bewertung</th></tr></thead><tbody>${rows.map(r =>
    `<tr class="${r.stock ? "" : "mut"}"><td>${cur ? money(r.face, cur) : num(r.face)}</td><td>${r.value === null ? "–" : eur(r.value)}</td><td>${price(r)}</td>
      <td class="${r.stock ? rateCls(r.rating) : ""}">${fac(r.factor)}</td><td>${r.stock ? rateHtml(r.rating) : "nicht vorrätig"}${r.used ? ` <span class="chip" title="Diese Karte rechnet das Tool für die Preise dieses Landes">genutzt</span>` : ""}</td></tr>`).join("")}</tbody></table>`;
}
/* Einzelkauf: welche Karten ein Titel allein braucht und was übrig bleibt */
function aloneTxt(x, cur){
  const a = x.alone;
  if(!a) return "";
  const cards = a.cards.map(c => `${c.count}× ${money(c.face, cur)}`).join(" + ");
  return ` · allein gekauft: ${eur(a.eur)}${cards ? ` (${cards}${a.rest ? `, Rest ${money(a.rest, cur)}` : ""})` : ""}`;
}
const pctTxt = v => String(v ?? "").replace(".", ",") + " %";
function fxStamp(){
  const d = new Date(S.state.fx_updated);
  return isNaN(d) ? (S.state.fx_updated || "–") : d.toLocaleString("de-DE", {day:"2-digit", month:"2-digit", year:"numeric", hour:"2-digit", minute:"2-digit"});
}
function fxDate(){
  const d = new Date(S.state.fx_updated);
  return isNaN(d) ? S.state.fx_updated : d.toLocaleDateString("de-DE");
}
function buyLink(code, x, text){
  if(x.own && x.own.url) return `<a class="pl" href="${esc(x.own.url)}" target="_blank" rel="noopener" title="${esc(compose(code, x))} · Klick öffnet ${esc(x.own.src)}">${text}</a>`;
  const url = shopUrl(code, x.nsuid), tip = esc(compose(code, x));
  return url ? `<a class="pl" href="${url}" target="_blank" rel="noopener" title="${tip} · Klick öffnet den eShop ${esc(country(code).name)}">${text}</a>`
             : `<span title="${tip}">${text}</span>`;
}
/* Preis als Link (0.99.4): in den eShop des Lands, ohne eShop-Seite zum Verlauf bei DekuDeals */
function shopLink(slug, code, x, text, cur){
  return (x.own && x.own.url) || shopUrl(code, x.nsuid) ? buyLink(code, x, text) : priceLink(slug, code, text, x, cur);
}
function costTip(p){
  const own = p.direct_n ? ` · dazu ${p.direct_n === 1 ? "ein eigenes Angebot" : `${p.direct_n} eigene Angebote`} (Codes) für ${eur(p.direct)}, mit Kreditkarte bezahlt` : "";
  return costTip0(p) + own;
}
function costTip0(p){
  if(p.is_ref){
    const c = (S.state.pay[p.code] || {}).card;
    return c ? `Kauf in Deutschland mit Guthabenkarten: ${eur(c.face)} für ${eur(c.cost)}, ein Rest bleibt auf dem Konto` : "Kauf in Deutschland, exakter Betrag";
  }
  const info = S.state.pay[p.code] || {};
  if(p.via === "card") return `Per Karte: ${money(p.total, p.currency)} zum Mittelkurs plus ${pctTxt(info.fee)} Gebühr. Die Abrechnung deiner Bank kann leicht abweichen.`;
  if(p.estimated) return `Geschätzt: ${money(p.total, p.currency)} zum Kurs ${info.markup >= 0 ? "+" : ""}${String(info.markup ?? "").replace(".", ",")} %, weil keine Guthabenkarten eingetragen sind`;
  const sum = p.cards.reduce((a, c) => a + c.count * c.face, 0);
  return `Guthabenkarten über ${money(sum, p.currency)} für ${eur(p.cost)}` + (p.rest ? `, davon bleiben ${money(p.rest, p.currency)} als Rest` : ", kein Rest");
}

/* ---------- Deal-Güte ---------- */
const MARK = {best:"Bestpreis über alle Länder", low:"Tiefstpreis dieses Landes", sale:"Angebot über dem Tiefstpreis"};
function markTip(x, cur){
  return [MARK[x.mark] || "kein Angebot",
    x.gap ? `${x.gap} % über Bestpreis` : "",
    x.champ !== null && x.champ !== undefined ? `Bestpreis ${eur(x.champ)} in ${country(x.champ_code).name}` : "",
    x.low !== null && x.low !== undefined ? `Landestief ${money(x.low, cur)}` : "Landestief noch nicht geladen"].filter(Boolean).join(" · ");
}

/* ---------- Zustand ---------- */
const planBody = (basket = []) => ({overrides:S.ui.overrides, must:[], basket});
/* Ein Gast (1.7.61) beginnt mit der Auswahl des Servers. Seine erste Änderung an Korb, Zielpreisen oder Kaufplan macht
   daraus eine eigene: Sie liegt nur in diesem Browser und geht zum Rechnen mit der Anfrage mit */
const GAST_UI = "ek.gast";
function guestUi(){
  if(!Zugang.gast()) return null;
  try{ return JSON.parse(localStorage.getItem(GAST_UI) || "null"); }catch(e){ return null; }
}
async function saveUi(){
  if(Zugang.gast()){
    try{ localStorage.setItem(GAST_UI, JSON.stringify(S.ui)); }catch(e){ toast("Nicht gemerkt: Der Browser speichert nichts"); }
    return;
  }
  return api("/api/ui", S.ui).catch(err => failed(err, "Nicht gespeichert"));
}
const loadKauf = async () => { S.kauf = Zugang.gast() ? await api("/api/kaufplan", {ui: S.ui}) : await api("/api/kaufplan"); };
function migrateLocal(){   // frühere Versionen merkten sich den Korb im Browser
  if(Zugang.gast()) return;
  try{
    const b = JSON.parse(localStorage.getItem("ek.basket") || "null");
    const o = JSON.parse(localStorage.getItem("ek.overrides") || "null");
    const empty = !S.ui.basket && !Object.keys(S.ui.overrides).length;
    if(empty && ((Array.isArray(b) && b.length) || (o && Object.keys(o).length))){
      if(Array.isArray(b) && b.length) S.ui.basket = b;
      if(o) S.ui.overrides = o;
      saveUi();
    }
    localStorage.removeItem("ek.basket"); localStorage.removeItem("ek.overrides"); localStorage.removeItem("ek.dense");
  }catch(e){}
}
const planKey = () => JSON.stringify([S.ui.basket, S.ui.overrides]);   // was der Server für die Pläne aus der Auswahl liest
async function loadPlans(save){
  if(save && Zugang.gast()) await saveUi();
  // Länder zeigen immer die Körbe je Land; der gemeinsame Korb (Wishlist, Ansicht Korb) rechnet extra (0.59).
  // Alles in einer Anfrage (0.99): ein Datenstand für alle drei, und mit `save` speichert der Server
  // die Auswahl vorher, statt dass Speichern und Rechnen gleichzeitig laufen
  // Ohne eigene Änderung fragt sie ohne Inhalt (1.7.86): dann reicht 304, wenn der Browser genau diesen Stand schon hat
  const r = !save && !guestUi() && planKey() === S.uiKey ? await api("/api/plaene") : await api("/api/plaene", Object.assign({basket: S.ui.basket, overrides: S.ui.overrides}, save || Zugang.gast() ? {ui: S.ui} : {}));
  S.plans = r.plans;
  S.bplans = r.bplans; S.mix = r.mix;
  S.kauf = r.kauf;
}
async function refresh(){
  S.state = await api("/api/state");
  Zugang.setze(S.state.zugang);
  const own = guestUi();       // eigene Zielpreise ändern die Urteile: der Server rechnet mit ihnen
  if(own) S.state = await api("/api/state", {ui: own});
  S.ui = S.state.ui;
  S.uiKey = planKey();
  if(S.dense === null) S.dense = S.ui.dense !== false;
  if(!S.lsort) S.lsort = S.ui.sort || "optimum";
  S.lastSync = S.state.last_sync;
  migrateLocal();
  if(S.ui.basket){   // Titel, die nicht mehr auf der Wishlist stehen, fallen aus dem Korb
    const known = new Set(S.state.matrix.rows.map(r => r.slug).concat((S.state.nso_items || []).map(x => x.slug)));
    S.ui.basket = S.ui.basket.filter(s => known.has(s));
    if(!S.ui.basket.length) S.ui.basket = null;
  }
  // Beim ersten Laden gleich zeichnen, was schon da ist; Kaufplan und Körbe folgen (0.77)
  if(!S.drawn){ S.drawn = true; render(); }
  await loadPlans();
  render();
  watch();
}
async function replan(){
  if(S.ui.basket && !S.ui.basket.length) S.ui.basket = null;
  await loadPlans(true);
  render();
}
/* Änderung mit Rückweg: merkt sich den Stand davor */
async function change(label, fn){
  const before = JSON.stringify(S.ui);
  fn();
  await replan();
  toast(label, async () => { S.ui = JSON.parse(before); await replan(); });
}
function watch(){
  if(S.timer || !S.state.status.running) return;
  S.timer = setInterval(async () => {
    const st = await api("/api/status");
    const stepChanged = st.step !== S.step;
    S.step = st.step;
    S.state.status = st;
    if(!st.running){
      clearInterval(S.timer); S.timer = null;
      try{ await refresh(); }catch(e){ toast("Fehler beim Neuladen: " + e.message); }
      toast(st.ok ? "Abgleich fertig" : "Abgleich fehlgeschlagen");
    }
    else if(stepChanged && /^(Sprachen|Tiefstpreise)/.test(st.step)){ await refresh(); }   // Preise sind da
    else renderHead();
    showLog(st.log);
  }, 2000);
}
/* Offene Seite hält sich selbst aktuell */
setInterval(async () => {
  if(!S.state || S.timer || document.hidden) return;
  try{
    const st = await api("/api/status");
    if(st.running){ S.state.status = st; renderHead(); watch(); }
    else if(st.last_sync !== S.lastSync && S.tab !== "settings") await refresh();
    else renderHead();
  }catch(e){}
}, 60000);

/* Protokoll: neueste Zeile unten, die Box folgt ihr, solange du nicht hochgescrollt hast */
/* Der Server schreibt UTC, angezeigt wird die Uhrzeit deines Browsers */
function localStamp(line){
  const m = /^(\d\d):(\d\d):(\d\d)( .*)$/s.exec(line);
  if(!m) return line;
  const d = new Date(); d.setUTCHours(+m[1], +m[2], +m[3], 0);
  return d.toLocaleTimeString("de-DE") + m[4];
}
function showLog(lines){
  const l = $("log");
  if(!l) return;
  const atEnd = l.scrollHeight - l.scrollTop - l.clientHeight < 30;
  const st = S.state.status || {};
  const head = st.started ? `Abgleich vom ${new Date(st.started).toLocaleString("de-DE")}, v${S.state.version}${st.running ? ", läuft" : st.ok === false ? ", fehlgeschlagen" : ""}\n` : "";
  l.textContent = (lines || []).length ? head + lines.map(localStamp).join("\n") : "Noch kein Protokoll seit dem letzten Neustart.";
  if(atEnd || !l.dataset.seen){ l.scrollTop = l.scrollHeight; l.dataset.seen = "1"; }
}
function renderHead(){
  const st = S.state.status, hours = S.state.settings.refresh_hours || 6;
  const m = $("meta");
  if(st.running){
    m.textContent = `${st.step}${st.total ? ` (${st.done}/${st.total})` : ""} …`;
  } else {
    const last = S.state.last_sync ? new Date(S.state.last_sync) : null;
    const stale = last && Date.now() - last > 2 * hours * 3600000;
    const auto = S.state.settings.auto_sync !== false;    // 1.7.4: automatischer Abgleich abschaltbar
    let next = last && auto ? new Date(+last + hours * 3600000) : null;
    if(auto && st.boot_sync && (!next || new Date(st.boot_sync) < next)) next = new Date(st.boot_sync);   // einmal nach dem Start
    m.innerHTML = `<span class="${stale && auto ? "warnc" : ""}" title="${last ? esc(last.toLocaleString("de-DE")) : ""}">Stand ${ago(S.state.last_sync)}</span>` +
      (!auto ? " · Abgleich nur von Hand" : "") +
      (next ? ` · nächster Abgleich ${next < new Date() ? "in Kürze" : "ca. " + whenDay(next) + clock(next)}` : "") +
      ` · ${S.state.item_count} Titel`;
  }
  renderVersion();
  $("syncBtn").disabled = st.running;
  $("nav").innerHTML = TABS.map(([k,l]) =>
    `<button data-act="tab" data-tab="${k}" class="${S.tab===k?"on":""}">${l}</button>`).join("");
}

/* Version in der Kopfzeile wie im Pokédex (1.7.35): Pille rechts neben der Ansicht, farbig solange ungesehen.
   Nach einem Update einmal ein Hinweis mit den Punkten der neuen Version; wer das Tool zum ersten Mal
   öffnet, bekommt keinen Hinweis, nur die Version. Die Punkte kommen bei Bedarf über /api/neuigkeiten. */
const VERSION_SEEN = "ek.version";
function renderVersion(){
  const v = S.state.version;
  if(!v) return;
  let seen = v;
  try{
    seen = localStorage.getItem(VERSION_SEEN);
    if(seen === null){ localStorage.setItem(VERSION_SEEN, v); seen = v; }
  }catch(e){ seen = v; }
  const neu = seen !== v, b = $("ver");
  b.hidden = false; b.textContent = `v${v}`; b.classList.toggle("frisch", neu);
  b.setAttribute("aria-label", `Version ${v} – Was ist neu?`);
  const box = $("neu");
  if(!neu){ if(box.innerHTML){ box.innerHTML = ""; fitMatrix(); } return; }
  const cur = S.neuCur && S.neuCur[0] === v ? S.neuCur : null;
  const html = `<div class="note neu"><b>Neu in Version ${esc(v)}</b>${cur ? `<ul>${cur[2].map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}` +
    (S.neuErr ? `<div class="hint">Die Punkte dieser Version ließen sich nicht laden (${esc(S.neuErr)}).</div>` : "") +
    `<div><button type="button" data-act="neu" aria-haspopup="dialog">Alle Versionen</button> <button type="button" class="primary" data-act="neuok">Verstanden</button></div></div>`;
  if(box.innerHTML !== html){ box.innerHTML = html; fitMatrix(); }
  if(!cur && !S.neuErr && !S.neuLoad){
    S.neuLoad = true;
    api("/api/neuigkeiten?version=" + encodeURIComponent(v)).then(d => { S.neuCur = d[0] || [v, "", []]; }, e => { S.neuErr = e.message; })
      .finally(() => { S.neuLoad = false; renderVersion(); });
  }
}
function versionSeen(){
  try{ localStorage.setItem(VERSION_SEEN, S.state.version); }catch(e){}
  renderVersion();
  $("ver").focus();
}
async function showVersions(){
  const d = $("vdlg"), body = $("vdlgBody");
  if(!S.neuAll) body.textContent = "Versionshinweise werden geladen …";
  if(!d.open) d.showModal();
  try{
    const all = S.neuAll || (S.neuAll = await api("/api/neuigkeiten"));
    body.innerHTML = all.map(([v, date, notes]) =>
      `<h3>Version ${esc(v)} <span class="hint">${esc(date)}</span></h3>` +
      `<ul>${notes.map(note => `<li>${esc(note)}</li>`).join("")}</ul>`).join("");
  }catch(e){ body.innerHTML = `<p class="hint">Die Versionsgeschichte ließ sich nicht laden: ${esc(e.message)}</p>`; }
}
// Klick neben den Dialog (auf den abgedunkelten Rand) schließt ihn
$("vdlg").addEventListener("click", e => { if(e.target === $("vdlg")) $("vdlg").close(); });

function banners(){
  if(Zugang.gast()) return "";       // Hinweise zum Abgleich: nur für Geräte, die etwas daran ändern können
  let h = "";
  const st = S.state.status;
  if(!S.state.settings.wishlist_url)
    h += `<div class="banner">Trage unter Einstellungen deinen DekuDeals-Wishlist-Link ein und klicke auf Aktualisieren.</div>`;
  else if(!S.state.last_sync && !st.running)
    h += `<div class="banner">Noch kein Abgleich. Der erste Lauf sucht die Titel-IDs und dauert einige Minuten.</div>`;
  // Notbetrieb (0.84): DekuDeals gesperrt oder nicht lesbar, das Tool rechnet mit den zuletzt gelesenen Listen
  const fb = S.state.fallback;
  if(fb && !st.running){
    const when = fb.wishlist_at ? `vom ${esc(dmy(fb.wishlist_at))}` : "vom letzten Lesen";
    const why = fb.until ? `DekuDeals hat gesperrt und ruht bis ${esc(dmy(fb.until))}, ${esc(clock(new Date(fb.until)))}`
      : fb.error ? `DekuDeals ist gerade nicht lesbar (${esc(fb.error)})` : `Die Wishlist wurde seit ${when.replace("vom ", "dem ")} nicht mehr gelesen`;
    h += `<div class="banner"><b>Notbetrieb:</b> ${why}. Es gelten Wishlist und Sammlung ${when}, Tiefstpreise, DLC und Pakete vom letzten Lesen; Preise, Kurse und Kartenpreise sind aktuell.
      <button class="link" data-act="showlog">Protokoll öffnen</button></div>`;
  }
  const warn = ((S.state.checks || {}).warnings || []);
  if(warn.length && !st.running)
    h += `<div class="banner">Selbstprüfung nach dem letzten Abgleich: ${warn.map(esc).join(" · ")}.
      <button class="link" data-act="showlog">Protokoll öffnen</button></div>`;
  if(S.state.platz_knapp != null)
    h += `<div class="banner"><b>Speicherplatz knapp:</b> Auf dem Laufwerk des Datenordners sind nur noch ${esc(fmtBytes(S.state.platz_knapp * 1048576))} frei. Neue Bilder warten, Preise laufen weiter.
      <button class="link" data-act="zeige" data-v="speicher">Belegung ansehen</button></div>`;
  if(st.ok === false){
    const last = (st.log || []).filter(l => !/Abbruch|^\s/.test(l.slice(9))).pop() || "";
    const why = (st.log || []).filter(l => /Abbruch/.test(l)).pop() || last;
    h += `<div class="banner">Letzter Abgleich fehlgeschlagen: ${esc(why.replace(/^\S+ (Abbruch: )?/, ""))}.
      <button class="link" data-act="showlog">Protokoll öffnen</button></div>`;
  }
  return h;
}
let fitMatrix = () => {}, showStick = () => {};
/* Sofort kopieren, noch im Klick: Öffnet der Klick einen neuen Tab, verliert die Seite den Fokus,
   und navigator.clipboard lehnt danach ab (Firefox). execCommand kopiert synchron (0.57.1). */
function copyNow(text){
  const t = document.createElement("textarea");
  t.value = text; t.style.cssText = "position:fixed;top:0;left:0;opacity:0";
  const back = document.activeElement;
  document.body.appendChild(t); t.focus(); t.select();   // Firefox kopiert nur aus dem fokussierten Feld (0.58)
  let ok = false;
  try{ ok = document.execCommand("copy"); }catch(e){}
  t.remove();
  if(back && back.focus) back.focus();
  if(!ok) try{ navigator.clipboard.writeText(text); }catch(e){}
}
/* Karten ohne Lücken (0.96): Jede Karte belegt so viele 1-px-Zeilen, wie sie hoch ist. So rückt Schritt 3
   direkt unter Schritt 1, auch wenn Schritt 2 daneben lang ist; die Reihenfolge bleibt 1, 2, 3 von links
   nach rechts. Ändert sich eine Karte (Rechnung aufgeklappt), passt der ResizeObserver sie an. */
const MASONRY_RO = typeof ResizeObserver === "function" ? new ResizeObserver(es => es.forEach(e => spanCard(e.target))) : null;
function spanCard(el){
  if(!el.parentElement || !el.parentElement.classList.contains("masonry")) return;
  el.style.gridRowEnd = `span ${Math.max(1, Math.ceil(el.getBoundingClientRect().height) + 10)}`;
}
function masonry(){
  if(MASONRY_RO) MASONRY_RO.disconnect();
  document.querySelectorAll(".grid.masonry > *").forEach(el => { spanCard(el); if(MASONRY_RO) MASONRY_RO.observe(el); });
}
/* Geladene Bilder überleben das Neuzeichnen (1.7.48, wie im VR-Navigator): sonst flackern Vorschau und Kacheln beim
   Auf- und Zuklappen, weil jedes Bild neu lädt. Gleiche Adresse, gleiches Element; evFit setzt den Rahmen neu */
function keepImgs(el, html){
  const old = new Map();
  for(const im of el.querySelectorAll("img[src^='/bild']")){
    if(!im.complete || !im.naturalWidth) continue;
    const k = im.getAttribute("src");
    old.has(k) ? old.get(k).push(im) : old.set(k, [im]);
  }
  el.innerHTML = html;
  if(typeof evPrep === "function") evPrep(el);       // 1.7.51: bekannte Bilder gleich im richtigen Format
  if(!old.size) return;
  for(const im of el.querySelectorAll("img[src^='/bild']")){
    const o = old.get(im.getAttribute("src"))?.shift();
    if(!o) continue;
    o.title = im.title;
    im.replaceWith(o);
    if(typeof evFit === "function") evFit(o);
  }
}
function render(){
  if(S.handover) return;          // Fenster für das JP-Lesezeichen, siehe jpHandOver
  renderHead();
  const m = $("main");
  // Seitlich und senkrecht gescrollte Tabellen bleiben, wo sie waren, etwa nach dem Sortieren (0.61)
  const keep = S.drawnTab === S.tab ? [...m.querySelectorAll(".scroll,.fitbox")].map(e => [e.scrollLeft, e.scrollTop]) : [];
  S.drawnTab = S.tab;
  m.className = "";     // Einstellungen ab 0.76 so breit wie der Bildschirm, alle Karten gleich (vorher 1280 px, nur Sprachen breiter)
  if(S.tab === "jetzt") keepImgs(m, banners() + viewJetzt());
  else if(S.tab === "titel") keepImgs(m, banners() + (S.tview === "table" ? viewMatrix() : S.tview === "korb" ? (S.ui.basket ? viewCompare() : viewKorbEmpty()) : viewTitles()));
  else if(S.tab === "sammlung") keepImgs(m, banners() + (S.cview === "spiele" ? viewGames() : viewCollection()));
  else if(S.tab === "laender") m.innerHTML = banners() + viewCards();
  else {
    const box = $("zugang");        // schon geladen: beim Neuzeichnen behalten, mit Kurzcode und halb Getipptem
    m.innerHTML = viewSettings(); showLog(S.state.status.log);
    if(box) $("zugang").replaceWith(box); else Zugang.kasten($("zugang"));
  }
  // Tabellen mit eigenem Scrollkasten, fensterhoch: Titel-Tabelle und Korb (0.61)
  document.body.classList.toggle("fit", (S.tab === "titel" && (S.tview === "table" || S.tview === "korb" && !!document.querySelector(".fitbox"))) && innerWidth > 700);
  if(!document.body.classList.contains("fit")) showStick();
  fitMatrix();
  gHash();        // Filter der Ansicht „Spiele“ in der Adresse, sonst keine (1.6.1)
  // Link auf ein Spiel (1.7.18): hinscrollen, sobald seine Zeile da ist
  if(S.gJump && S.tab === "sammlung" && S.cview === "spiele"){
    const el = m.querySelector(`[data-act="gopen"][data-s="${CSS.escape(S.gJump)}"]`);
    if(el){ el.scrollIntoView({block: "center"}); S.gJump = null; }
  }
  m.querySelectorAll(".scroll,.fitbox").forEach((e, k) => { if(keep[k]){ e.scrollLeft = keep[k][0]; e.scrollTop = keep[k][1]; } });
  const grp = m.querySelector(".matrix tr.grp");
  if(grp) grp.closest(".matrix").style.setProperty("--grp", grp.getBoundingClientRect().height + "px");
  stickCols();
  masonry();
  navFade();
  foldSync();
}
/* Suche in „Titel dazunehmen …“ (1.3.0): Ein Feld vor der Auswahl filtert beim Tippen ihre Einträge und
   zeigt die Treffer als offene Liste darunter; Enter nimmt den ersten, Esc leert. Ohne Eingabe bleibt die
   Auswahl, wie sie war (nach Urteil gruppiert) */
const pickWrap = sel => `<span class="pk"><input type="search" class="pkq" placeholder="suchen …" aria-label="Titel suchen" title="Tippen filtert die Auswahl daneben; Enter nimmt den ersten Treffer, Esc leert">${sel}</span>`;
function pickFilter(inp){
  const box = inp.closest(".pk"), sel = box && box.querySelector("select");
  if(!sel) return;
  const q = inp.value.trim();
  let n = 0;
  for(const o of sel.options){
    o.hidden = q ? !o.value || !hits(q, o.textContent) : false;
    if(!o.hidden && o.value) n++;
  }
  for(const g of sel.querySelectorAll("optgroup")) g.hidden = ![...g.children].some(o => !o.hidden);
  // Ohne Treffer bleibt die Liste zu, das Feld wird rot umrandet
  box.classList.toggle("open", !!q && n > 0);
  box.classList.toggle("none", !!q && !n);
  inp.title = q && !n ? "Nichts gefunden" : "Tippen filtert die Auswahl daneben; Enter nimmt den ersten Treffer, Esc leert";
  sel.size = q && n ? Math.max(2, Math.min(8, n)) : 1;
  sel.selectedIndex = -1;
}
function pickFirst(inp){
  const sel = inp.closest(".pk").querySelector("select"), o = [...sel.options].find(x => x.value && !x.hidden);
  if(!o) return;
  sel.value = o.value;
  sel.dispatchEvent(new Event("change", {bubbles: true}));
}
/* Unauffällige Verweise (1.3.1, ohne Unterstreichung, wie Preise): Titelname zu den Einzelheiten der
   Wishlist, wie in der Tabelle; Angebotsende oder „normal“ zum Preisverlauf, das genaue Ende bleibt im Tooltip */
const isWish = slug => S.state.radar.some(r => r.slug === slug);
// Als Span mit Rolle Link, nicht als Knopf: Ein Knopf ist ein Block und brach den zweizeiligen DLC-Namen um die Marken herum
const titleBtn = (slug, inner) => isWish(slug) ? `<span class="plain" role="link" tabindex="0" data-act="gotitle" data-s="${esc(slug)}" data-hc="w:${esc(slug)}">${inner}</span>` : inner;
const endBtn = (slug, x) => String(slug).startsWith("nso-") ? (x.sale ? endCell(x.end) : `<span class="mut">normal</span>`)
  : `<button class="plain" data-act="verlauf" data-s="${esc(slug)}" title="Klick öffnet den Preisverlauf">${x.sale ? endCell(x.end, "", " · Klick öffnet den Preisverlauf") : `<span class="mut">normal</span>`}</button>`;
/* Titel- und Bestpreisspalte bleiben stehen (1.2.0): Die zweite braucht die Breite der ersten */
function stickCols(){
  document.querySelectorAll("#main .matrix, #main .cmp").forEach(box => {
    const c = box.querySelector("tr > :first-child");
    if(c) box.style.setProperty("--c1", c.getBoundingClientRect().width + "px");
  });
}
addEventListener("resize", stickCols);
/* Reiterleiste schmaler als ihre Reiter (Handy): rechts ausblenden, damit man sieht, dass es weitergeht (0.65) */
function navFade(){
  const n = $("nav");
  if(n) n.classList.toggle("more", n.scrollLeft + n.clientWidth < n.scrollWidth - 2);
}
addEventListener("resize", navFade);
const rowOf = slug => S.state.matrix.rows.find(r => r.slug === slug) || (S.state.nso_items || []).map(x => Object.assign({nso: true}, x)).find(r => r.slug === slug)
  || (S.state.extra_offers || []).filter(x => x.slug === slug).map(x => ({slug, title: x.title, dlc_of: x.game, extra: true}))[0] || {title:slug, slug};
const inBasket = slug => (S.ui.basket || []).includes(slug);

/* ---------- Signale: ein Urteil, ein Wechsel, feste Farben ---------- */
const VERDICT = {buy:"kaufen", good:"gut", wait:"warten", none:"kein Urteil"};
const TIER = {1:"leicht", 2:"mittel", 3:"schwer"};
const tierTag = t => t && TIER[t] ? `<span class="tier" title="Wechselstufe">${TIER[t]}</span>` : "";
const pill = v => v === "none" || !v ? `<span class="mut">kein Urteil</span>` : `<span class="vd ${v}">${VERDICT[v]}</span>`;
// Urteil mit Preisverlauf hinterlegt (1.5.1), wie Angebotsende und „normal“ (endBtn): Klick öffnet den Verlauf
const vdBtn = (slug, v) => !v || v === "none" || String(slug).startsWith("nso-") ? pill(v)
  : `<button class="vdb" data-act="verlauf" data-s="${esc(slug)}" title="Klick öffnet den Preisverlauf">${pill(v)}</button>`;
const star = (x, champ, where) => x && x.mark === "best" ? `<span class="star" title="${esc(champ ? bestTip(x.eur, champ, where) : "Einkaufspreis erreicht den Bestpreis")}">★</span>` : "";
/* Bis 2 % über dem Bestpreis gilt ein Preis als Bestpreis, wie im Urteil (BEST_TOLERANCE) */
const atBest = (eurNow, champ) => eurNow <= champ * 1.02 + 0.005;
/* Eine Bestpreis-Regel auf allen Ebenen (0.65): Eine Summe heißt nur „am Bestpreis“, wenn auch jeder
   Titel darin es ist. Sonst stünde oben grün „am Bestpreis“ und darunter rot „+0,86 €“. */
const itemsAtBest = items => items.every(i => i.champ === null || i.champ === undefined || atBest(i.eur, i.champ));
const nearTip = d => d >= 0.005 ? ` title="${eur(d)} über dem Bestpreis, das zählt noch als Bestpreis (bis 2 %)"` : "";
/* Abstand zum Bestpreis als Text: am Bestpreis in der Farbe des Urteils, +x € rot (teurer) */
/* Tooltip zum Bestpreis (1.7.27, wie im VR-Navigator): der Bestpreis selbst mit Land, der Preis jetzt und der Abstand */
/* Aufklappen (1.7.28, wie im VR-Navigator): die angeklickte Zeile bleibt an ihrer Stelle im Fenster, auch wenn darüber
   eine andere Zeile zuklappt; sonst sprang die Liste um die Höhe der alten Einzelheiten */
function keepRow(el, draw){
  const act = el.dataset.act, key = el.dataset.s, top = el.getBoundingClientRect().top;
  draw();
  const n = [...document.querySelectorAll(`[data-act="${act}"]`)].find(x => x.dataset.s === key);
  if(n) scrollBy(0, n.getBoundingClientRect().top - top);
}
function bestTip(eurNow, champ, where){
  const d = Math.round((eurNow - champ) * 100) / 100;
  return `Bestpreis ${eur(champ)}${where ? ` (${where})` : ""}; jetzt ${eur(eurNow)}` + (d < 0.005 ? ", genau am Bestpreis"
    : atBest(eurNow, champ) ? `, ${eur(d)} darüber, das zählt noch als Bestpreis (bis 2 %)` : `, ${eur(d)} darüber (+${Math.round(d / champ * 100)} %)`);
}
function overBest(eurNow, champ, grade, where){
  if(eurNow === null || eurNow === undefined || !champ) return `<span class="mut">–</span>`;
  const d = eurNow - champ;
  const cls = grade ? "g-" + grade : "";
  const tip = ` title="${esc(bestTip(eurNow, champ, where))}"`;
  return atBest(eurNow, champ) ? `<span class="${cls}"${tip}>am Bestpreis</span>` : `<span class="abv"${tip}>+${eur(d)}</span>`;
}
/* Wo ein Titel im Kaufplan steht: im Plan, Wechsel lohnt nicht, besser warten */
function planState(slug){
  const k = S.kauf;
  if(!k) return "";
  const n = k.steps.findIndex(p => p.items.some(i => i.slug === slug));
  if(n >= 0) return `im Plan, Schritt ${n + 1} (${esc(k.steps[n].name)})`;
  const d = k.dropped.find(x => (x.open_slugs || []).includes(slug));
  if(d && d.blocked_by) return `nicht im Plan: Rest in ${esc(d.name)} blockiert den Wechsel`;
  if(d) return `nicht im Plan: Wechsel nach ${esc(d.name)} lohnt nicht`;
  if(k.later.some(l => l.slug === slug)) return "nicht im Plan: lieber warten";
  if((k.held || []).some(h => h.slug === slug) && k.lock) return `nicht im Plan: Konto in ${esc(k.lock.name)} gesperrt, bis das Guthaben aufgebraucht ist`;
  const s2 = (k.s2_skip || []).find(x => x.slug === slug);
  if(s2) return `nicht im Plan: nur ein Weg zur Switch 2: ${esc(s2.reason)}`;
  const pk = (k.packed || []).find(x => x.slug === slug);
  if(pk) return `nicht einzeln im Plan: steckt in ${esc(pk.pack)}`;
  if((k.bought_slugs || []).includes(slug)){
    const b = (k.bought_how || []).find(x => x.slug === slug) || {};
    return b.how === "pack" ? `nicht im Plan: steckt in ${esc(b.via)}, das du schon hast` : b.how === "eshop" ? "nicht im Plan: laut eShop-Kaufverlauf gekauft"
      : b.how === "plan" ? "nicht im Plan: im Kaufplan als gekauft vermerkt"
      : (S.state.radar.find(r => r.slug === slug) || {}).owned ? "nicht im Plan: steht schon in deiner Sammlung" : "nicht im Plan: schon gekauft, steht noch auf der Wishlist";
  }
  return "";
}
