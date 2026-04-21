/* World Headlines — main app controller.
 *
 * Coordinates: filter state, map component, secondary filters (multi-select
 * checkbox dropdowns), i18n, theme, data fetches, and render.
 *
 * Filter model
 * ------------
 * Every dimension except `q` is an array of strings. Empty array ⇒ no filter.
 *   country[]         - countries mentioned in the article (primary)
 *   outlet_country[]  - outlet's home country
 *   outlet[]          - outlet IDs
 *   language[], topic[], sector[], religion[], political_lean[]
 *
 * `state.group` (single string) is separate; selecting a group replaces
 * `country` with the group's member list. The map and region chips are
 * shortcuts that also write into `country` / `outlet_country`.
 */

import { createWorldMap } from "/map.js";

/* -------------------------------------------------------------------------
 * i18n
 * -----------------------------------------------------------------------*/

const I18N = {
  en: {
    locale_name: "English",
    brand: "World Headlines",
    tagline: "Global press, one screen",
    search_aria: "Search headlines",
    search_placeholder: "Search headlines…",
    refresh: "Refresh",
    theme_light: "Light",
    theme_dark: "Dark",
    theme_toggle: "Toggle theme",
    language_name: "Language",
    geo_title: "Where in the world?",
    geo_subtitle: "Click a region, country, or affiliation.",
    map_collapse: "Collapse map",
    map_expand: "Expand map",
    all_regions: "All regions",
    groups_title: "Affiliations",
    legend_countries: "Countries",
    legend_hover: "Hover",
    legend_selected: "Selected",
    active_filters: "Active filters:",
    none: "none",
    country: "Country (mentioned)",
    outlet_country: "Outlet origin",
    topic: "Topic",
    sector: "Sector",
    religion: "Religion",
    outlet: "Outlet",
    language: "Language",
    lean: "Political lean",
    sort: "Sort",
    any: "Any",
    sort_new: "Newest first",
    sort_old: "Oldest first",
    sort_outlet: "Outlet A–Z",
    headlines: "Headlines",
    prev: "← Newer",
    next: "Older →",
    shown_suffix: "shown",
    page: "Page",
    loading: "Loading…",
    just_now: "just now",
    min_ago: "min ago",
    h_ago: "h ago",
    d_ago: "d ago",
    latest_unknown: "—",
    stats_template: "{count} headlines · latest {latest}",
    filter_label_group: "Affiliation",
    filter_label_country: "Country (mentioned)",
    filter_label_outlet_country: "Outlet origin",
    filter_label_region: "Region",
    filter_label_q: "Query",
    msel_any: "Any",
    msel_search: "Search…",
    msel_select_all: "Select all",
    msel_clear: "Clear",
    msel_no_results: "No matches",
    msel_selected: "{n} selected",
    no_results_title: "No matching headlines.",
    no_results_body: "Try clearing filters or pressing Refresh.",
    region_AMER: "Americas",
    region_EUR:  "Europe",
    region_MENA: "Middle East & N. Africa",
    region_SSA:  "Sub-Saharan Africa",
    region_APAC: "Asia-Pacific",
    region_SCA:  "South & Central Asia",
    region_OCEANIA: "Oceania",
  },
  ko: {
    locale_name: "한국어",
    brand: "세계 헤드라인",
    tagline: "전 세계 언론, 한 화면에",
    search_aria: "헤드라인 검색",
    search_placeholder: "헤드라인 검색…",
    refresh: "새로고침",
    theme_light: "밝게",
    theme_dark: "어둡게",
    theme_toggle: "테마 전환",
    language_name: "언어",
    geo_title: "지역을 선택하세요",
    geo_subtitle: "지역·국가·연합을 클릭하세요.",
    map_collapse: "지도 접기",
    map_expand: "지도 펼치기",
    all_regions: "전체 지역",
    groups_title: "국제 연합",
    legend_countries: "국가",
    legend_hover: "마우스 위",
    legend_selected: "선택됨",
    active_filters: "적용된 필터:",
    none: "없음",
    country: "관련 국가",
    outlet_country: "언론사 본국",
    topic: "주제",
    sector: "분야",
    religion: "종교",
    outlet: "언론사",
    language: "언어",
    lean: "정치 성향",
    sort: "정렬",
    any: "전체",
    sort_new: "최신순",
    sort_old: "오래된순",
    sort_outlet: "언론사 가나다순",
    headlines: "헤드라인",
    prev: "← 최신",
    next: "이전 →",
    shown_suffix: "개 표시",
    page: "페이지",
    loading: "불러오는 중…",
    just_now: "방금",
    min_ago: "분 전",
    h_ago: "시간 전",
    d_ago: "일 전",
    latest_unknown: "—",
    stats_template: "{count}개 · 최신 {latest}",
    filter_label_group: "연합",
    filter_label_country: "관련 국가",
    filter_label_outlet_country: "언론사 본국",
    filter_label_region: "지역",
    filter_label_q: "검색어",
    msel_any: "전체",
    msel_search: "검색…",
    msel_select_all: "전체 선택",
    msel_clear: "선택 해제",
    msel_no_results: "결과 없음",
    msel_selected: "{n}개 선택됨",
    no_results_title: "일치하는 헤드라인이 없습니다.",
    no_results_body: "필터를 지우거나 새로고침을 눌러보세요.",
    region_AMER: "아메리카",
    region_EUR:  "유럽",
    region_MENA: "중동·북아프리카",
    region_SSA:  "사하라 이남 아프리카",
    region_APAC: "아시아·태평양",
    region_SCA:  "남·중앙아시아",
    region_OCEANIA: "오세아니아",
  },
  zh: {
    locale_name: "中文（简体）",
    brand: "世界头条",
    tagline: "全球新闻，一屏尽览",
    search_aria: "搜索头条",
    search_placeholder: "搜索头条…",
    refresh: "刷新",
    theme_light: "浅色",
    theme_dark: "深色",
    theme_toggle: "切换主题",
    language_name: "语言",
    geo_title: "选择地区",
    geo_subtitle: "点击地区、国家或组织。",
    map_collapse: "收起地图",
    map_expand: "展开地图",
    all_regions: "所有地区",
    groups_title: "国际组织",
    legend_countries: "国家",
    legend_hover: "悬停",
    legend_selected: "已选",
    active_filters: "当前筛选：",
    none: "无",
    country: "相关国家",
    outlet_country: "媒体所在国",
    topic: "主题",
    sector: "行业",
    religion: "宗教",
    outlet: "媒体",
    language: "语言",
    lean: "政治倾向",
    sort: "排序",
    any: "全部",
    sort_new: "最新优先",
    sort_old: "最早优先",
    sort_outlet: "媒体 A–Z",
    headlines: "头条",
    prev: "← 更新",
    next: "更旧 →",
    shown_suffix: "条",
    page: "第",
    loading: "加载中…",
    just_now: "刚刚",
    min_ago: "分钟前",
    h_ago: "小时前",
    d_ago: "天前",
    latest_unknown: "—",
    stats_template: "{count} 条 · 最新 {latest}",
    filter_label_group: "组织",
    filter_label_country: "相关国家",
    filter_label_outlet_country: "媒体所在国",
    filter_label_region: "地区",
    filter_label_q: "关键词",
    msel_any: "全部",
    msel_search: "搜索…",
    msel_select_all: "全选",
    msel_clear: "清空",
    msel_no_results: "没有匹配",
    msel_selected: "已选 {n} 项",
    no_results_title: "没有匹配的头条。",
    no_results_body: "请清除筛选或点击刷新。",
    region_AMER: "美洲",
    region_EUR:  "欧洲",
    region_MENA: "中东和北非",
    region_SSA:  "撒哈拉以南非洲",
    region_APAC: "亚太",
    region_SCA:  "南亚和中亚",
    region_OCEANIA: "大洋洲",
  },
  yue: {
    locale_name: "中文（廣東話）",
    brand: "世界頭條",
    tagline: "全球新聞，一屏睇晒",
    search_aria: "搜尋頭條",
    search_placeholder: "搜尋頭條…",
    refresh: "重新整理",
    theme_light: "淺色",
    theme_dark: "深色",
    theme_toggle: "切換主題",
    language_name: "語言",
    geo_title: "揀選地區",
    geo_subtitle: "按地區、國家或組織。",
    map_collapse: "收埋地圖",
    map_expand: "展開地圖",
    all_regions: "所有地區",
    groups_title: "國際組織",
    legend_countries: "國家",
    legend_hover: "停駐",
    legend_selected: "已選",
    active_filters: "目前篩選：",
    none: "冇",
    country: "相關國家",
    outlet_country: "媒體所在國",
    topic: "主題",
    sector: "行業",
    religion: "宗教",
    outlet: "媒體",
    language: "語言",
    lean: "政治取向",
    sort: "排序",
    any: "全部",
    sort_new: "最新",
    sort_old: "最舊",
    sort_outlet: "媒體 A–Z",
    headlines: "頭條",
    prev: "← 較新",
    next: "較舊 →",
    shown_suffix: "條",
    page: "第",
    loading: "載入緊…",
    just_now: "啱啱",
    min_ago: "分鐘前",
    h_ago: "個鐘前",
    d_ago: "日前",
    latest_unknown: "—",
    stats_template: "{count} 條 · 最新 {latest}",
    filter_label_group: "組織",
    filter_label_country: "相關國家",
    filter_label_outlet_country: "媒體所在國",
    filter_label_region: "地區",
    filter_label_q: "關鍵字",
    msel_any: "全部",
    msel_search: "搜尋…",
    msel_select_all: "全選",
    msel_clear: "清除",
    msel_no_results: "冇結果",
    msel_selected: "揀咗 {n} 個",
    no_results_title: "無匹配嘅頭條。",
    no_results_body: "試吓清除篩選或者撳重新整理。",
    region_AMER: "美洲",
    region_EUR:  "歐洲",
    region_MENA: "中東同北非",
    region_SSA:  "撒哈拉以南非洲",
    region_APAC: "亞太",
    region_SCA:  "南亞同中亞",
    region_OCEANIA: "大洋洲",
  },
  ja: {
    locale_name: "日本語",
    brand: "世界ヘッドライン",
    tagline: "世界のニュースを一画面に",
    search_aria: "ヘッドラインを検索",
    search_placeholder: "ヘッドラインを検索…",
    refresh: "更新",
    theme_light: "ライト",
    theme_dark: "ダーク",
    theme_toggle: "テーマ切替",
    language_name: "言語",
    geo_title: "地域を選ぶ",
    geo_subtitle: "地域・国・組織をクリック。",
    map_collapse: "地図を閉じる",
    map_expand: "地図を開く",
    all_regions: "すべての地域",
    groups_title: "国際組織",
    legend_countries: "国",
    legend_hover: "ホバー",
    legend_selected: "選択中",
    active_filters: "適用中のフィルター:",
    none: "なし",
    country: "関連国",
    outlet_country: "メディアの本拠地",
    topic: "トピック",
    sector: "分野",
    religion: "宗教",
    outlet: "メディア",
    language: "言語",
    lean: "政治的傾向",
    sort: "並び替え",
    any: "すべて",
    sort_new: "新しい順",
    sort_old: "古い順",
    sort_outlet: "メディア A–Z",
    headlines: "ヘッドライン",
    prev: "← 新しい",
    next: "古い →",
    shown_suffix: "件",
    page: "ページ",
    loading: "読み込み中…",
    just_now: "今",
    min_ago: "分前",
    h_ago: "時間前",
    d_ago: "日前",
    latest_unknown: "—",
    stats_template: "{count} 件 · 最新 {latest}",
    filter_label_group: "組織",
    filter_label_country: "関連国",
    filter_label_outlet_country: "メディアの本拠地",
    filter_label_region: "地域",
    filter_label_q: "検索語",
    msel_any: "すべて",
    msel_search: "検索…",
    msel_select_all: "すべて選択",
    msel_clear: "クリア",
    msel_no_results: "一致なし",
    msel_selected: "{n} 件選択中",
    no_results_title: "一致する記事がありません。",
    no_results_body: "フィルターを解除するか、更新してください。",
    region_AMER: "南北アメリカ",
    region_EUR:  "ヨーロッパ",
    region_MENA: "中東・北アフリカ",
    region_SSA:  "サブサハラアフリカ",
    region_APAC: "アジア太平洋",
    region_SCA:  "南・中央アジア",
    region_OCEANIA: "オセアニア",
  },
};

const LOCALE_ORDER = ["en", "ko", "zh", "yue", "ja"];
const REGION_ORDER = ["AMER", "EUR", "MENA", "SSA", "APAC", "SCA", "OCEANIA"];

function t(key) {
  return (I18N[state.locale] && I18N[state.locale][key]) || I18N.en[key] || key;
}
function tRegion(code) {
  return t("region_" + code) || code;
}

/* -------------------------------------------------------------------------
 * Constants + state
 * -----------------------------------------------------------------------*/

const API = "/api";
const PAGE_SIZE = 50;

/* Each entry: [state key, DOM element id]. Every one is array-valued. */
const MSEL_FILTERS = [
  ["country",        "f-country"],
  ["outlet_country", "f-outlet-country"],
  ["topic",          "f-topic"],
  ["sector",         "f-sector"],
  ["religion",       "f-religion"],
  ["outlet",         "f-outlet"],
  ["language",       "f-language"],
  ["political_lean", "f-lean"],
];

const state = {
  page: 0,
  filters: {
    country: [], outlet_country: [], region: "",
    outlet: [], language: [], topic: [], sector: [], religion: [],
    political_lean: [], q: "",
  },
  group: "",
  sort: { sort: "published_at", order: "desc" },
  theme: "light",
  locale: "en",
  mapCollapsed: false,
  outlets: [],
  groups: [],
  // Each msel widget's current {options, selected, labels, optionLabel?} —
  // keyed by state key ("country", "topic", ...). Populated by loadFilters.
  msels: {},
};

let map = null;

const $ = (id) => document.getElementById(id);

/* -------------------------------------------------------------------------
 * Bootstrap
 * -----------------------------------------------------------------------*/

async function init() {
  hydratePrefs();
  populateLocaleSelector();
  applyI18n();
  applyThemeToButton();
  bindEvents();

  await Promise.all([loadFilters(), loadGroups()]);
  try {
    map = await createWorldMap($("map"), { onSelect: onMapSelect });
  } catch (err) {
    console.error("Map init failed:", err);
    $("map").innerHTML =
      `<div class="empty"><div class="empty__title">Map unavailable</div>${escapeHtml(err.message)}</div>`;
  }
  renderRegionChips();
  renderGroupChips();
  renderActiveFilters();
  await refreshStats();
  await loadHeadlines();
}

function hydratePrefs() {
  try {
    const savedTheme = localStorage.getItem("wh.theme");
    if (savedTheme === "dark" || savedTheme === "light") state.theme = savedTheme;
    const savedLocale = localStorage.getItem("wh.locale");
    if (savedLocale && I18N[savedLocale]) state.locale = savedLocale;
  } catch { /* ignore */ }
  document.documentElement.setAttribute("data-theme", state.theme);
  document.documentElement.setAttribute("lang", state.locale);
}

function populateLocaleSelector() {
  const sel = $("f-locale");
  sel.innerHTML = "";
  for (const code of LOCALE_ORDER) {
    const opt = document.createElement("option");
    opt.value = code;
    opt.textContent = I18N[code].locale_name;
    sel.appendChild(opt);
  }
  sel.value = state.locale;
}

/* Walk the DOM and apply translations to anything with data-i18n* attributes. */
function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    el.textContent = t(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.setAttribute("placeholder", t(el.getAttribute("data-i18n-placeholder")));
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
    el.setAttribute("aria-label", t(el.getAttribute("data-i18n-aria")));
  });
  $("search").setAttribute("placeholder", t("search_placeholder"));
  $("search").setAttribute("aria-label", t("search_aria"));
  $("theme-toggle").setAttribute("aria-label", t("theme_toggle"));
  $("f-locale").setAttribute("aria-label", t("language_name"));
  $("map-toggle").setAttribute("aria-label",
    state.mapCollapsed ? t("map_expand") : t("map_collapse"));
  $("map-toggle-label").textContent =
    state.mapCollapsed ? t("map_expand") : t("map_collapse");
  // Re-render every msel widget so placeholder + action labels pick up the
  // new locale.
  for (const [key] of MSEL_FILTERS) {
    const m = state.msels[key];
    if (m) mselRender(key);
  }
}

/* -------------------------------------------------------------------------
 * Multi-select widget
 *
 * Stateless-ish: each widget's DOM is (re)built by mselRender; its state is
 * owned by `state.msels[key] = { options, selected, optionLabel? }`.
 * `options` is a string[] of values; `selected` is a Set<string>.
 * `optionLabel(value)` optionally maps a value to a display label
 * (used to show "BBC News" instead of "bbc").
 * -----------------------------------------------------------------------*/

function mselInit(key, elId, options, { optionLabel, initialSelected } = {}) {
  state.msels[key] = {
    elId,
    options: options.slice(),
    optionLabel: optionLabel || null,
    selected: new Set(initialSelected || state.filters[key] || []),
    search: "",
    open: false,
  };
  state.filters[key] = Array.from(state.msels[key].selected);
  mselRender(key);
}

function mselRender(key) {
  const m = state.msels[key];
  if (!m) return;
  const root = $(m.elId);
  if (!root) return;

  const labelFor = (v) => (m.optionLabel ? m.optionLabel(v) : v);
  const selectedCount = m.selected.size;

  root.classList.toggle("is-open", !!m.open);
  root.innerHTML = "";

  // Summary button
  const summary = document.createElement("button");
  summary.type = "button";
  summary.className = "msel__summary";
  summary.setAttribute("aria-haspopup", "listbox");
  summary.setAttribute("aria-expanded", m.open ? "true" : "false");

  const summaryText = document.createElement("span");
  summaryText.className = "msel__summary-text";
  if (selectedCount === 0) {
    summaryText.classList.add("msel__summary-text--placeholder");
    summaryText.textContent = t("msel_any");
  } else if (selectedCount <= 2) {
    summaryText.textContent = Array.from(m.selected).map(labelFor).join(", ");
  } else {
    summaryText.textContent = t("msel_selected").replace("{n}", selectedCount);
  }
  summary.appendChild(summaryText);
  if (selectedCount > 0) {
    const badge = document.createElement("span");
    badge.className = "msel__badge";
    badge.textContent = String(selectedCount);
    summary.appendChild(badge);
  }

  summary.addEventListener("click", (ev) => {
    ev.stopPropagation();
    mselToggleOpen(key, !m.open);
  });
  root.appendChild(summary);

  // Panel (only meaningful content when open, but keep mounted so
  // keyboard navigation works).
  const panel = document.createElement("div");
  panel.className = "msel__panel";
  panel.setAttribute("role", "listbox");
  panel.setAttribute("aria-multiselectable", "true");
  panel.addEventListener("click", (ev) => ev.stopPropagation());

  const search = document.createElement("input");
  search.type = "search";
  search.className = "msel__search";
  search.placeholder = t("msel_search");
  search.value = m.search;
  search.addEventListener("input", () => {
    m.search = search.value;
    mselRenderList(key, list);
  });
  panel.appendChild(search);

  const actions = document.createElement("div");
  actions.className = "msel__actions";

  const selectAll = document.createElement("button");
  selectAll.type = "button";
  selectAll.className = "msel__action";
  selectAll.textContent = t("msel_select_all");
  selectAll.addEventListener("click", () => {
    for (const v of mselVisibleOptions(m)) m.selected.add(v);
    commit();
  });
  actions.appendChild(selectAll);

  const clear = document.createElement("button");
  clear.type = "button";
  clear.className = "msel__action";
  clear.textContent = t("msel_clear");
  clear.disabled = selectedCount === 0;
  clear.addEventListener("click", () => {
    m.selected.clear();
    commit();
  });
  actions.appendChild(clear);

  panel.appendChild(actions);

  const list = document.createElement("div");
  list.className = "msel__list";
  panel.appendChild(list);

  root.appendChild(panel);

  mselRenderList(key, list);

  function commit() {
    state.filters[key] = Array.from(m.selected);
    state.page = 0;
    mselRender(key);          // refresh summary + badge
    renderActiveFilters();
    loadHeadlines();
  }
}

function mselVisibleOptions(m) {
  const q = m.search.trim().toLowerCase();
  const labelFor = (v) => (m.optionLabel ? m.optionLabel(v) : v);
  if (!q) return m.options;
  return m.options.filter((v) => labelFor(v).toLowerCase().includes(q));
}

function mselRenderList(key, listEl) {
  const m = state.msels[key];
  const labelFor = (v) => (m.optionLabel ? m.optionLabel(v) : v);
  const visible = mselVisibleOptions(m);
  listEl.innerHTML = "";
  if (!visible.length) {
    const empty = document.createElement("div");
    empty.className = "msel__empty";
    empty.textContent = t("msel_no_results");
    listEl.appendChild(empty);
    return;
  }
  for (const value of visible) {
    const row = document.createElement("label");
    row.className = "msel__option";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = m.selected.has(value);
    cb.addEventListener("change", () => {
      if (cb.checked) m.selected.add(value);
      else            m.selected.delete(value);
      state.filters[key] = Array.from(m.selected);
      state.page = 0;
      mselRender(key);
      renderActiveFilters();
      loadHeadlines();
    });
    const span = document.createElement("span");
    span.className = "msel__option-label";
    span.textContent = labelFor(value);
    row.appendChild(cb);
    row.appendChild(span);
    listEl.appendChild(row);
  }
}

function mselToggleOpen(key, open) {
  const m = state.msels[key];
  if (!m) return;
  // Close every other msel first so only one is open at a time.
  if (open) {
    for (const other of Object.keys(state.msels)) {
      if (other !== key) state.msels[other].open = false;
    }
    for (const otherKey of Object.keys(state.msels)) {
      if (otherKey !== key) mselRender(otherKey);
    }
  }
  m.open = open;
  mselRender(key);
}

function mselCloseAll() {
  let changed = false;
  for (const key of Object.keys(state.msels)) {
    if (state.msels[key].open) {
      state.msels[key].open = false;
      mselRender(key);
      changed = true;
    }
  }
  return changed;
}

/* Externally update selection (e.g. when the map selects a country or a
   group chip is clicked). Skips the loadHeadlines call — caller decides. */
function mselSetSelection(key, values) {
  const m = state.msels[key];
  if (!m) { state.filters[key] = values.slice(); return; }
  m.selected = new Set(values);
  state.filters[key] = Array.from(m.selected);
  mselRender(key);
}

/* -------------------------------------------------------------------------
 * Events
 * -----------------------------------------------------------------------*/

function bindEvents() {
  $("search").addEventListener("input", debounce(() => {
    state.filters.q = $("search").value.trim();
    state.page = 0;
    renderActiveFilters();
    loadHeadlines();
  }, 250));

  $("f-sort").addEventListener("change", () => {
    const [sort, order] = $("f-sort").value.split("|");
    state.sort = { sort, order };
    state.page = 0;
    loadHeadlines();
  });

  $("refresh-btn").addEventListener("click", onRefresh);
  $("prev").addEventListener("click", () => { if (state.page > 0) { state.page--; loadHeadlines(); } });
  $("next").addEventListener("click", () => { state.page++; loadHeadlines(); });

  $("theme-toggle").addEventListener("click", toggleTheme);
  $("f-locale").addEventListener("change", () => {
    state.locale = $("f-locale").value;
    try { localStorage.setItem("wh.locale", state.locale); } catch {}
    document.documentElement.setAttribute("lang", state.locale);
    applyI18n();
    applyThemeToButton();
    renderRegionChips();
    renderGroupChips();
    renderActiveFilters();
    refreshStats();
    loadHeadlines();
  });

  $("map-toggle").addEventListener("click", () => {
    state.mapCollapsed = !state.mapCollapsed;
    $("geo-panel").classList.toggle("is-collapsed", state.mapCollapsed);
    $("map-toggle").setAttribute("aria-expanded", state.mapCollapsed ? "false" : "true");
    applyI18n();
  });

  // Close any open msel on outside click or Escape.
  document.addEventListener("click", () => { mselCloseAll(); });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") mselCloseAll();
  });
}

/* -------------------------------------------------------------------------
 * Theme
 * -----------------------------------------------------------------------*/

function toggleTheme() {
  state.theme = state.theme === "dark" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", state.theme);
  try { localStorage.setItem("wh.theme", state.theme); } catch {}
  applyThemeToButton();
}
function applyThemeToButton() {
  const nextIsDark = state.theme === "light";
  const svg = $("theme-icon");
  if (nextIsDark) {
    svg.innerHTML =
      '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>';
    $("theme-label").textContent = t("theme_dark");
  } else {
    svg.innerHTML =
      '<circle cx="12" cy="12" r="4"/>' +
      '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>';
    $("theme-label").textContent = t("theme_light");
  }
}

/* -------------------------------------------------------------------------
 * Map integration
 * -----------------------------------------------------------------------*/

function onMapSelect({ country, region }) {
  state.group = "";
  // Clicking a country on the map means "show me articles mentioning this
  // country" — write into the `country` (mentioned) dimension.
  if (country) {
    mselSetSelection("country", [country]);
    if (!state.filters.region) state.filters.region = region || "";
  } else {
    mselSetSelection("country", []);
  }
  state.page = 0;
  renderRegionChips();
  renderGroupChips();
  renderActiveFilters();
  loadHeadlines();
}

/* -------------------------------------------------------------------------
 * Region chips
 * -----------------------------------------------------------------------*/

function renderRegionChips() {
  const row = $("region-chips");
  row.innerHTML = "";

  const mkChip = (label, { onClick, active, title }) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip" + (active ? " chip--active" : "");
    b.textContent = label;
    b.setAttribute("aria-pressed", active ? "true" : "false");
    if (title) b.title = title;
    b.addEventListener("click", onClick);
    return b;
  };

  const noFilters = !state.filters.region
    && !state.filters.country.length
    && !state.group;

  row.appendChild(mkChip(t("all_regions"), {
    active: noFilters,
    onClick: () => {
      state.filters.region = "";
      mselSetSelection("country", []);
      state.group = "";
      map?.clear();
      state.page = 0;
      renderRegionChips();
      renderGroupChips();
      renderActiveFilters();
      loadHeadlines();
    },
  }));

  for (const region of REGION_ORDER) {
    row.appendChild(mkChip(tRegion(region), {
      active: state.filters.region === region && !state.group,
      onClick: () => {
        state.filters.region = state.filters.region === region ? "" : region;
        state.group = "";
        mselSetSelection("country", []);
        state.page = 0;
        renderRegionChips();
        renderGroupChips();
        renderActiveFilters();
        loadHeadlines();
      },
    }));
  }
}

/* -------------------------------------------------------------------------
 * Group (affiliation) chips
 * -----------------------------------------------------------------------*/

function renderGroupChips() {
  const row = $("group-chips");
  row.innerHTML = "";
  const label = document.createElement("span");
  label.className = "chip-row__label";
  label.textContent = t("groups_title");
  row.appendChild(label);

  for (const g of state.groups) {
    const b = document.createElement("button");
    b.type = "button";
    const active = state.group === g.id;
    b.className = "chip chip--group" + (active ? " chip--active" : "");
    b.textContent = g.id;
    b.title = g.label + "\n" + g.countries.join(", ");
    b.setAttribute("aria-pressed", active ? "true" : "false");
    b.addEventListener("click", () => onGroupClick(g));
    row.appendChild(b);
  }
}

function onGroupClick(g) {
  if (state.group === g.id) {
    state.group = "";
    mselSetSelection("country", []);
  } else {
    state.group = g.id;
    mselSetSelection("country", g.countries.slice());
    state.filters.region = "";
    map?.clear();
  }
  state.page = 0;
  renderRegionChips();
  renderGroupChips();
  renderActiveFilters();
  loadHeadlines();
}

/* -------------------------------------------------------------------------
 * Active-filters pill bar
 * -----------------------------------------------------------------------*/

function renderActiveFilters() {
  const wrap = $("active-filters");
  wrap.innerHTML = "";
  const lab = document.createElement("span");
  lab.className = "active-filters__label";
  lab.textContent = t("active_filters");
  wrap.appendChild(lab);

  const pills = [];

  if (state.group) {
    pills.push({
      key: "group",
      label: `${t("filter_label_group")}: ${state.group}`,
      clear: () => {
        state.group = "";
        mselSetSelection("country", []);
      },
    });
  }

  if (state.filters.region) {
    pills.push({
      key: "region",
      label: `${t("filter_label_region")}: ${tRegion(state.filters.region)}`,
      clear: () => { state.filters.region = ""; },
    });
  }

  // Per-dimension pill for each multi-select
  const labels = {
    country:        "country",
    outlet_country: "outlet_country",
    topic:          "topic",
    sector:         "sector",
    religion:       "religion",
    outlet:         "outlet",
    language:       "language",
    political_lean: "lean",
  };
  for (const [selKey] of MSEL_FILTERS) {
    const values = state.filters[selKey] || [];
    if (!values.length) continue;
    // For outlet (which uses ids), fall back to the outlet's display name.
    const m = state.msels[selKey];
    const labelFor = m && m.optionLabel ? m.optionLabel : (v) => v;
    const shown = values.length <= 2
      ? values.map(labelFor).join(", ")
      : `${labelFor(values[0])} (+${values.length - 1})`;
    pills.push({
      key: selKey,
      label: `${t(labels[selKey])}: ${shown}`,
      clear: () => {
        mselSetSelection(selKey, []);
        if (selKey === "country") { state.group = ""; map?.clear(); }
      },
    });
  }

  if (state.filters.q) {
    pills.push({
      key: "q",
      label: `${t("filter_label_q")}: ${state.filters.q}`,
      clear: () => { state.filters.q = ""; $("search").value = ""; },
    });
  }

  if (!pills.length) {
    const empty = document.createElement("span");
    empty.textContent = t("none");
    empty.style.color = "var(--ink-dim)";
    wrap.appendChild(empty);
    return;
  }

  for (const p of pills) {
    const pill = document.createElement("span");
    pill.className = "pill";
    const textNode = document.createElement("span");
    textNode.textContent = p.label;
    pill.appendChild(textNode);
    const x = document.createElement("button");
    x.type = "button";
    x.className = "pill__x";
    x.setAttribute("aria-label", `Remove ${p.label}`);
    x.textContent = "×";
    x.addEventListener("click", () => {
      p.clear();
      state.page = 0;
      renderRegionChips();
      renderGroupChips();
      renderActiveFilters();
      loadHeadlines();
    });
    pill.appendChild(x);
    wrap.appendChild(pill);
  }
}

/* -------------------------------------------------------------------------
 * Filters + groups load
 * -----------------------------------------------------------------------*/

async function loadFilters() {
  const data = await fetchJSON(`${API}/filters`);
  state.outlets = data.outlets || [];

  // Multi-select setups. `optionLabel` only needed when value ≠ display.
  mselInit("country",        "f-country",        data.countries || []);
  mselInit("outlet_country", "f-outlet-country", data.outlet_countries || []);
  mselInit("topic",          "f-topic",          data.topics || []);
  mselInit("sector",         "f-sector",         data.sectors || []);
  mselInit("religion",       "f-religion",       data.religions || []);
  mselInit("language",       "f-language",       (data.languages || []));
  mselInit("political_lean", "f-lean",           data.political_leans || []);
  mselInit("outlet",         "f-outlet",         (data.outlets || []).map((o) => o.id), {
    optionLabel: (id) => {
      const meta = state.outlets.find((o) => o.id === id);
      return meta ? meta.name : id;
    },
  });
}

async function loadGroups() {
  try {
    const data = await fetchJSON(`${API}/groups`);
    state.groups = data.groups || [];
  } catch (err) {
    console.error("Groups load failed:", err);
    state.groups = [];
  }
}

function outletMeta(id) {
  return state.outlets.find((o) => o.id === id);
}

/* -------------------------------------------------------------------------
 * Data load + render
 * -----------------------------------------------------------------------*/

async function loadHeadlines() {
  const params = new URLSearchParams();

  // Every array-valued filter serialises to CSV.
  const arrayKeys = ["country", "outlet_country", "outlet", "language",
                     "topic", "sector", "religion", "political_lean"];
  for (const k of arrayKeys) {
    const arr = state.filters[k] || [];
    if (arr.length) params.set(k, arr.join(","));
  }
  if (state.filters.region) params.set("region", state.filters.region);
  if (state.filters.q)      params.set("q", state.filters.q);

  params.set("sort", state.sort.sort);
  params.set("order", state.sort.order);
  params.set("limit", PAGE_SIZE);
  params.set("offset", state.page * PAGE_SIZE);

  renderLoading();
  try {
    const data = await fetchJSON(`${API}/headlines?${params}`);
    renderHeadlines(data.results);
    $("page-indicator").textContent = `${t("page")} ${state.page + 1}`;
    $("prev").disabled = state.page === 0;
    $("next").disabled = data.results.length < PAGE_SIZE;
    $("results-count").textContent = data.results.length
      ? `${data.results.length} ${t("shown_suffix")}`
      : "";
  } catch (err) {
    console.error(err);
    $("headlines").innerHTML =
      `<li class="empty"><div class="empty__title">${escapeHtml(t("no_results_title"))}</div>` +
      escapeHtml(err.message) + "</li>";
  }
}

function renderLoading() {
  $("headlines").innerHTML = `<li class="loading">${escapeHtml(t("loading"))}</li>`;
}

function renderHeadlines(items) {
  const list = $("headlines");
  list.innerHTML = "";
  if (!items.length) {
    list.innerHTML =
      `<li class="empty"><div class="empty__title">${escapeHtml(t("no_results_title"))}</div>` +
      `${escapeHtml(t("no_results_body"))}</li>`;
    return;
  }
  const frag = document.createDocumentFragment();
  for (const it of items) frag.appendChild(renderArticle(it));
  list.appendChild(frag);
}

function renderArticle(it) {
  const li = document.createElement("li");
  li.className = "article";

  const meta = outletMeta(it.outlet_id);

  const left = document.createElement("div");
  left.className = "article__meta-col";

  const outletRow = document.createElement("div");
  outletRow.className = "article__outlet";
  const displayName = it.outlet_name || (meta && meta.name) || "";
  outletRow.title = displayName;
  outletRow.appendChild(buildLogoTile(displayName, meta?.domain));
  left.appendChild(outletRow);

  if (it.feed_category) {
    const section = document.createElement("div");
    section.className = "article__section";
    section.textContent = it.feed_category;
    left.appendChild(section);
  }

  const time = document.createElement("div");
  time.className = "article__time";
  time.textContent = formatDate(it.published_at || it.fetched_at);
  left.appendChild(time);

  const origin = it.outlet_country || it.country;
  if (origin) {
    const country = document.createElement("div");
    country.className = "article__time";
    country.textContent = it.region && it.region !== origin
      ? `${origin} · ${tRegion(it.region)}`
      : origin;
    left.appendChild(country);
  }

  const body = document.createElement("div");

  const h = document.createElement("h3");
  h.className = "article__title";
  const a = document.createElement("a");
  a.href = it.url;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  a.innerHTML = highlightMatch(it.title || "", state.filters.q);
  h.appendChild(a);
  body.appendChild(h);

  if (it.summary) {
    const sum = document.createElement("p");
    sum.className = "article__summary";
    sum.innerHTML = highlightMatch(it.summary, state.filters.q);
    body.appendChild(sum);
  }

  const tags = document.createElement("div");
  tags.className = "article__tags";
  if (it.topic)    tags.appendChild(makeTag(it.topic, "topic"));
  if (it.sector)   tags.appendChild(makeTag(it.sector, "sector"));
  if (it.religion) tags.appendChild(makeTag(it.religion, "religion"));
  if (it.political_lean) tags.appendChild(makeTag(it.political_lean, "lean"));
  if (tags.children.length) body.appendChild(tags);

  li.appendChild(left);
  li.appendChild(body);
  return li;
}

/* Outlet logo + name caption. The logo image keeps its native aspect ratio
 * (cap: 120×40); the outlet name sits below in a compact caption. */
function buildLogoTile(outletName, domain) {
  const tile = document.createElement("div");
  tile.className = "outlet-logo-tile";

  const box = document.createElement("div");
  box.className = "outlet-logo-tile__logo";

  const fallback = () => {
    box.innerHTML = "";
    const ini = document.createElement("span");
    ini.className = "outlet-initials";
    ini.textContent = initialsFor(outletName);
    box.appendChild(ini);
  };

  if (domain) {
    const img = document.createElement("img");
    img.alt = outletName;
    img.loading = "lazy";
    img.decoding = "async";
    img.src = `https://www.google.com/s2/favicons?domain=${encodeURIComponent(domain)}&sz=64`;
    img.addEventListener("error", fallback, { once: true });
    box.appendChild(img);
  } else {
    fallback();
  }

  const caption = document.createElement("span");
  caption.className = "outlet-logo-tile__name";
  caption.textContent = outletName || "";

  tile.appendChild(box);
  tile.appendChild(caption);
  return tile;
}

function initialsFor(name) {
  if (!name) return "—";
  const parts = name.replace(/[^A-Za-z\s\u00C0-\u024F\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]+/g, " ")
                    .split(/\s+/).filter(Boolean);
  const letters = parts.slice(0, 3).map((p) => p[0]).join("");
  return (letters || name.slice(0, 3)).toUpperCase();
}

function makeTag(text, variant) {
  const s = document.createElement("span");
  s.className = `tag tag--${variant}`;
  s.textContent = text;
  return s;
}

function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (isNaN(d)) return iso;
  const now = new Date();
  const diffMin = Math.round((now - d) / 60000);
  if (diffMin < 1) return t("just_now");
  if (diffMin < 60) return `${diffMin} ${t("min_ago")}`;
  const diffHour = Math.round(diffMin / 60);
  if (diffHour < 24) return `${diffHour} ${t("h_ago")}`;
  const diffDay = Math.round(diffHour / 24);
  if (diffDay < 14) return `${diffDay} ${t("d_ago")}`;
  const loc = state.locale === "en" ? "en-GB" : state.locale.replace("_", "-");
  try {
    return d.toLocaleDateString(loc, { year: "numeric", month: "short", day: "numeric" });
  } catch {
    return d.toLocaleDateString("en-GB", { year: "numeric", month: "short", day: "numeric" });
  }
}

/* -------------------------------------------------------------------------
 * Search highlight
 * -----------------------------------------------------------------------*/

function highlightMatch(text, q) {
  if (!q) return escapeHtml(text);
  const qLower = q.toLowerCase();
  const lower = text.toLowerCase();
  const out = [];
  let i = 0;
  while (i < text.length) {
    const found = lower.indexOf(qLower, i);
    if (found === -1) {
      out.push(escapeHtml(text.slice(i)));
      break;
    }
    if (found > i) out.push(escapeHtml(text.slice(i, found)));
    out.push(`<mark>${escapeHtml(text.slice(found, found + q.length))}</mark>`);
    i = found + q.length;
  }
  return out.join("");
}

/* -------------------------------------------------------------------------
 * Stats + refresh
 * -----------------------------------------------------------------------*/

async function onRefresh() {
  const btn = $("refresh-btn");
  btn.disabled = true;
  const original = btn.textContent;
  btn.textContent = t("loading");
  try {
    await fetchJSON(`${API}/refresh`, { method: "POST" });
    await refreshStats();
    await loadFilters();
    await loadHeadlines();
  } catch (err) {
    alert(`Refresh failed: ${err.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = original;
  }
}

async function refreshStats() {
  try {
    const s = await fetchJSON(`${API}/stats`);
    const latest = s.latest ? formatDate(s.latest) : t("latest_unknown");
    const total = s.total_headlines ?? 0;
    $("stats").textContent = t("stats_template")
      .replace("{count}", total.toLocaleString())
      .replace("{latest}", latest);
  } catch {
    $("stats").textContent = "";
  }
}

/* -------------------------------------------------------------------------
 * Plumbing
 * -----------------------------------------------------------------------*/

async function fetchJSON(url, opts = {}) {
  const res = await fetch(url, opts);
  if (!res.ok) {
    let detail = "";
    try { detail = (await res.json()).detail || ""; } catch { /* ignore */ }
    throw new Error(`${res.status} ${res.statusText}${detail ? ": " + detail : ""}`);
  }
  return res.json();
}

function debounce(fn, ms) {
  let t;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), ms);
  };
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

/* -------------------------------------------------------------------------
 * Go
 * -----------------------------------------------------------------------*/

init().catch((err) => {
  console.error(err);
  const el = $("results-count");
  if (el) el.textContent = `Startup error: ${err.message}`;
});
