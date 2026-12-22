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
// 1.7.52: Kacheln, Plakat, Vorschau und Hoverkarte nehmen die verkleinerte Kopie (k=1), die Einzelheiten und die
// Großansicht das ganze Bild (full)
const evSrc = (im, small, full) => "/bild?u=" + encodeURIComponent(small && im.square ? im.square : im.wide || im.square) + (full ? "" : "&k=1");
/* Plattform-Zeichen statt eines Bilds: selbst gezeichnete Konsole, kein Markenlogo; Switch rot, Switch 2 gedeckter */
const EV_GLYPH = '<rect x="2" y="6" width="20" height="12" rx="2.5"/><rect x="6.5" y="8" width="11" height="8" rx=".6"/><circle cx="4.3" cy="10" r=".8"/><circle cx="19.7" cy="14" r=".8"/>';
const evPf = (s2, small) => `<span class="pf${s2 ? " pf-s2" : ""}" aria-hidden="true"><svg viewBox="0 0 24 24">${EV_GLYPH}</svg>${small ? "" : `<b>${s2 ? "Switch 2" : "Switch"}</b>`}</span>`;
// Lädt ein Bild nicht, verschwindet es, und das Zeichen darunter bleibt stehen
// Bilder in anderem Seitenverhältnis als 2:1 (etwa nur das quadratische) ganz zeigen statt beschnitten (1.7.42)
// 1.7.46: dahinter eine unscharfe Fassung desselben Bilds statt grauer Balken (Klasse cvp am Rahmen, --cvbg)
// 1.7.51: Bilder erscheinen erst, wenn ihr Format feststeht (Klasse ld), statt erst beschnitten und dann ganz. Das
// Seitenverhältnis bleibt je Bild gemerkt (EV_R): beim nächsten Zeichnen, etwa nach einem Reiterwechsel oder in der
// Hoverkarte, sitzt es sofort richtig (evPrep direkt nach dem Einsetzen)
const EV_R = new Map();
const evFit = img => {
  const u = img.getAttribute("src");
  const r = img.naturalWidth ? img.naturalWidth / (img.naturalHeight || 1) : EV_R.get(u);
  if(!r) return;
  EV_R.set(u, r);
  img.classList.add("ld");
  evKlein(img);
  const fits = Math.abs(r - 2) <= .15;
  if(fits && !img.closest(".poster")) return;     // 1.7.59: im Plakat steht hinter dem Streifen immer das unscharfe Bild
  img.classList.toggle("cv", !fits);
  const p = img.parentElement;
  if(p){ p.classList.add("cvp"); p.style.setProperty("--cvbg", `url(${JSON.stringify(img.currentSrc || img.src)})`); }
};
/* 1.7.52: Große Titelbilder (titledb: 1920 px) brauchen lange, obwohl eine Kachel höchstens ein Viertel davon zeigt. Kommt
   ein solches Bild aus dem Speicher des Tools, rechnet der Browser einmal eine Kopie mit EV_KW px Breite und schickt sie
   dem Server; ab dann laden Kacheln, Plakat und Hoverkarte die Kopie. Eins nach dem anderen, wenn der Browser Zeit hat */
const EV_KW = 960, EV_KDONE = new Set(), EV_KQ = [];
let evKBusy = false;
function evKlein(img){
  const src = img.getAttribute("src") || "";
  if(Zugang.gast() || !src.endsWith("&k=1") || img.naturalWidth < EV_KW * 1.25 || EV_KDONE.has(src)) return;
  EV_KDONE.add(src);
  EV_KQ.push(img);
  evKNext();
}
function evKNext(){
  if(evKBusy || !EV_KQ.length) return;
  evKBusy = true;
  (window.requestIdleCallback || (f => setTimeout(f, 50)))(() => {
    const img = EV_KQ.shift(), done = () => { evKBusy = false; evKNext(); };
    try{
      const c = document.createElement("canvas");
      c.width = EV_KW;
      c.height = Math.round(EV_KW * img.naturalHeight / img.naturalWidth);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      // Kam das Bild per Weiterleitung von Nintendo (noch nicht gespeichert), wirft toBlob: dann keine Kopie
      c.toBlob(b => {
        if(!b) return done();
        const u = new URLSearchParams(img.getAttribute("src").split("?")[1]).get("u");
        fetch("/api/kleinbild?u=" + encodeURIComponent(u), {method: "POST", headers: {"Content-Type": "image/jpeg"}, body: b}).catch(() => {}).finally(done);
      }, "image/jpeg", .85);
    }catch(e){ done(); }
  });
}
const evPrep = root => { for(const im of root.querySelectorAll("img[src^='/bild']")) if(EV_R.has(im.getAttribute("src")) || (im.complete && im.naturalWidth)) evFit(im); };
// 1.7.50: Quelle im Tooltip; SteamGridDB nur über den Namen zugeordnet, von Nutzern gestaltet
const SGDB_TIP = "Bild von SteamGridDB, von Nutzern gestaltet; der Titel ist dort nur über den Namen zugeordnet";
const evSrcTip = (im, small) => im.src === "SteamGridDB" ? SGDB_TIP : im.src === "IGDB" ? "Bild von IGDB" : im.src === "titledb" && !(small && im.square) ? "Bild des Nintendo eShops laut titledb" : "Bild von Nintendo Europa";
const evPic = (im, small, full) => im ? `<img src="${esc(evSrc(im, small, full))}" alt="" loading="lazy" referrerpolicy="no-referrer" title="${esc(evSrcTip(im, small))}" onload="evFit(this)" onerror="this.remove()">` : "";
const evThumb = (im, s2) => `<span class="gthumb">${evPic(im)}${evPf(s2, true)}</span>`;
/* Bild in den Einzelheiten: links, ohne Bild fällt der Bereich ganz weg. Ab 1.7.44 wie im VR-Navigator: erst das Titelbild
   von Nintendo, dann die Szenen aus titledb; Pfeile, Wischen und Großansicht (Klick), darunter „Trailer suchen“ */
const evShots = im => im ? [im.wide || im.square, ...(im.shots || [])].filter((u, i, a) => u && a.indexOf(u) === i) : [];
const EV_IX = {}, EV_G = {};
const evAt = (key, n) => ((EV_IX[key] || 0) % n + n) % n;
const evCap = (im, i, n) => (im.src === "IGDB" ? (i ? "Szene laut IGDB" : im.wide === im.square ? "Hülle laut IGDB" : "Szene laut IGDB") : im.src === "SteamGridDB" ? (i ? "Hintergrund laut SteamGridDB" : "Titelbild laut SteamGridDB") : i ? "Szene" : im.src === "titledb" ? "Titelbild laut titledb" : "Titelbild") + (n > 1 ? ` ${i + 1}/${n}` : "");
const evTip = (im, i) => im.src === "SteamGridDB" ? SGDB_TIP : im.src === "IGDB" ? "Bild von IGDB; das Spiel ist dort über den Namen zugeordnet" : i || im.src === "titledb" ? "Bild des Nintendo eShops laut titledb" : "Bild von Nintendo Europa";
const evNav = (key, d) => `<button class="ev-nav ${d < 0 ? "prev" : "next"}" data-act="evnav" data-k="${esc(key)}" data-v="${d}" aria-label="${d < 0 ? "Vorheriges" : "Nächstes"} Bild" title="${d < 0 ? "Vorheriges" : "Nächstes"} Bild">${d < 0 ? "‹" : "›"}</button>`;
const evTrailer = name => name ? `<a class="tl evtr" href="https://www.youtube.com/results?search_query=${encodeURIComponent(name + " Nintendo Switch Trailer")}" target="_blank" rel="noopener noreferrer" title="Sucht den Trailer auf YouTube. Keine der Quellen nennt Videos"><svg class="yt" viewBox="0 0 12 14" aria-hidden="true"><path d="M2 1.6v10.8a1 1 0 0 0 1.5.9l8.4-5.4a1 1 0 0 0 0-1.8L3.5.7A1 1 0 0 0 2 1.6z"/></svg>Trailer suchen</a>` : "";
function evDetImg(im, key, name){
  if(!im) return "";
  const s = evShots(im), n = s.length, i = evAt(key, n);
  EV_G[key] = {im, name};
  const pic = evPic(i ? {wide: s[i]} : im, false, true).replace(/title="[^"]*"/, `title="${esc(evTip(im, i))}. Klick: Großansicht"`);
  return `<div class="evimg"><div class="evshot" data-swipe="${esc(key)}"><button class="ev-big" data-act="evbig" data-k="${esc(key)}" aria-label="Großansicht">${pic}</button>
    <span class="ev-cap">${evCap(im, i, n)}</span>${n > 1 ? evNav(key, -1) + evNav(key, 1) : ""}</div>${evTrailer(name)}</div>`;
}
// Großansicht: eigener Dialog, Pfeiltasten, Knöpfe und Wischen blättern, Esc oder Klick daneben schließt
function evBox(key){
  const g = EV_G[key];
  if(!g) return;
  const s = evShots(g.im), n = s.length, i = evAt(key, n);
  let box = document.getElementById("evbox");
  if(!box){
    box = document.createElement("dialog");
    box.id = "evbox"; box.className = "shotbox"; box.setAttribute("aria-label", "Bild groß");
    box.addEventListener("click", ev => { if(ev.target === box) box.close(); });
    box.addEventListener("keydown", ev => { if(ev.key === "ArrowLeft" || ev.key === "ArrowRight"){ ev.preventDefault(); evStep(box.dataset.k, ev.key === "ArrowLeft" ? -1 : 1); } });
    document.body.appendChild(box);
  }
  box.dataset.k = key;
  box.innerHTML = `<figure data-swipe="${esc(key)}"><img src="${esc(evSrc({wide: s[i]}, false, true))}" alt="${esc(`${g.name || ""}, Bild ${i + 1}`)}" referrerpolicy="no-referrer">
    <figcaption>${esc(g.name || "")} · ${evCap(g.im, i, n)}</figcaption></figure>${n > 1 ? evNav(key, -1) + evNav(key, 1) : ""}
    <form method="dialog"><button class="sb-x" aria-label="Schließen" title="Schließen (Esc)">×</button></form>`;
  if(!box.open) box.showModal();
}
function evStep(key, d){
  EV_IX[key] = (EV_IX[key] || 0) + d;
  const box = document.getElementById("evbox");
  if(box && box.open) evBox(key);
  render();
}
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
  if(k === "d"){
    // DLC der Sammlung, der nicht auf der Wishlist steht (1.7.45): Bild des Spiels, Stand und Preis
    let d = null, cg = null;
    for(const x of (S.state.collection || {}).games || []){ d = (x.dlc || []).find(y => y.slug === slug); if(d){ cg = x; break; } }
    if(!d) return "";
    const pg = ((S.state.spiele || {}).games || []).find(x => x.slug === cg.slug), im = pg ? evImg(pg) : null;
    const st = d.owned || d.by_hand ? "hast du" : d.ignored ? "ignoriert" : d.gone ? "nicht mehr erhältlich" : "fehlt";
    const facts = row("Stand", esc(st)) + row("Preis", !d.owned && !d.by_hand && d.eur != null ? (d.eur < 0.005 ? "kostenlos" : `<b>${eur(d.eur)}</b> ${esc(d.name || "")}${d.sale && d.pct ? ` <span class="pct">−${d.pct} %</span>` : ""}`) : "");
    return `${im ? `<div class="hc-i">${evPic(im)}</div>` : ""}<div class="hc-n"><b>${esc(d.title)}</b><span class="dlc">DLC</span></div>
      <div class="hc-s">zu ${esc(cg.title)}${d.via ? ` · im Paket ${esc(d.via)}` : ""}</div><div class="hc-f">${facts}</div>`;
  }
  const g = ((S.state.spiele || {}).games || []).find(x => x.slug === slug);
  if(!g) return "";
  const im = evImg(g), m = g.mine || {}, st = (typeof G_ST !== "undefined" ? G_ST : []).find(x => x[0] === m.s);
  const facts = row("Spieler", gPlayers(g, "offline") ? `${gPlayers(g, "offline")} an einer Konsole${(g.players || {}).online ? ` · online ${gPlayers(g, "online")}` : ""}` : "") +
    row("Metacritic", gScore(g)) + row("Spielzeit", g.hours ? gHours(g.hours) : "") + row("Jahr", gYear(g));
  return `${im ? `<div class="hc-i">${evPic(im)}</div>` : ""}<div class="hc-n"><b>${esc(g.title)}</b>${gBadges(g)}</div>
    <div class="hc-f">${facts}</div><div class="hc-g">${gGenres(g)}</div>${st ? `<div class="hc-s">${mIcon(st[0])} ${st[1]}</div>` : ""}${g.desc ? `<p class="hc-d"${g.desc_lang === "en" ? ' lang="en"' : ""}>${esc(g.desc)}</p>` : ""}`;
}
// Spiel der Sammlung zum Namen, etwa für die Kopfzeile einer DLC-Gruppe auf der Wishlist (1.7.45)
const evGameByTitle = t => ((S.state.spiele || {}).games || []).find(x => sameT(x.title) === sameT(t)) || null;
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
  c.innerHTML = html; evPrep(c); c.hidden = false; evPlace(c, el);
}
const evHide = () => { clearTimeout(evTimer); const c = document.getElementById("hc"); if(c) c.hidden = true; };
if(window.matchMedia && matchMedia("(hover: hover)").matches){
  document.addEventListener("mouseover", e => { const el = e.target.closest && e.target.closest("[data-hc]"); if(!el) return; clearTimeout(evTimer); evTimer = setTimeout(() => evShow(el), 300); });
  document.addEventListener("mouseout", e => { const el = e.target.closest && e.target.closest("[data-hc]"); if(el && !el.contains(e.relatedTarget)) evHide(); });
  document.addEventListener("pointerdown", evHide, true);
  document.addEventListener("scroll", evHide, {passive: true});
}
document.addEventListener("click", e => {
  const el = e.target.closest && e.target.closest('[data-act="eview"],[data-act="evnav"],[data-act="evbig"]');
  if(!el) return;
  e.stopPropagation();
  if(el.dataset.act === "evnav") return evStep(el.dataset.k, Number(el.dataset.v) || 0);
  if(el.dataset.act === "evbig"){ if(evSwiped) return; evHide(); return evBox(el.dataset.k); }
  evSet(el.dataset.p, el.dataset.v); evHide(); render();
}, true);
// Wischen (1.7.44): am Bild der Einzelheiten und in der Großansicht, waagrecht ab 40 px
let evSwipe = null, evSwiped = false;
document.addEventListener("pointerdown", e => {
  const el = e.target.closest && e.target.closest("[data-swipe]");
  evSwipe = el && e.pointerType !== "mouse" ? {k: el.dataset.swipe, x: e.clientX, y: e.clientY} : null;
  evSwiped = false;
}, {passive: true});
document.addEventListener("pointerup", e => {
  if(!evSwipe) return;
  const dx = e.clientX - evSwipe.x, dy = e.clientY - evSwipe.y, k = evSwipe.k;
  evSwipe = null;
  const g = EV_G[k];
  if(Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy) && g && evShots(g.im).length > 1){
    evSwiped = true; setTimeout(() => { evSwiped = false; }, 400);
    evStep(k, dx < 0 ? 1 : -1);
  }
}, {passive: true});

/* ---------- Kacheln und Plakat ---------- */
// 1.7.52: Die Kopfzeile über dem aufgeklappten Titel klappt ihn zu, statt zu sortieren (sortiert ordnete sich die ganze
// Ansicht neu, und der offene Titel stand woanders). Sortieren geht in Liste und Vorschau
const evHead = h => h.replace(/data-act="tsort"/g, 'data-act="tshut"').replace(/Klick sortiert"/g, 'Klick klappt zu; sortieren in Liste und Vorschau"');
// Sammlung · Spiele: Spieler, Metacritic und Spielzeit, darunter die Genres; Marken oben rechts im Bild, Metacritic nur im Plakat unten rechts (1.7.58); aufgeklappt Kopfzeile, Zeile und Einzelheiten über die ganze Breite
function gTiles(rows, head, poster){
  return `<div class="gtiles${poster ? " poster" : ""}">` + rows.map(g => {
    const open = S.gAll ? !S.gShut.has(g.slug) : S.gOpen === g.slug, im = evImg(g);
    const pl = gPlayers(g, "offline"), sc = gScore(g);
    const facts = [pl && `<span class="tl"><span class="hint">Spieler</span> ${pl}</span>`, !poster && sc && `<span class="tl"><span class="hint">Metacritic</span> ${sc}</span>`,
      !poster && g.hours && `<span class="tl">${gHours(g.hours)}</span>`].filter(Boolean).join("");
    return `<div class="gtile${open ? " open" : ""}${im ? "" : " noimg"}"><button class="gt-b" data-act="gopen" data-s="${esc(g.slug)}" data-hc="g:${esc(g.slug)}" aria-expanded="${open}" aria-label="${esc(g.title)} · Einzelheiten">
      <span class="gt-i">${evPic(im)}${evPf(!!g.s2)}<span class="gt-k">${gBadges(g, true)}</span></span>
      <span class="gt-t"><span class="gt-n">${esc(g.title)}</span><span class="gt-f">${facts}</span>${poster ? (sc ? `<span class="gt-r">${sc}</span>` : "") : `<span class="gt-g">${gGenres(g)}</span>`}</span></button></div>` +
      (open ? `<div class="gt-d glist">${evHead(head)}${gRow(g)}</div>` : "");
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
      (open ? `<div class="gt-d"><div class="radar"><table>${evHead(head)}<tbody>${titleRow(r)}</tbody></table></div></div>` : "");
  }).join("") + `</div>` : "";
  if(dlc.length) h += `<h3 class="wt-dlc">DLC <span class="mut">${dlc.length}</span></h3><div class="radar"><table>${head}<tbody>${titleGroups(dlc).join("")}</tbody></table></div>`;
  return h;
}
