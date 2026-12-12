/* Deploy-time minifier for The Gaming Scroll.
 *
 * Readable source stays in git so the news pipeline and future edits keep
 * working. Netlify runs this on every deploy and minifies only what it
 * serves: the standalone client scripts and the inline JS and CSS in the
 * pages. Story data in /data and the page markup are left alone.
 *
 * Safety first. The scheduled relay that pushes updates cannot fix a broken
 * build, so this script never fails the deploy: if the minifier is missing
 * or a file will not parse, that file is served as written and the build
 * still exits 0.
 */
import { readFile, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";

// Globals shared across separate <script> files, so they must keep their names.
const TERSER = {
  compress: { passes: 2 },
  mangle: { toplevel: false, reserved: ["GS_ADD", "GS_S", "DATA"] },
  format: { comments: false },
};
const JS_FILES = ["install.js", "t.js", "sw.js"];
const PAGES = [["index.html", "index"], ["daily/index.html", "daily/index"]];
const LANGS = ["en", "es", "ru", "it"];
const HTML_FILES = ["index.html", "daily/index.html", "stats/index.html",
  ...PAGES.flatMap(([, b]) => [`${b}.es.html`, `${b}.ru.html`, `${b}.it.html`])];
const kb = (n) => (n / 1024).toFixed(1) + "kB";


/* One language per page.
 * Every story and rumour carries its text in English, Spanish and Russian, so
 * a reader downloaded all three. Here each page and each /data file gets one
 * copy per language, with that language's text in the main fields and the
 * other two removed. /es/ and /ru/ are routed to the .es.html and .ru.html
 * pages (netlify.toml). The page code is unchanged: with no s.es or s.ru left
 * it shows the main fields, which already hold the right language.
 */
function bake(o, lang, keys) {
  const e = lang !== "en" && o[lang];
  if (e) {
    for (const k of keys) if (e[k]) o[k] = e[k];
    if (e.b && e.b.length) o.b = e.b;
  }
  delete o.es; delete o.ru; delete o.it;
  return o;
}
const STORY_KEYS = ["t", "d", "mkt", "auth"], RUMOR_KEYS = ["t", "d", "mkt", "why"];
const js = (v) => JSON.stringify(v).replace(/<\//g, "<\\/");


/* Front page in the HTML (Dec 2026).
 * The Daily builds its front page in the browser, so readers without scripts (search
 * engines, link previews, AI readers) saw empty columns. Here each language copy of the
 * Daily gets the same front page written into its HTML: lead story, four stories, the
 * Latest list, the next key dates, the Today line and three headlines per region.
 * The page script replaces it on load with the same content. Any error leaves the page
 * as it was, so this step can never break a deploy.
 */
const STORIES = { en: [], es: [], ru: [], it: [] };
const MONTHS = {
  en: ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
  es: ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"],
  it: ["gen","feb","mar","apr","mag","giu","lug","ago","set","ott","nov","dic"],
  ru: ["янв","фев","мар","апр","мая","июн","июл","авг","сен","окт","ноя","дек"],
};
const WORDS = {
  en: { today: "Today", latest: "Latest", kd: "Key dates", kda: "All key dates", byRegion: "By region", desk: (r) => `${r} Desk` },
  es: { today: "Hoy", latest: "Lo último", kd: "Fechas clave", kda: "Todas las fechas", byRegion: "Por región", desk: (r) => `Redacción ${r}` },
  it: { today: "Oggi", latest: "Le ultime", kd: "Date chiave", kda: "Tutte le date", byRegion: "Per regione", desk: (r) => `Redazione ${r}` },
  ru: { today: "Сегодня", latest: "Последние", kd: "Ключевые даты", kda: "Все даты", byRegion: "По регионам", desk: (r) => `Редакция: ${r}` },
};
const REGIONS = ["Europe","Latin America","Caribbean","Africa","Asia","Oceania"];
const escH = (x) => String(x == null ? "" : x).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function prerenderDaily(html, l, data) {
  try {
    const pick = (name) => { const m = html.match(new RegExp(`const ${name} = (\\{.*?\\});`)); return m ? JSON.parse(m[1]) : {}; };
    const U = l.toUpperCase(), CAT = l === "en" ? {} : pick(`CAT_${U}`), REG = l === "en" ? {} : pick(`REG_${U}`);
    const C = (x) => CAT[x] || x, R = (x) => REG[x] || x, W = WORDS[l], MON = MONTHS[l];
    const byId = new Map(STORIES[l].map((s) => [s.id, s]));
    const S = (data.order || []).map((id) => byId.get(id)).filter(Boolean)
      .map((s, i) => [s, i]).sort((x, y) => y[0].date.localeCompare(x[0].date) || x[1] - y[1]).map((x) => x[0])
      .filter((s) => !s.archive);
    const FP = S.filter((s) => !s.brief);
    if (FP.length < 5) throw new Error("too few stories");
    const short = (d) => { const [, m, dd] = d.split("-"); return dd ? `${+dd} ${MON[+m - 1]}` : MON[+m - 1]; };
    const fmt = (d) => { const [y, m, dd] = d.split("-"); return dd ? `${+dd} ${MON[+m - 1]} ${y}` : `${MON[+m - 1]} ${y}`; };
    const kick = (s) => `<span class="kicker">${escH(s.mkt)} · ${escH(C(s.cat))}</span>`;
    const link = (s, tag) => `<a href="#${s.id}" data-id="${s.id}"><${tag}>${escH(s.t)}</${tag}></a>`;
    const item = (s, tag) => `<article class="item">${kick(s)}${link(s, tag)}<p class="dek">${escH(s.d)}</p><span class="by">${fmt(s.date)}</span></article>`;
    const LEAD = FP[0], FOUR = FP.slice(1, 5), LATEST = FP.slice(5, 13);
    const ON = new Set([LEAD, ...FOUR, ...LATEST].map((s) => s.id));
    const c2 = `<article class="lead-art">${kick(LEAD)}${link(LEAD, "h1")}<p class="dek">${escH(LEAD.d)}</p><span class="by">${escH(W.desk(R(LEAD.reg)))} · ${fmt(LEAD.date)} · ${escH(LEAD.auth)}</span></article><div class="four">${FOUR.map((s) => item(s, "h2")).join("")}</div>`;
    const today = new Date().toISOString().slice(0, 10);
    const ci = { en: 2, es: 4, ru: 5, it: 6 }[l];
    const up = (data.cal || []).filter((c) => c[0].length === 10 && c[0] >= today).sort((a, b) => a[0].localeCompare(b[0])).slice(0, 5);
    const c3 = `<div>${LATEST.map((s) => `<a href="#${s.id}" data-id="${s.id}" class="lrow"><span class="dt">${short(s.date)}</span><span><b class="mk">${escH(s.mk)}</b> <span class="t">${escH(s.t)}</span></span></a>`).join("")}</div>`
      + (up.length ? `<section class="kd" aria-label="${escH(W.kd)}"><h2>${escH(W.kd)}</h2>${up.map((c) => { const s = byId.get(c[3]);
          return `<button type="button" class="row" data-id="${escH(c[3])}"><b class="d">${short(c[0])}</b><span><b class="mk">${escH(s ? s.mk : c[1])}</b> ${escH(c[ci] || c[2])}</span></button>`; }).join("")}<button type="button" class="all" id="kdAll">${escH(W.kda)}</button></section>` : "");
    const regions = `<div class="sec-h rg-h"><h2>${escH(W.byRegion)}</h2></div>` + REGIONS.map((r) => {
      const rest = S.filter((s) => s.reg === r && !ON.has(s.id)).slice(0, 3);
      return `<section class="region" id="sec-${r.toLowerCase().replace(/\s+/g, "-")}"><div class="wrap"><div class="sec-h"><h2>${escH(R(r))}</h2></div><div class="rlist">${rest.map((s) => `<a href="#${s.id}" data-id="${s.id}" class="rrow"><b class="mk">${escH(s.mk)}</b> <span class="t">${escH(s.t)}</span></a>`).join("")}</div></div></section>`;
    }).join("");
    const put = (h, from, to) => { if (!h.includes(from)) throw new Error("marker missing: " + from); return h.replace(from, () => to); };
    let out = html;
    out = put(out, '<div class="col c2 lead" id="c2"></div>', `<div class="col c2 lead" id="c2">${c2}</div>`);
    out = put(out, '<div id="c3" style="display:grid;gap:14px"></div>', `<div id="c3" style="display:grid;gap:14px">${c3}</div>`);
    out = put(out, '<div class="col c3"><div class="sec-h"><h2>Latest</h2></div>', `<div class="col c3"><div class="sec-h"><h2>${escH(W.latest)}</h2></div>`);
    out = put(out, '<div id="regions"></div>', `<div id="regions">${regions}</div>`);
    out = out.replace(/<b id="nMarkets">0<\/b>/, `<b id="nMarkets">${new Set(S.map((s) => s.mk)).size}</b>`);
    out = out.replace(/(<span class="kicker red">)Today(<\/span><a href="#([^"]*)" class="lnk" data-id="[^"]*">)([^<]*)(<\/a>)/,
      (m, a, b, id, txt, c) => { const s = byId.get(id); return a + escH(W.today) + b + (l !== "en" && s ? escH(s.t) : txt) + c; });
    return out;
  } catch (e) {
    console.log(`[build] front page pre-render skipped (${l}): ${e.message}`);
    return html;
  }
}

async function splitLanguages() {
  // Safety net first: the Spanish, Russian and Italian routes must never 404, so each
  // gets a full copy of the page before the slimmer version is attempted.
  for (const [src, base] of PAGES) {
    if (!existsSync(src)) continue;
    const html = await readFile(src, "utf8");
    for (const l of ["es", "ru", "it"]) await writeFile(`${base}.${l}.html`, html);
  }
  const done = new Set();
  for (const [src, base] of PAGES) {
    if (!existsSync(src)) continue;
    try {
      const html = await readFile(src, "utf8");
      const chunks = [...html.matchAll(/src="\/data\/([^"]+)\.js"/g)].map((m) => m[1]);
      for (const c of chunks) {
        if (done.has(c)) continue;
        const raw = await readFile(`data/${c}.js`, "utf8");
        // The rumors file (since 7 Nov) is "window.GS_R=[...];", not a GS_ADD chunk.
        if (raw.startsWith("window.GS_R=")) {
          const rum = JSON.parse(raw.slice(raw.indexOf("=") + 1, raw.lastIndexOf("]") + 1));
          for (const l of LANGS) {
            const out = rum.map((x) => bake(JSON.parse(JSON.stringify(x)), l, RUMOR_KEYS));
            await writeFile(`data/${c}.${l}.js`, `window.GS_R=${js(out)};\n`);
          }
          done.add(c);
          continue;
        }
        const arr = JSON.parse(raw.slice(raw.indexOf("(") + 1, raw.lastIndexOf(")")));
        for (const l of LANGS) {
          const out = arr.map((x) => bake(JSON.parse(JSON.stringify(x)), l, STORY_KEYS));
          STORIES[l].push(...out);
          await writeFile(`data/${c}.${l}.js`, `GS_ADD(${js(out)});\n`);
        }
        done.add(c);
      }
      const at = html.indexOf("const DATA = ");
      const open = html.indexOf("})(", at) + 3;
      let depth = 0, end = -1, inStr = false;
      for (let i = open; i < html.length; i++) {
        const ch = html[i];
        if (inStr) { if (ch === "\\") i++; else if (ch === '"') inStr = false; continue; }
        if (ch === '"') inStr = true;
        else if (ch === "{" || ch === "[") depth++;
        else if (ch === "}" || ch === "]") { depth--; if (depth === 0) { end = i + 1; break; } }
      }
      if (at < 0 || end < 0) throw new Error("DATA block not found");
      const data = JSON.parse(html.slice(open, end));
      for (const l of LANGS) {
        const d = JSON.parse(JSON.stringify(data));
        if (Array.isArray(d.rumors)) d.rumors = d.rumors.map((r) => bake(r, l, RUMOR_KEYS));
        let out = html.slice(0, open) + js(d) + html.slice(end);
        out = out.replace(/src="\/data\/([^"]+)\.js"/g, `src="/data/$1.${l}.js"`);
        out = out.replace(/<html( lang="[a-z]+")?>/, `<html lang="${l}">`);
        if (base === "daily/index") out = prerenderDaily(out, l, data);
        await writeFile(l === "en" ? src : `${base}.${l}.html`, out);
        console.log(`[build] ${l === "en" ? src : base + "." + l + ".html"}: ${kb(html.length)} -> ${kb(out.length)} page`);
      }
    } catch (e) {
      console.log(`[build] language split skipped for ${src}: ${e.message}`);
    }
  }
}

async function run() {
  try { await splitLanguages(); } catch (e) { console.log("[build] language split failed:", e.message); }
  let minifyJs, minifyHtml;
  try {
    minifyJs = (await import("terser")).minify;
    minifyHtml = (await import("html-minifier-terser")).minify;
  } catch (e) {
    console.log("[build] minifier unavailable, serving source as-is:", e.message);
    return;
  }

  for (const f of JS_FILES) {
    if (!existsSync(f)) continue;
    try {
      const src = await readFile(f, "utf8");
      const out = await minifyJs(src, TERSER);
      if (out.code && out.code.length) {
        await writeFile(f, out.code);
        console.log(`[build] ${f}: ${kb(src.length)} -> ${kb(out.code.length)}`);
      }
    } catch (e) {
      console.log(`[build] skip ${f}: ${e.message}`);
    }
  }

  for (const f of HTML_FILES) {
    if (!existsSync(f)) continue;
    try {
      const src = await readFile(f, "utf8");
      const out = await minifyHtml(src, {
        collapseWhitespace: true,
        conservativeCollapse: true, // keep one space, so inline spacing never shifts
        removeComments: true,
        minifyCSS: true,
        minifyJS: TERSER,
        keepClosingSlash: true,
      });
      if (out && out.length) {
        await writeFile(f, out);
        console.log(`[build] ${f}: ${kb(src.length)} -> ${kb(out.length)}`);
      }
    } catch (e) {
      console.log(`[build] skip ${f}: ${e.message}`);
    }
  }
}

run().then(
  () => process.exit(0),
  (e) => {
    console.log("[build] error, serving source as-is:", e && e.message);
    process.exit(0);
  }
);
