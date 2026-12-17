/* Ansichten mit Bildern (1.7.40, Entscheidung 16.12.2026): Liste, Vorschau, Kacheln und Plakat für die Wishlist
   (Liste) und Sammlung · Spiele, je Seite gemerkt (localStorage "ek.ansicht"). Bilder aus der Nintendo-Europa-Suche
   (img.wide, sonst img.square), ausgeliefert über /bild; ohne Bild das selbst gezeichnete Plattform-Zeichen.
   Hoverkarten überall am Namen: Wishlist, Tabelle, Korb, Sammlung · DLC, Kaufplan (data-hc "w:" oder "g:"). DLC
   bekommen keine eigenen Kacheln: In Kacheln und Plakat stehen sie darunter in der gewohnten Liste. */
const EV_VIEWS = [["list", "Liste", "Liste wie bisher, ohne Bilder", '<path d="M2 3.5h12M2 8h12M2 12.5h12"/>'],
  ["thumb", "Vorschau", "Liste mit kleinem Bild vorn", '<rect x="1.5" y="2" width="4" height="3" rx=".6"/><rect x="1.5" y="6.5" width="4" height="3" rx=".6"/><rect x="1.5" y="11" width="4" height="3" rx=".6"/><path d="M7.5 3.5H15M7.5 8H15M7.5 12.5H15"/>'],
  ["tiles", "Kacheln", "Kacheln mit Bild, Name und den wichtigsten Angaben", '<rect x="1.5" y="1.5" width="5.5" height="5.5" rx=".8"/><rect x="9" y="1.5" width="5.5" height="5.5" rx=".8"/><rect x="1.5" y="9" width="5.5" height="5.5" rx=".8"/><rect x="9" y="9" width="5.5" height="5.5" rx=".8"/>'],
  ["poster", "Plakat", "Große Bilder, Name und Preis im Bild", '<rect x="1.5" y="2.5" width="13" height="11" rx="1"/><path d="M1.5 10.5h13"/>']];
let EV = {};
try{ EV = JSON.parse(localStorage.getItem("ek.ansicht") || "{}") || {}; }catch(e){ EV = {}; }
const evGet = p => EV_VIEWS.some(x => x[0] === EV[p]) ? EV[p] : "list";
function evSet(p, v){ EV[p] = v; try{ localStorage.setItem("ek.ansicht", JSON.stringify(EV)); }catch(e){} }
const evBig = p => ["tiles", "poster"].includes(evGet(p));
const evIcon = k => `<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">${EV_VIEWS.find(x => x[0] === k)[3]}</svg>`;
const evSeg = p => `<span class="seg evseg" role="group" aria-label="Ansicht">${EV_VIEWS.map(([k, l, tip]) => `<button data-act="eview" data-p="${p}" data-v="${k}" class="${evGet(p) === k ? "on" : ""}" title="${l}: ${tip}" aria-label="${l}" aria-pressed="${evGet(p) === k}">${evIcon(k)}</button>`).join("")}</span>`;

/* Bild einer Zeile (Wishlist oder Spiel); ein DLC ohne eigenes Bild bringt das seines Spiels schon vom Server mit */
const evImg = x => x && x.img && (x.img.wide || x.img.square) ? x.img : null;
const evSrc = (im, small) => "/bild?u=" + encodeURIComponent(small && im.square ? im.square : im.wide || im.square);
/* Plattform-Zeichen statt eines Bilds: selbst gezeichnete Konsole, kein Markenlogo; Switch rot, Switch 2 gedeckter */
const EV_GLYPH = '<rect x="2" y="6" width="20" height="12" rx="2.5"/><rect x="6.5" y="8" width="11" height="8" rx=".6"/><circle cx="4.3" cy="10" r=".8"/><circle cx="19.7" cy="14" r=".8"/>';
const evPf = (s2, small) => `<span class="pf${s2 ? " pf-s2" : ""}" aria-hidden="true"><svg viewBox="0 0 24 24">${EV_GLYPH}</svg>${small ? "" : `<b>${s2 ? "Switch 2" : "Switch"}</b>`}</span>`;
// Lädt ein Bild nicht, verschwindet es, und das Zeichen darunter bleibt stehen
// Bilder in anderem Seitenverhältnis als 2:1 (etwa nur das quadratische) ganz zeigen statt beschnitten (1.7.42)
const evFit = img => { const r = img.naturalWidth / (img.naturalHeight || 1); if(Math.abs(r - 2) > .15) img.classList.add("cv"); };
const evPic = (im, small) => im ? `<img src="${esc(evSrc(im, small))}" alt="" loading="lazy" referrerpolicy="no-referrer" title="Bild von Nintendo Europa" onload="evFit(this)" onerror="this.remove()">` : "";
const evThumb = (im, s2) => `<span class="gthumb">${evPic(im)}${evPf(s2, true)}</span>`;
/* Bild in den Einzelheiten: links, ohne Bild fällt der Bereich ganz weg */
const evDetImg = im => im ? `<div class="evimg">${evPic(im)}</div>` : "";
const evPl = v => Array.isArray(v) && v[1] ? (v[0] && v[0] !== v[1] ? `${v[0]}–${v[1]}` : `${v[1]}`) : "";
const evOff = r => planOffer(r) || shownOffer(r) || cheapestOffer(r);

/* ---------- Hoverkarte: nur mit Maus, am Namen und in den Bildansichten am Bild ---------- */
function evCard(key){
  const i = key.indexOf(":"), k = key.slice(0, i), slug = key.slice(i + 1);
  const row = (label, v) => v ? `<span class="fl">${label}</span><span>${v}</span>` : "";
  if(k === "w"){
    const r = (S.state.radar || []).find(x => x.slug === slug);
    if(!r) return "";
    const im = evImg(r), wi = r.wi || {}, off = evOff(r), ce = r.champ;
    const pl = evPl(wi.offline), on = evPl(wi.online);
    const facts = row("Urteil", `${pill(r.verdict)} <span class="mut">${esc(r.reason || "")}</span>`) +
      row("Preis", off ? `<b>${eur(off.eur)}</b> ${esc(off.name)}${off.sale ? ` <span class="pct">−${off.pct} %</span>` : ""}` : "") +
      row("Bestpreis", off && ce ? overBest(off.eur, ce.eur, r.verdict === "none" ? null : r.verdict, ce.name) : "") +
      row("Spieler", pl ? `${pl} an einer Konsole${on ? ` · online ${on}` : ""}` : on ? `online ${on}` : "") +
      row("Jahr", esc(wi.year || ""));
    return `${im ? `<div class="hc-i">${evPic(im)}</div>` : ""}<div class="hc-n"><b>${esc(r.title)}</b>${r.dlc_of ? `<span class="dlc">DLC</span>` : ""}</div>
      ${r.dlc_of ? `<div class="hc-s">zu ${esc(r.dlc_of)}</div>` : ""}<div class="hc-f">${facts}</div>${wi.genre ? `<div class="hc-g"><span class="gtags">${wi.genre.map(gTag).join("")}</span></div>` : ""}${wi.desc ? `<p class="hc-d"${wi.desc_lang === "en" ? ' lang="en"' : ""}>${esc(wi.desc)}</p>` : ""}`;
  }
  const g = ((S.state.spiele || {}).games || []).find(x => x.slug === slug);
  if(!g) return "";
  const im = evImg(g), m = g.mine || {}, st = (typeof G_ST !== "undefined" ? G_ST : []).find(x => x[0] === m.s);
  const facts = row("Spieler", gPlayers(g, "offline") ? `${gPlayers(g, "offline")} an einer Konsole${(g.players || {}).online ? ` · online ${gPlayers(g, "online")}` : ""}` : "") +
    row("Metacritic", gScore(g)) + row("Spielzeit", g.hours ? gHours(g.hours) : "") + row("Jahr", gYear(g));
  return `${im ? `<div class="hc-i">${evPic(im)}</div>` : ""}<div class="hc-n"><b>${esc(g.title)}</b>${gBadges(g)}</div>
    <div class="hc-f">${facts}</div><div class="hc-g">${gGenres(g)}</div>${st ? `<div class="hc-s">${mIcon(st[0])} ${st[1]}</div>` : ""}${g.desc ? `<p class="hc-d"${g.desc_lang === "en" ? ' lang="en"' : ""}>${esc(g.desc)}</p>` : ""}`;
}
let evTimer = 0;
function evPlace(card, el){
  const r = el.getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight, m = 8;
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  let x, y;
  if(r.right + m + w <= vw){ x = r.right + m; y = r.top; }
  else if(r.left - m - w >= 0){ x = r.left - m - w; y = r.top; }
  else { x = Math.max(m, Math.min(vw - w - m, r.left)); y = r.bottom + m + h <= vh ? r.bottom + m : r.top - m - h; }
  y = Math.max(m, Math.min(vh - h - m, y));
  card.style.left = x + scrollX + "px"; card.style.top = y + scrollY + "px";
}
function evShow(el){
  if(!el.isConnected || !el.matches(":hover")) return;
  const html = evCard(el.dataset.hc);
  if(!html) return;
  let c = document.getElementById("hc");
  if(!c){ c = document.createElement("div"); c.id = "hc"; c.className = "ghc"; c.setAttribute("aria-hidden", "true"); document.body.appendChild(c); }
  c.innerHTML = html; c.hidden = false; evPlace(c, el);
}
const evHide = () => { clearTimeout(evTimer); const c = document.getElementById("hc"); if(c) c.hidden = true; };
if(window.matchMedia && matchMedia("(hover: hover)").matches){
  document.addEventListener("mouseover", e => { const el = e.target.closest && e.target.closest("[data-hc]"); if(!el) return; clearTimeout(evTimer); evTimer = setTimeout(() => evShow(el), 300); });
  document.addEventListener("mouseout", e => { const el = e.target.closest && e.target.closest("[data-hc]"); if(el && !el.contains(e.relatedTarget)) evHide(); });
  document.addEventListener("pointerdown", evHide, true);
  document.addEventListener("scroll", evHide, {passive: true});
}
document.addEventListener("click", e => {
  const el = e.target.closest && e.target.closest('[data-act="eview"]');
  if(!el) return;
  e.stopPropagation(); evSet(el.dataset.p, el.dataset.v); evHide(); render();
}, true);

/* ---------- Kacheln und Plakat ---------- */
// Sammlung · Spiele: Spieler und Metacritic, darunter die Genres; aufgeklappt Kopfzeile, Zeile und Einzelheiten über die ganze Breite
function gTiles(rows, head, poster){
  return `<div class="gtiles${poster ? " poster" : ""}">` + rows.map(g => {
    const open = S.gAll ? !S.gShut.has(g.slug) : S.gOpen === g.slug, im = evImg(g);
    const pl = gPlayers(g, "offline"), sc = gScore(g);
    const facts = [pl && `<span class="tl"><span class="hint">Spieler</span> ${pl}</span>`, !poster && sc && `<span class="tl"><span class="hint">Metacritic</span> ${sc}</span>`,
      !poster && g.hours && `<span class="tl">${gHours(g.hours)}</span>`].filter(Boolean).join("");
    return `<div class="gtile${open ? " open" : ""}${im ? "" : " noimg"}"><button class="gt-b" data-act="gopen" data-s="${esc(g.slug)}" data-hc="g:${esc(g.slug)}" aria-expanded="${open}" aria-label="${esc(g.title)} · Einzelheiten">
      <span class="gt-i">${evPic(im)}${evPf(!!g.s2)}</span>
      <span class="gt-t"><span class="gt-n">${esc(g.title)} ${gBadges(g)}</span><span class="gt-f">${facts}</span>${poster ? "" : `<span class="gt-g">${gGenres(g)}</span>`}</span></button></div>` +
      (open ? `<div class="gt-d glist">${head}${gRow(g)}</div>` : "");
  }).join("") + `</div>`;
}
// Wishlist: Urteil, Einkaufspreis mit Land, über Bestpreis, Genres; im Plakat Name, Preis und Abstand unten im Bild.
// Nur Spiele und Pakete als Kachel; DLC folgen darunter in der gewohnten Liste (Entscheidung 17.12.2026)
function wTiles(rows, head, poster){
  const games = rows.filter(r => !r.dlc_of), dlc = rows.filter(r => r.dlc_of);
  let h = games.length ? `<div class="gtiles wt${poster ? " poster" : ""}">` + games.map(r => {
    const open = S.openTitle === r.slug, im = evImg(r), off = evOff(r), ce = r.champ, wi = r.wi || {};
    const price = off ? `<span class="tl"><b>${eur(off.eur)}</b>${off.sale ? ` <span class="pct">−${off.pct} %</span>` : ""} <span class="hint">${esc(off.name)}</span></span>` : `<span class="tl mut">kein Preis</span>`;
    const over = off && ce ? `<span class="tl">${overBest(off.eur, ce.eur, r.verdict === "none" ? null : r.verdict, ce.name)}</span>` : "";
    return `<div class="gtile${open ? " open" : ""}${im ? "" : " noimg"}"><button class="gt-b" data-act="topen" data-s="${esc(r.slug)}" data-hc="w:${esc(r.slug)}" aria-expanded="${open}" aria-label="${esc(r.title)} · Einzelheiten">
      <span class="gt-i">${evPic(im)}${evPf(false)}${poster ? "" : `<span class="gt-v">${pill(r.verdict)}</span>`}</span>
      <span class="gt-t"><span class="gt-n">${esc(r.title)}</span><span class="gt-f">${price}${over}</span>${poster || !(wi.genre || []).length ? "" : `<span class="gt-g"><span class="gtags">${wi.genre.map(gTag).join("")}</span></span>`}</span></button></div>` +
      (open ? `<div class="gt-d"><div class="radar"><table>${head}<tbody>${titleRow(r)}</tbody></table></div></div>` : "");
  }).join("") + `</div>` : "";
  if(dlc.length) h += `<h3 class="wt-dlc">DLC <span class="mut">${dlc.length}</span></h3><div class="radar"><table>${head}<tbody>${titleGroups(dlc).join("")}</tbody></table></div>`;
  return h;
}
