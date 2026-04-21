/* World map component.
 *
 * Renders the world-atlas TopoJSON as an SVG. Emits `map:select` events
 * when a country is clicked. Listens for state changes via `setSelected`.
 *
 * Interaction model:
 *   • default state: muted slate fill
 *   • hover:          high-saturation warm yellow (`--map-hover`)
 *   • selected:       accent red (`--map-selected`)
 *   • click on selected country: deselects
 *
 * The module attaches exactly one map instance to the supplied container.
 * It is framework-free and depends only on global `d3` and `topojson`.
 */

const DATA_URL = "/data/countries-110m.json";
const META_URL = "/data/countries-meta.json";

export async function createWorldMap(container, { onSelect }) {
  const [topology, meta] = await Promise.all([
    fetch(DATA_URL).then((r) => r.json()),
    fetch(META_URL).then((r) => r.json()),
  ]);

  // Natural Earth projection is more visually balanced than Mercator for a
  // world overview, and gives every continent a fair share of pixels.
  const width = 1100;
  const height = 560;
  const projection = d3.geoNaturalEarth1()
    .scale(205)
    .translate([width / 2, height / 2])
    .precision(0.1);
  const path = d3.geoPath(projection);

  const countries = topojson.feature(topology, topology.objects.countries);
  const graticule = d3.geoGraticule10();

  const svg = d3.select(container)
    .append("svg")
    .attr("viewBox", `0 0 ${width} ${height}`)
    .attr("role", "application")
    .attr("aria-label", "Interactive world map for filtering headlines by country");

  // Sphere + graticule for depth
  svg.append("path").attr("class", "sphere").attr("d", path({ type: "Sphere" }));
  svg.append("path").attr("class", "graticule").attr("d", path(graticule));

  // One <path> per country
  const countryLayer = svg.append("g").attr("class", "country-layer");
  const pathSel = countryLayer.selectAll("path")
    .data(countries.features)
    .join("path")
    .attr("class", "country")
    .attr("d", path)
    .attr("tabindex", 0)
    .attr("role", "button")
    .attr("aria-label", (d) => labelFor(d, meta))
    .attr("data-id", (d) => d.id);

  // Tooltip (single DOM node reused)
  const tip = document.createElement("div");
  tip.className = "map-tooltip";
  container.appendChild(tip);

  const state = { selectedId: null };

  function labelFor(d, meta) {
    const entry = meta.countries[d.id];
    if (!entry) return d.properties?.name || "Unknown";
    return entry.region ? `${entry.db_name} · ${entry.region}` : entry.db_name;
  }

  function emit(id) {
    const entry = id ? meta.countries[id] : null;
    onSelect?.({
      id,
      country: entry?.db_name ?? null,
      region: entry?.region ?? null,
    });
  }

  pathSel
    .on("mousemove", function (event, d) {
      const rect = container.getBoundingClientRect();
      tip.textContent = labelFor(d, meta);
      tip.style.left = `${event.clientX - rect.left}px`;
      tip.style.top = `${event.clientY - rect.top}px`;
      tip.classList.add("visible");
    })
    .on("mouseleave", function () {
      tip.classList.remove("visible");
    })
    .on("click", function (event, d) {
      const same = state.selectedId === d.id;
      state.selectedId = same ? null : d.id;
      applySelection();
      emit(state.selectedId);
    })
    .on("keydown", function (event, d) {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        const same = state.selectedId === d.id;
        state.selectedId = same ? null : d.id;
        applySelection();
        emit(state.selectedId);
      }
    });

  function applySelection() {
    pathSel.classed("selected", (d) => d.id === state.selectedId);
  }

  // Public API

  return {
    /** Select a country by its display name from the DB (e.g. "United Kingdom"). */
    selectByName(name) {
      if (!name) {
        state.selectedId = null;
        applySelection();
        return;
      }
      for (const [id, entry] of Object.entries(meta.countries)) {
        if (entry.db_name === name || entry.name === name) {
          state.selectedId = id;
          applySelection();
          return;
        }
      }
      state.selectedId = null;
      applySelection();
    },

    /** Clear selection without emitting an event. */
    clear() {
      state.selectedId = null;
      applySelection();
    },

    /** Returns the backend region code ("NA", "EU", ...) for a country id. */
    regionFor(id) {
      return meta.countries[id]?.region ?? null;
    },

    /** The raw meta object (useful for tests). */
    meta,
  };
}
