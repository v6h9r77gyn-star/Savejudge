/* 조희대 대법원장 탄핵 반대·우려 의견 지도 */
(() => {
  "use strict";

  const CATS = [
    { key: "all", label: "전체" },
    { key: "university", label: "대학" },
    { key: "school", label: "고교·중등" },
    { key: "legal", label: "법조인·법조단체" },
    { key: "civic", label: "시민단체" },
    { key: "media", label: "국내 언론" },
    { key: "foreign", label: "외신" },
    { key: "intlorg", label: "국제기구" },
  ];

  const CAT_LABEL = {
    university: "대학",
    school: "고교·중등",
    legal: "법조",
    civic: "시민단체",
    media: "언론",
    foreign: "외신",
    intlorg: "국제기구",
  };

  const KPIS = [
    { key: "all", label: "확인된 수록", cats: null, sub: "전체 항목" },
    { key: "university", label: "대학", cats: ["university"], sub: "학생회·단과대·개인 명의" },
    { key: "school", label: "고교·중등", cats: ["school"], sub: "고교·중학교" },
    { key: "legalorg", label: "법조·국제기구", cats: ["legal", "intlorg"], sub: "법관·변협·국제 법조단체" },
    { key: "civic", label: "시민단체", cats: ["civic"], sub: "성명·기자회견·집회" },
    { key: "press", label: "언론", cats: ["media", "foreign"], sub: "국내 사설·외신 보도" },
  ];

  const REGION_ORDER = ["서울", "경기", "인천", "부산", "대구", "경북", "경남", "울산", "대전", "세종", "충북", "충남", "광주", "전남", "전북", "강원", "제주"];

  const state = { cats: null, region: null, q: "", mapMode: "archive", panel: "region", limit: 24, court: "all" };
  const PAGE = 24;
  let DATA = null;
  let ITEMS = [];

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmtDate = (d) => {
    if (!d) return "발표일 미확인";
    const [y, m, day] = d.split("-");
    return `${Number(m)}.${Number(day)}`;
  };

  /* ── data ─────────────────────────────────────────── */
  async function load() {
    const res = await fetch("data/declarations.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(`데이터를 불러오지 못했습니다 (${res.status})`);
    DATA = await res.json();
    ITEMS = DATA.items.map((it) => ({
      ...it,
      _hay: [it.name, it.issuer, it.type, it.region, it.summary, it.quote, it.note, it.source?.outlet, it.source?.title]
        .filter(Boolean).join(" ").toLowerCase(),
    }));
  }

  const inCats = (it) => !state.cats || state.cats.includes(it.category);
  const matchesQ = (it) => !state.q || it._hay.includes(state.q.toLowerCase());
  const matchesRegion = (it) => !state.region || it.region === state.region;
  const filtered = () => ITEMS.filter((it) => inCats(it) && matchesQ(it) && matchesRegion(it));

  /* ── header / meta ────────────────────────────────── */
  function renderMeta() {
    $("#meta-asof").textContent = DATA.meta.as_of_label.replace(" 기준", "");
    $("#meta-count").textContent = `${ITEMS.length}건`;
    const outlets = new Set(ITEMS.map((i) => i.source?.outlet).filter(Boolean));
    $("#meta-sources").textContent = String(outlets.size);
    $("#context-text").textContent = DATA.meta.context.vote;
    $("#scope-text").textContent = DATA.meta.scope;
    $("#footer-meta").textContent = `${DATA.meta.title} · ${DATA.meta.as_of_label}`;
  }

  /* ── KPI ──────────────────────────────────────────── */
  function countFor(cats) {
    return cats ? ITEMS.filter((i) => cats.includes(i.category)).length : ITEMS.length;
  }
  function renderKpis() {
    const wrap = $("#kpis");
    wrap.innerHTML = KPIS.map((k) => {
      const n = countFor(k.cats);
      const pressed = JSON.stringify(state.cats) === JSON.stringify(k.cats);
      const color = k.key === "all" ? "var(--navy)"
        : k.key === "legalorg" ? "var(--cat-legal)"
        : k.key === "press" ? "var(--cat-media)"
        : `var(--cat-${k.key})`;
      return `<button type="button" class="kpi" data-kpi="${k.key}" aria-pressed="${pressed}" style="--k-color:${color}">
        <span class="k-label">${esc(k.label)}</span>
        <span class="k-num">${n}<span class="k-unit">건</span></span>
        <span class="k-sub">${esc(k.sub)}</span>
      </button>`;
    }).join("");
    $$(".kpi", wrap).forEach((el) => {
      el.addEventListener("click", () => {
        const k = KPIS.find((x) => x.key === el.dataset.kpi);
        state.cats = k.cats ? [...k.cats] : null;
        state.limit = PAGE;
        renderAll();
      });
    });
  }

  /* ── chips ────────────────────────────────────────── */
  function renderChips() {
    const wrap = $("#category-chips");
    wrap.innerHTML = CATS.map((c) => {
      const cats = c.key === "all" ? null : [c.key];
      const pressed = JSON.stringify(state.cats) === JSON.stringify(cats);
      const n = countFor(cats);
      return `<button type="button" class="chip" data-cat="${c.key}" aria-pressed="${pressed}">${esc(c.label)}<span class="c-count">${n}</span></button>`;
    }).join("");
    $$(".chip", wrap).forEach((el) => {
      el.addEventListener("click", () => {
        const c = el.dataset.cat;
        state.cats = c === "all" ? null : [c];
        state.limit = PAGE;
        renderAll();
      });
    });
  }

  /* ── map ──────────────────────────────────────────── */
  function colorFor(n) {
    if (!n) return "#ece7dc";
    if (n <= 2) return "#e6cfc1";
    if (n <= 5) return "#d5a48e";
    if (n <= 10) return "#bd775c";
    return "#a2482f";
  }

  /* 전국 집계 모드는 값의 범위가 넓어(0~39곳) 같은 5단계를 다른 기준으로 나눕니다 */
  function colorForNational(n) {
    if (!n) return "#ece7dc";
    if (n <= 2) return "#e6cfc1";
    if (n <= 7) return "#d5a48e";
    if (n <= 16) return "#bd775c";
    return "#a2482f";
  }

  /* 지도 모드에 따라 범례의 단위와 끝값을 바꿔, 색이 무엇을 뜻하는지 어긋나지 않게 합니다 */
  function renderLegend(national) {
    const legend = $("#map-legend");
    if (!legend) return;
    const swatches = '<i class="l0"></i><i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i>';
    legend.innerHTML = national
      ? `<span>0</span>${swatches}<span>17+</span><span class="legend-unit">개 대학</span>`
      : `<span>0</span>${swatches}<span>11+</span><span class="legend-unit">건</span>`;
    legend.title = national
      ? "전국 대학 집계 · 0 / 1~2 / 3~7 / 8~16 / 17개 대학 이상"
      : "이 아카이브 수록 · 0 / 1~2 / 3~5 / 6~10 / 11건 이상";
  }

  function regionCounts() {
    const m = {};
    ITEMS.forEach((it) => { if (it.region) m[it.region] = (m[it.region] || 0) + 1; });
    return m;
  }

  const REGION_KEY = {
    "서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천",
    "광주광역시": "광주", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
    "경기도": "경기", "강원도": "강원", "충청북도": "충북", "충청남도": "충남",
    "전라북도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남",
    "제주특별자치도": "제주",
  };
  const regionKeyOf = (name) => REGION_KEY[name] || name.replace(/(특별자치도|특별자치시|특별시|광역시|도)$/, "");

  /* 시·도 이름·버블 위치(군집 지역은 손으로 조정) */
  const LABEL_POS = {
    "서울": [302, 104, 336, 154], "인천": [204, 150], "경기": [372, 226], "강원": [442, 126],
    "충북": [412, 264], "충남": [246, 320], "세종": [334, 286], "대전": [356, 356],
    "경북": [512, 332], "대구": [468, 414], "울산": [572, 450], "경남": [428, 506],
    "부산": [547, 530], "전북": [286, 434], "광주": [244, 502], "전남": [258, 590],
    "제주": [238, 744],
  };

  function renderMap() {
    const svg = $("#korea-map");
    const gP = $("#map-provinces");
    const gB = $("#map-bubbles");
    const national = state.mapMode === "national" ? DATA.regions.aggregate.counts : null;
    const counts = regionCounts();
    const svgNS = "http://www.w3.org/2000/svg";
    svg.setAttribute("viewBox", window.KR_VIEWBOX);
    const vbW = 760;
    const dispW = svg.getBoundingClientRect().width || 520;
    const k = vbW / dispW; // SVG 단위 / 화면 px
    const nameSize = (11 * k).toFixed(1);

    gP.innerHTML = "";
    gB.innerHTML = "";

    window.KR_GEO.forEach((p) => {
      const key = regionKeyOf(p.name);
      const n = national ? (national[key] || 0) : (counts[key] || 0);
      const path = document.createElementNS(svgNS, "path");
      path.setAttribute("d", p.d);
      path.setAttribute("class", "province" + (state.region === key ? " is-selected" : ""));
      path.style.fill = national ? colorForNational(n) : colorFor(n);
      path.dataset.region = key;
      const t = document.createElementNS(svgNS, "title");
      t.textContent = `${key} · ${n}${national ? "개 대학" : "건"}`;
      path.appendChild(t);
      path.addEventListener("click", () => toggleRegion(key));
      gP.appendChild(path);

      const pos = LABEL_POS[key] || [p.cx, p.cy];
      const [lx, ly] = pos;
      const rPx = n === 0 ? 4 : Math.min(18, 7 + Math.sqrt(n) * 1.7);
      const r = rPx * k;
      const fontPx = Math.max(8, Math.min(11, rPx * 0.85));

      const name = document.createElementNS(svgNS, "text");
      const nx = pos[2] != null ? pos[2] : lx;
      const ny = pos[3] != null ? pos[3] : ly + r + 13 * k;
      name.setAttribute("x", nx); name.setAttribute("y", ny.toFixed(1));
      name.setAttribute("class", "prov-name");
      name.setAttribute("font-size", nameSize);
      name.textContent = key;
      gB.appendChild(name);

      const g = document.createElementNS(svgNS, "g");
      g.setAttribute("class", "bubble" + (n === 0 ? " is-zero" : "") + (state.region === key ? " is-selected" : ""));
      g.setAttribute("tabindex", "0");
      g.setAttribute("role", "button");
      g.setAttribute("aria-label", `${key} ${n}${national ? "개 대학" : "건"} 보기`);
      g.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); toggleRegion(key); }
      });
      const c = document.createElementNS(svgNS, "circle");
      c.setAttribute("cx", lx); c.setAttribute("cy", ly); c.setAttribute("r", r.toFixed(1));
      g.appendChild(c);
      if (n > 0) {
        const tx = document.createElementNS(svgNS, "text");
        tx.setAttribute("x", lx); tx.setAttribute("y", ly);
        tx.setAttribute("font-size", (fontPx * k).toFixed(1));
        tx.textContent = n;
        g.appendChild(tx);
      }
      const gt = document.createElementNS(svgNS, "title");
      gt.textContent = `${key} · ${n}${national ? "개 대학" : "건"}`;
      g.appendChild(gt);
      g.addEventListener("click", () => toggleRegion(key));
      gB.appendChild(g);
    });

    renderLegend(!!national);

    $("#map-note").textContent = national
      ? `전국 대학 시국선언 집계(참고) · ${DATA.regions.aggregate.as_of} 기준 · ${DATA.regions.aggregate.total_universities}개 대학 / ${DATA.regions.aggregate.total_declarations}건(익명 선언 포함 전체). 집계 사이트 화면은 익명 선언을 빼고 ${DATA.regions.aggregate.default_view.universities}개 대학 / ${DATA.regions.aggregate.default_view.declarations}건으로 보이며, 이 화면의 숫자는 개별 보도로 확인된 대학 수와 다릅니다.`
      : "색과 숫자는 이 아카이브에 수록된 항목 수입니다. '전국' 또는 '해외'로 분류된 법조·언론·국제기구 항목은 지도에 표시되지 않습니다.";
  }

  function toggleRegion(key) {
    state.region = state.region === key ? null : key;
    state.panel = "region";
    state.limit = PAGE;
    renderAll();
    if (state.region) {
      const el = $("#map-section");
      const y = el.getBoundingClientRect().top + window.scrollY - 70;
      if (window.scrollY > y + 200) window.scrollTo({ top: y, behavior: "smooth" });
    }
  }

  /* ── panel ────────────────────────────────────────── */
  function miniList(items, limit) {
    const list = items.slice(0, limit || 99);
    return `<ul class="mini-list">${list.map((it) => `
      <li>
        <button type="button" class="mini-link" data-target="card-${esc(it.id)}" style="all:unset;cursor:pointer;display:block">
          <div class="m-name"><span class="cat-dot ${esc(it.category)}"></span>${esc(it.name)}</div>
          <div class="m-issuer">${esc(it.issuer)}</div>
          <div class="m-meta">${esc(CAT_LABEL[it.category] || "")} · ${esc(it.type)} · ${esc(fmtDate(it.date))}</div>
        </button>
      </li>`).join("")}</ul>`;
  }

  function renderPanel() {
    const regionEl = $("#panel-region");
    const globalEl = $("#panel-global");
    $$(".panel-tabs button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.panel === state.panel)));
    regionEl.hidden = state.panel !== "region";
    globalEl.hidden = state.panel !== "global";

    if (state.panel === "region") {
      if (state.region) {
        const list = ITEMS.filter((i) => i.region === state.region && inCats(i) && matchesQ(i));
        const nat = DATA.regions.aggregate.counts[state.region];
        regionEl.innerHTML = `
          <button type="button" class="back-link" id="panel-back">← 전체 지역 보기</button>
          <h3>${esc(state.region)}</h3>
          <p class="p-sub">수록 ${list.length}건${nat ? ` · 전국 대학 집계 ${nat}곳(참고)` : ""}</p>
          ${list.length ? miniList(list) : `<p class="p-sub">이 지역에 수록된 항목이 없습니다.</p>`}`;
        $("#panel-back").addEventListener("click", () => { state.region = null; renderAll(); });
      } else {
        const counts = regionCounts();
        const rows = REGION_ORDER.filter((r) => counts[r]).sort((a, b) => counts[b] - counts[a]);
        const max = Math.max(1, ...rows.map((r) => counts[r]));
        const extra = ITEMS.filter((i) => i.region === "전국").length;
        const abroad = ITEMS.filter((i) => i.region === "해외").length;
        regionEl.innerHTML = `
          <h3>지역별 수록</h3>
          <p class="p-sub">시·도를 누르면 목록이 그 지역으로 좁혀집니다.</p>
          <ul class="region-list">${rows.map((r) => `
            <li><button type="button" data-region="${esc(r)}">
              <span class="r-name">${esc(r)}</span>
              <span class="r-bar"><span style="width:${Math.round(counts[r] / max * 100)}%"></span></span>
              <span class="r-num">${counts[r]}</span>
            </button></li>`).join("")}</ul>
          <p class="p-sub" style="margin-top:14px">전국 단위 발표 ${extra}건 · 해외(외신·국제기구) ${abroad}건은 지도에 표시되지 않습니다.</p>`;
        $$("[data-region]", regionEl).forEach((b) => b.addEventListener("click", () => toggleRegion(b.dataset.region)));
      }
    } else {
      const orgs = ITEMS.filter((i) => i.category === "intlorg");
      const press = ITEMS.filter((i) => i.category === "foreign");
      globalEl.innerHTML = `
        <h3>국제기구·국제 법조단체</h3>
        <p class="p-sub">유엔 특별보고관과 국제 법조단체가 공개적으로 낸 우려·비판입니다.</p>
        ${miniList(orgs)}
        <h3 style="margin-top:18px">외신 보도</h3>
        <p class="p-sub">외신은 탄핵 반대 성명을 낸 것이 아니라 사법부 독립 우려를 집중 보도했습니다.</p>
        ${miniList(press)}`;
    }

    $$(".mini-link").forEach((b) => b.addEventListener("click", () => jumpTo(b.dataset.target)));
  }

  function jumpTo(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    el.classList.remove("flash");
    void el.offsetWidth;
    el.classList.add("flash");
  }

  /* ── charts ───────────────────────────────────────── */
  function chartWidth(id, fallback) {
    const el = document.getElementById(id);
    const w = el ? el.clientWidth : 0;
    return Math.max(280, Math.round(w || fallback));
  }

  function lineChart() {
    const series = DATA.trend.university_series;
    const W = chartWidth("chart-line", 560);
    const narrow = W < 460;
    const H = 250, padL = 34, padR = 14, padT = 20, padB = 38;
    const maxY = 150;
    const x = (i) => padL + (i * (W - padL - padR)) / (series.length - 1);
    const y = (v) => padT + (1 - v / maxY) * (H - padT - padB);
    const pts = series.map((s, i) => [x(i), y(s.universities)]);
    const line = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("");
    const area = `${line}L${pts[pts.length - 1][0]},${H - padB}L${pts[0][0]},${H - padB}Z`;
    const ticks = [0, 50, 100, 150];
    const grid = ticks.map((t) => `<line class="grid" x1="${padL}" x2="${W - padR}" y1="${y(t)}" y2="${y(t)}"/>
      <text class="lbl" x="${padL - 7}" y="${y(t) + 3}" text-anchor="end">${t}</text>`).join("");
    /* 화면 폭에 맞춰 라벨을 균등 간격으로 골라, 10개 시점에서도 겹치지 않게 합니다 */
    const pickLabels = (count) => {
      if (count >= series.length) return series.map((_, i) => i);
      const idx = new Set();
      for (let j = 0; j < count; j += 1) idx.add(Math.round((j * (series.length - 1)) / (count - 1)));
      return [...idx].sort((a, b) => a - b);
    };
    const labelIdx = narrow ? pickLabels(4) : (W < 760 ? pickLabels(5) : series.map((_, i) => i));
    const labels = labelIdx.map((i) => {
      const s = series[i];
      const lx = x(i), ly = H - padB + 16;
      const anchor = i === 0 ? "start" : (i === series.length - 1 ? "end" : "middle");
      return `<text class="lbl" x="${lx}" y="${ly}" text-anchor="${anchor}">${esc(s.label)}</text>`;
    }).join("");
    const dots = series.map((s, i) => `
      <circle class="dot" cx="${x(i)}" cy="${y(s.universities)}" r="4"/>
      <text class="lbl-strong" x="${x(i)}" y="${y(s.universities) - 9}" text-anchor="middle">${s.universities}</text>
      <title>${esc(s.label)} · ${s.universities}개 대학${s.declarations ? ` / ${s.declarations}건` : ""} (${esc(s.source)})</title>`).join("");

    $("#chart-line").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="대학 시국선언 누적 추이 선 그래프">
      <defs><linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#a8432c" stop-opacity=".22"/>
        <stop offset="100%" stop-color="#a8432c" stop-opacity="0"/>
      </linearGradient></defs>
      ${grid}
      <line class="axis" x1="${padL}" x2="${W - padR}" y1="${H - padB}" y2="${H - padB}"/>
      <path class="area" d="${area}"/>
      <path class="line" d="${line}"/>
      ${dots}${labels}
    </svg>`;
    const first = series[0], last = series[series.length - 1];
    $("#chart-line-foot").innerHTML = `${esc(first.label)} ${first.universities}개 대학 → ${esc(last.label)} ${last.universities}개 대학. 출처: ${[...new Set(series.map((s) => s.source))].map((s) => esc(s)).join(" · ")}.${DATA.trend.note ? ` ${esc(DATA.trend.note)}` : ""}`;
  }

  function barChart() {
    const data = DATA.trend.daily_student_bodies;
    const W = chartWidth("chart-bar", 380);
    const H = 250, padL = 30, padR = 12, padT = 24, padB = 40;
    const maxY = 55;
    const bw = (W - padL - padR) / data.length * 0.46;
    const step = (W - padL - padR) / data.length;
    const y = (v) => padT + (1 - v / maxY) * (H - padT - padB);
    const bars = data.map((d, i) => {
      const cx = padL + step * i + step / 2;
      const h = (H - padT - padB) * (d.count / maxY);
      return `<rect class="bar" x="${(cx - bw / 2).toFixed(1)}" y="${y(d.count).toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" rx="3">
        <title>${esc(d.label)} · ${d.count}건</title></rect>
        <text class="lbl-strong" x="${cx}" y="${(y(d.count) - 7).toFixed(1)}" text-anchor="middle">${d.count}</text>
        <text class="lbl" x="${cx}" y="${H - padB + 16}" text-anchor="middle">${esc(d.label)}</text>`;
    }).join("");
    const grid = [0, 20, 40].map((t) => `<line class="grid" x1="${padL}" x2="${W - padR}" y1="${y(t)}" y2="${y(t)}"/>
      <text class="lbl" x="${padL - 6}" y="${y(t) + 3}" text-anchor="end">${t}</text>`).join("");
    $("#chart-bar").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="일자별 학생회 명의 성명 건수 막대 그래프">
      ${grid}
      <line class="axis" x1="${padL}" x2="${W - padR}" y1="${H - padB}" y2="${H - padB}"/>
      ${bars}
    </svg>`;
    const src = DATA.trend.daily_source;
    $("#chart-bar-foot").innerHTML = `총학생회·중앙운영위원회 등 학생 대표기구 명의 성명 기준입니다. 출처: ${esc(src.outlet)} (${esc(src.date)}). 12.14는 집계 시점 이전 자료입니다.`;
  }

  /* ── timeline ─────────────────────────────────────── */
  const TIMELINE = [
    { d: "2026-11-19", title: "시민단체 공동 기자회견", desc: "한국NGO연합·자유대한민국수호국제연대·한국교육자유시민연합이 대법원 앞에서 국정조사·탄핵 추진 중단을 촉구했다.", src: "한국NGO신문" },
    { d: "2026-11-21", title: "변호사단체 ‘착한법 만드는 사람들’ 성명", desc: "탄핵소추권을 사법부 압박의 도구로 삼지 말라고 촉구했다.", src: "뉴시스" },
    { d: "2026-11-24", title: "경실련·대한변호사협회 성명", desc: "진보 성향 경실련까지 “법관 탄핵은 답이 아니다”라며 재고를 요구했고, 대한변협도 우려 성명을 냈다.", src: "중앙일보" },
    { d: "2026-11-30", title: "전국법관대표회의, 91 대 14로 반대 입장 채택", desc: "참석 법관 110명 중 91명이 부당한 탄핵에 반대하는 공동 입장에 찬성했다.", src: "중앙일보" },
    { d: "2026-12-02", title: "국제법관협회(IAJ) 성명", desc: "93개국 법관단체를 대표하는 IAJ 회장단이 탄핵 추진 즉각 중단을 촉구했다.", src: "세계일보" },
    { d: "2026-12-04", title: "전국법원장회의 공동 입장", desc: "법원장 46명이 “재판의 독립을 심대하게 침해하는 부당한 탄핵”에 단호히 반대한다고 밝혔다.", src: "한국경제" },
    { d: "2026-12-08", title: "유엔 특별보고관, 한국 정부에 우려 서한", desc: "마거릿 새터스웨이트 특별보고관이 성급한 탄핵이 사법부 독립과 공정한 재판을 위협할 수 있다고 경고했다.", src: "Reuters" },
    { d: "2026-12-10", title: "국회, 탄핵소추안 가결 (찬성 169·반대 4)", desc: "재석 180명 중 찬성 169명으로 가결됐다. 같은 날 국제법률가위원회(ICJ)가 규탄 성명을 냈다.", src: "연합뉴스·ICJ", vote: true },
    { d: "2026-12-11", title: "대학가 시국선언 확산", desc: "한양대를 시작으로 고려대·충남대·충북대·경북대·전남대·부산 10개 대학 등에서 학생회 명의 성명이 이어졌다.", src: "조선일보·문화일보" },
    { d: "2026-12-13", title: "로스쿨 학생 1,063명 공동성명", desc: "전국 25개 로스쿨 학생들이 충분한 숙의 없는 탄핵이 법관의 독립적 판단을 위축시킬 수 있다고 우려했다.", src: "헤럴드경제" },
    { d: "2026-12-14", title: "법원 6곳 판사회의 · 변호사 895명 · 법학 교수 183명", desc: "서울고법·서울가정법원·서울북부지법·대구지법·대구고법 판사회의가 탄핵소추에 유감을 표명했고(서울중앙지법 2차 회의는 정족수 미달), 변호사 895명과 법학 교수 183명이 시국성명을 냈다. 전국 대학 시국선언은 137개 대학·293건으로 집계됐다.", src: "연합뉴스·뉴시스·조선일보" },
    { d: "2026-12-15", title: "탄핵 반대 서명 36만 명 · 교총·참여연대도 우려", desc: "주진우 의원실 온라인 서명이 36만 명(다른 서명까지 합치면 40만 명 넘음)을 넘었고, 법학 교수 183명과 한국교원단체총연합회가 우려를 냈다. 진보 성향 참여연대도 절차의 급박함과 사회적 갈등을 우려했고, 헌재는 첫 변론준비기일을 12.29로 잡았다.", src: "조선일보·연합뉴스·한겨레" },
  ];

  function renderTimeline() {
    $("#timeline").innerHTML = TIMELINE.map((t) => `
      <li class="${t.vote ? "is-vote" : ""}">
        <div class="t-date">${esc(t.d.replace(/-/g, "."))}</div>
        <div class="t-title">${esc(t.title)}</div>
        <p class="t-desc">${esc(t.desc)}</p>
        <div class="t-src">출처: ${esc(t.src)}</div>
      </li>`).join("");
  }

  /* ── courts ───────────────────────────────────────── */
  const COURT_FILTERS = [
    { key: "all", label: "전체", cls: "is-all" },
    { key: "표명", label: "입장 표명", cls: "is-yes" },
    { key: "없음", label: "입장 없음", cls: "is-no" },
    { key: "예정", label: "예정", cls: "is-soon" },
  ];

  function renderCourts() {
    const data = DATA.courts;
    if (!data) return;
    const rows = data.items;
    const count = (s) => rows.filter((r) => r.status === s).length;
    const biggest = rows.filter((r) => r.status === "표명" && r.detail && /\d+\/\d+|만장일치|전원/.test(r.detail)).slice(-4);
    const visible = state.court === "all" ? rows : rows.filter((r) => r.status === state.court);

    $("#court-summary").innerHTML = `
      ${COURT_FILTERS.map((f) => {
        const n = f.key === "all" ? rows.length : count(f.key);
        return `<button type="button" class="cs-chip ${f.cls}${state.court === f.key ? " is-active" : ""}" data-court="${f.key}" aria-pressed="${state.court === f.key}">${f.label} <b>${n}</b></button>`;
      }).join("")}
      <span class="cs-note">2026.11.25 ~ 12.22 보도 기준 · 칩을 눌러 결과별로 볼 수 있습니다</span>`;

    $("#court-table").innerHTML = `
      <div class="ct-row ct-head" aria-hidden="true">
        <span>날짜</span><span>법원</span><span>결과</span><span>내용</span>
      </div>
      ${visible.map((r) => `
        <div class="ct-row is-${esc(r.status === "표명" ? "yes" : r.status === "없음" ? "no" : "soon")}">
          <span class="ct-date">${esc(fmtDate(r.date))}</span>
          <span class="ct-court">${esc(r.court)}</span>
          <span class="ct-status">${esc(r.status)}</span>
          <span class="ct-detail">${esc(r.detail || "")}${r.source && r.source.url ? ` <a href="${esc(r.source.url)}" target="_blank" rel="noopener noreferrer" aria-label="출처 보기">↗</a>` : ""}</span>
        </div>`).join("")}`;

    const btxt = biggest.map((r) => `${r.court.replace(" 전체판사회의", "")} ${r.detail.replace(/^참여 |^참석 |^재적 \d+명 중 /g, "")}`).join(" · ");
    const shown = state.court === "all" ? "" : ` ‘${state.court}’ ${visible.length}행만 표시 중.`;
    $("#court-note").textContent = `${data.note}${shown} 표명 사례 중 표결 규모가 확인된 곳: ${btxt}.`;
  }

  function bindCourtChips() {
    $("#court-summary").addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-court]");
      if (!btn) return;
      state.court = btn.dataset.court;
      renderCourts();
    });
  }

  /* ── share text ───────────────────────────────────── */
  function summaryText() {
    const list = filtered();
    const byCat = {};
    list.forEach((it) => { byCat[it.category] = (byCat[it.category] || 0) + 1; });
    const catLine = ["university", "school", "legal", "civic", "media", "foreign", "intlorg"]
      .filter((c) => byCat[c]).map((c) => `${CAT_LABEL[c]} ${byCat[c]}`).join(" · ");
    const recent = [...list]
      .sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")))
      .slice(0, 6)
      .map((it) => `· ${fmtDate(it.date)} ${it.name} — ${it.summary.split(".")[0].trim()}`);
    const scope = [];
    if (state.cats) scope.push(state.cats.map((c) => CAT_LABEL[c]).join("·"));
    if (state.region) scope.push(state.region);
    if (state.q) scope.push(`“${state.q}”`);
    const head = `${DATA.meta.title} (${DATA.meta.as_of_label})`;
    const filterLine = scope.length ? `조건: ${scope.join(" / ")}` : "조건: 전체";
    const courts = DATA.courts ? `\n법원별 판사회의: 입장 표명 ${DATA.courts.items.filter((r) => r.status === "표명").length}곳 · 입장 없음 ${DATA.courts.items.filter((r) => r.status === "없음").length}곳 · 예정 ${DATA.courts.items.filter((r) => r.status === "예정").length}곳` : "";
    return [head, filterLine, `수록 ${list.length}건 (${catLine})`, "", "최근 발표", ...recent, courts,
      "찬성·중립 입장은 담지 않은 한쪽 입장의 기록입니다.", `출처·전체 목록: ${location.origin}${location.pathname}`].join("\n");
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (e) { /* 아래 대체 경로 사용 */ }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;top:-1000px;left:0;opacity:0";
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  /* ── cards ────────────────────────────────────────── */
  function renderCards() {
    const list = filtered();
    const cards = $("#cards");
    const shown = list.slice(0, state.limit);
    $("#empty").hidden = list.length > 0;
    $("#result-line").textContent = list.length === shown.length
      ? `${list.length}건 · 총 ${ITEMS.length}건 중`
      : `${list.length}건 중 ${shown.length}건 표시 · 총 ${ITEMS.length}건 수록`;

    cards.innerHTML = shown.map((it) => `
      <article class="card" id="card-${esc(it.id)}" style="--c-color:var(--cat-${esc(it.category)})">
        <div class="card-top">
          <span class="badge cat">${esc(CAT_LABEL[it.category] || it.category)}</span>
          <span class="badge">${esc(it.type)}</span>
          <span class="region-tag">${esc(it.region || "")}</span>
          <span class="card-date">${esc(fmtDate(it.date))}</span>
        </div>
        <h3>${esc(it.name)}</h3>
        <p class="issuer">${esc(it.issuer)}</p>
        <p class="summary">${esc(it.summary)}</p>
        ${it.quote ? `<blockquote>“${esc(it.quote)}”</blockquote>` : ""}
        ${it.note ? `<p class="note">※ ${esc(it.note)}</p>` : ""}
        <div class="card-foot">
          <span class="src-outlet">${esc(it.source.outlet)} · ${esc(it.source.date)}</span>
          <a href="${esc(it.source.url)}" target="_blank" rel="noopener noreferrer">출처 보기 ↗</a>
        </div>
      </article>`).join("");
  }

  function renderActiveFilters() {
    const el = $("#active-filters");
    const parts = [];
    if (state.cats) parts.push(`<button type="button" class="filter-pill" data-clear="cats">${esc(state.cats.map((c) => CAT_LABEL[c]).join(" · "))}<span>×</span></button>`);
    if (state.region) parts.push(`<button type="button" class="filter-pill" data-clear="region">${esc(state.region)}<span>×</span></button>`);
    if (state.q) parts.push(`<button type="button" class="filter-pill" data-clear="q">“${esc(state.q)}”<span>×</span></button>`);
    el.hidden = parts.length === 0;
    el.innerHTML = parts.join("");
    $$("[data-clear]", el).forEach((b) => b.addEventListener("click", () => {
      const k = b.dataset.clear;
      if (k === "cats") state.cats = null;
      if (k === "region") state.region = null;
      if (k === "q") { state.q = ""; $("#search").value = ""; $("#search-clear").hidden = true; }
      state.limit = PAGE;
      renderAll();
    }));
  }

  function renderMore() {
    const wrap = $("#more-wrap");
    const total = filtered().length;
    if (!wrap) return;
    if (total <= state.limit) { wrap.hidden = true; return; }
    wrap.hidden = false;
    $("#more-btn").textContent = `더 보기 (${total - state.limit}건 남음)`;
  }

  /* ── petitions ────────────────────────────────────── */
  function renderPetitions() {
    $("#petitions").innerHTML = DATA.petitions.items.map((p) => `
      <div class="petition">
        <div class="p-name">${esc(p.name)}</div>
        <div class="p-host">${esc(p.host)}</div>
        <div class="p-count">${esc(p.count)}</div>
        <div class="p-meta">${esc(p.as_of)} 기준${p.note ? ` · ${esc(p.note)}` : ""}</div>
        <a href="${esc(p.source.url)}" target="_blank" rel="noopener noreferrer">출처: ${esc(p.source.outlet)} ↗</a>
      </div>`).join("");
  }

  /* ── url sync ─────────────────────────────────────── */
  function syncUrl() {
    const p = new URLSearchParams();
    if (state.cats) p.set("cat", state.cats.join(","));
    if (state.region) p.set("region", state.region);
    if (state.q) p.set("q", state.q);
    const q = p.toString();
    history.replaceState(null, "", q ? `?${q}` : location.pathname);
  }
  function readUrl() {
    const p = new URLSearchParams(location.search);
    if (p.get("cat")) state.cats = p.get("cat").split(",").filter((c) => CAT_LABEL[c]);
    if (p.get("region")) state.region = p.get("region");
    if (p.get("q")) { state.q = p.get("q"); $("#search").value = state.q; $("#search-clear").hidden = false; }
  }

  /* ── render all ───────────────────────────────────── */
  function renderAll() {
    renderKpis();
    renderChips();
    renderMap();
    renderPanel();
    renderCards();
    renderMore();
    renderActiveFilters();
    if (state.mapMode === "national") { $("#map-mode-archive").classList.remove("is-on"); $("#map-mode-national").classList.add("is-on"); }
    else { $("#map-mode-archive").classList.add("is-on"); $("#map-mode-national").classList.remove("is-on"); }
    syncUrl();
  }

  /* ── events ───────────────────────────────────────── */
  function bind() {
    $("#search").addEventListener("input", (e) => {
      state.q = e.target.value.trim();
      state.limit = PAGE;
      $("#search-clear").hidden = !state.q;
      renderAll();
    });
    $("#search-clear").addEventListener("click", () => {
      state.q = ""; state.limit = PAGE; $("#search").value = ""; $("#search-clear").hidden = true; renderAll();
    });
    $("#more-btn").addEventListener("click", () => {
      state.limit += PAGE;
      renderCards();
      renderMore();
    });
    $("#map-mode-archive").addEventListener("click", () => { state.mapMode = "archive"; renderAll(); });
    $("#map-mode-national").addEventListener("click", () => { state.mapMode = "national"; renderAll(); });
    $$(".panel-tabs button").forEach((b) => b.addEventListener("click", () => { state.panel = b.dataset.panel; renderPanel(); }));
    let rt;
    window.addEventListener("resize", () => {
      clearTimeout(rt);
      rt = setTimeout(() => { renderMap(); lineChart(); barChart(); }, 160);
    });
    $("#share-btn").addEventListener("click", async () => {
      const url = location.href;
      try {
        if (navigator.share) { await navigator.share({ title: document.title, url }); }
        else { await copyText(url); }
        const t = $("#share-toast");
        t.hidden = false;
        setTimeout(() => { t.hidden = true; }, 2200);
      } catch (err) {
        /* 사용자가 공유를 취소한 경우 */
      }
    });
    $("#copy-summary").addEventListener("click", async () => {
      const ok = await copyText(summaryText());
      const t = $("#copy-toast");
      t.textContent = ok ? "요약 문구를 복사했습니다" : "복사에 실패했습니다. 화면의 목록을 이용해 주세요";
      t.hidden = false;
      setTimeout(() => { t.hidden = true; }, 2600);
    });
  }

  /* ── init ─────────────────────────────────────────── */
  (async function init() {
    try {
      await load();
      readUrl();
      renderMeta();
      renderTimeline();
      renderCourts();
      lineChart();
      barChart();
      renderPetitions();
      bindCourtChips();
      bind();
      renderAll();
      /* CSS 적용 후 실제 픽셀 폭으로 지도 텍스트 크기를 다시 계산 */
      requestAnimationFrame(() => {
        renderMap();
        requestAnimationFrame(() => renderMap());
      });
      document.documentElement.dataset.ready = "1";
    } catch (err) {
      document.body.insertAdjacentHTML("afterbegin",
        `<p style="padding:16px;background:#fbe9e4;color:#7d2f1d;font-size:14px">${esc(err.message)}</p>`);
      console.error(err);
    }
  })();
})();
