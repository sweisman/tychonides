"use strict";

(() => {
  const el = id => document.getElementById(id);
  const manifestUrl = new URL("search-data/manifest.json", location.href).href;
  const fmt = n => n.toLocaleString("en-US");
  let manifest, sources, worker, pages = [], pageIndex = 0, hasMore = false, current;
  let marsViews;

  function node(tag, text, parent) {
    const item = document.createElement(tag);
    if (text != null) item.textContent = text;
    if (parent) parent.append(item);
    return item;
  }

  function anchor(parent, text, href) {
    const a = node("a", text, parent);
    a.href = href;
    return a;
  }

  function destinations(row) {
    const p = new URLSearchParams({source: row.source_id, id: row.id});
    return "?" + p.toString();
  }

  function sourceLink(parent, text, url) {
    if (!url) return;
    try {
      const target = new URL(url);
      if (["https:", "http:"].includes(target.protocol)) anchor(parent, text, target.href);
    } catch {
      // Some native locators identify a printed entry without naming a web address.
    }
  }

  function fieldList(parent, items) {
    const list = node("dl", null, parent);
    for (const [label, value] of items) {
      if (value == null || value === "") continue;
      node("dt", label, list);
      node("dd", value, list);
    }
  }

  function label(value) {
    return value.replaceAll("_", " ");
  }

  async function marsLink(row, parent) {
    if (!/^tycho-oo-(10|11|12|13)$/.test(row.source_id)) return;
    if (!marsViews) {
      marsViews = fetch("../../docs/figures/mars-explorer.json")
        .then(response => {
          if (!response.ok) throw new Error();
          return response.json();
        })
        .then(data => {
          const byId = new Map();
          for (const [campaign, rows] of Object.entries(data.campaigns)) {
            for (const r of rows.reductions) {
              const target={view:"oppositions",campaign,id:r.id};
              byId.set(r.id,target);
              if (r.repeat_id) byId.set(r.repeat_id,target);
            }
            for (const r of rows.predictions) byId.set(r.id,{view:"oppositions",campaign,model:"printed",id:r.id});
          }
          for (const view of ["distances", "declinations", "longitudes"])
            for (const r of data[view]) byId.set(r.id, {view,id:r.id});
          for (const [night,group] of Object.entries(data.parallax))
            for (const r of group.readings) byId.set(r.id,{view:"parallax",night,id:r.id});
          return byId;
        }).catch(() => new Map());
    }
    const target = (await marsViews).get(row.id);
    if (target) {
      parent.append(" · ");
      const params = new URLSearchParams(target);
      anchor(parent, "See this point in the Mars explorer", "../../docs/mars-explorer.html?" + params);
    }
  }

  function details(parent, row) {
    const source = sources.get(row.source_id);
    fieldList(parent, [
      ["Source", source.title], ["Author or program", source.author], ["Source ID", row.source_id],
      ["Printed page", row.printed_page], ["Source locator", row.locator], ["Source line", row.source_line_number],
      ["Source expression", row.expression], ["Subject", row.subject], ["Reference object", row.reference_object],
      ["Quantity", label(row.quantity)], ["Role", label(row.role)], ["Interpretation", label(row.status)],
      ["Exact magnitude", row.value_exact], ["Signed exact value", row.signed_value_exact], ["Unit", row.unit],
      ["Direction", row.direction], ["Model or table", row.model_name], ["Source date claims", row.source_dates],
      ["Converted magnitude", row.derived_value_exact], ["Signed converted value", row.derived_signed_value_exact],
      ["Converted unit", row.derived_unit], ["Conversion method", row.derived_method],
      ["Derived timestamp", row.derived_timestamp], ["Time scale", row.derived_time_scale],
      ["Record status", row.record_status], ["Qualifications", row.flags], ["Uncertainty", row.uncertainty],
      ["Catalog ID", row.id], ["Source entry ID", row.source_entry_id], ["Group ID", row.event_id]
    ]);
    const links = node("p", null, parent);
    anchor(links, "Link to this record", destinations(row));
    if (row.event_id) {
      links.append(" · ");
      const params = new URLSearchParams({source:row.source_id, q:row.event_id});
      anchor(links, "Other quantities in this group", "?" + params);
    }
    for (const [title, url] of [["Source page",row.source_page_url], ["Source work or dataset",row.source_url]]) {
      if (!url) continue;
      const span = node("span", null);
      sourceLink(span, title, url);
      if (span.childElementCount) links.append(" · ", span);
    }
    marsLink(row, links);
  }

  function showRow(row, expanded) {
    const item = node("details", null, el("results"));
    item.className = "catalog-result";
    const summary = node("summary", null, item);
    node("strong", row.expression || row.id, summary);
    summary.append([row.subject, label(row.quantity), row.reference_object].filter(Boolean).join(" · "));
    const meta = node("span", null, summary);
    meta.className = "catalog-meta";
    meta.textContent = " — " + [sources.get(row.source_id).title,
      row.printed_page && "p. " + row.printed_page, label(row.role)].filter(Boolean).join(" · ");
    const body = node("div", null, item);
    const populate = () => { if (item.open && !body.childElementCount) details(body, row); };
    item.addEventListener("toggle", populate);
    if (expanded) {
      item.open = true;
      populate();
    }
  }

  function status(text) { el("search-status").textContent = text; }

  function showPage() {
    const rows = pages[pageIndex] || [];
    el("results").replaceChildren();
    const start = pages.slice(0,pageIndex).reduce((n,p) => n + p.length, 0);
    rows.forEach(row => showRow(row, Boolean(current.id)));
    const another = hasMore || pageIndex < pages.length - 1;
    const knownTotal = !current.q && !current.id && !current.type && !current.role
      ? (current.source ? sources.get(current.source).count : manifest.total) : null;
    const total = knownTotal ?? (!hasMore ? pages.reduce((n,p) => n + p.length, 0) : null);
    if (rows.length) {
      status("Results " + fmt(start + 1) + "–" + fmt(start + rows.length) +
        (total !== null ? " of " + fmt(total) + "." : ". More matches are available."));
    } else {
      status(current.id ? "This catalog ID was not found in the selected source." :
        "No records matched. Try fewer words or broaden the filters.");
    }
    el("pagination").hidden = !another && pageIndex === 0;
    el("previous").disabled = pageIndex === 0;
    el("next").disabled = !another;
  }

  function stopWorker() {
    if (worker) worker.terminate();
    worker = null;
  }

  function fail(message) {
    stopWorker();
    el("pagination").hidden = true;
    status(message + " Submit the search again to retry.");
  }

  function run(filters) {
    stopWorker();
    current = filters;
    pages = [];
    pageIndex = 0;
    hasMore = false;
    el("results").replaceChildren();
    el("pagination").hidden = true;
    if (!filters) {
      status("Choose a source, enter words, or press Search to browse all records.");
      return;
    }
    status("Searching the catalog…");
    const job = new Worker("../../assets/catalog-search-worker.js");
    worker = job;
    job.onerror = () => {
      if (worker === job) fail("The search could not finish.");
    };
    job.onmessage = ({data}) => {
      if (worker !== job) return;
      if (data.kind === "progress") {
        status("Searching file " + fmt(data.current) + " of " + fmt(data.total) + "…");
        return;
      }
      if (data.kind === "error") { fail(data.message); return; }
      pages.push(data.rows);
      pageIndex = pages.length - 1;
      hasMore = data.more;
      if (!hasMore) stopWorker();
      showPage();
    };
    job.postMessage({kind:"search", manifest, manifestUrl, filters});
  }

  function facet(id, values, selected, prompt) {
    const select = el(id);
    select.replaceChildren(new Option(prompt, ""));
    [...values].sort().forEach(value => select.add(new Option(value ? label(value) : "Unassigned", value || "~")));
    select.value = selected;
    if (select.selectedIndex < 0) select.selectedIndex = 0;
  }

  function setFacets(type, role) {
    const active = el("source").value;
    const chunks = manifest.sources.filter(s => !active || s.id === active).flatMap(s => s.chunks);
    facet("type", new Set(chunks.flatMap(c => c.types)), type, "All types");
    facet("role", new Set(chunks.flatMap(c => c.roles)), role, "All roles");
  }

  function filtersFromForm() {
    const text = el("terms").value.trim();
    const exact = /^(?:assertion-[\w-]+-[0-9a-f]{20}|quantity-[0-9a-f]{32})$/i.test(text);
    return {q:exact ? "" : text, id:exact ? text.toLowerCase() : "",
      source:el("source").value, type:el("type").value, role:el("role").value};
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    el("source").value = params.get("source") || "";
    if (el("source").selectedIndex < 0) {
      stopWorker(); el("results").replaceChildren(); el("pagination").hidden = true;
      el("source").selectedIndex = 0; setFacets("", "");
      status("This source ID is not in the catalog. Choose a source and search again.");
      return;
    }
    el("terms").value = params.get("id") || params.get("q") || "";
    setFacets(params.get("type") || "", params.get("role") || "");
    if (["type","role"].some(key => (params.get(key) || "") !== el(key).value)) {
      stopWorker();
      el("results").replaceChildren();
      el("pagination").hidden = true;
      status("This quantity type or role is unavailable for the selected source. Choose a filter and search again.");
      return;
    }
    const filters = filtersFromForm();
    if (params.has("id")) { filters.id = params.get("id"); filters.q = ""; }
    const active = ["q","id","source","type","role","browse"].some(k => params.has(k));
    run(active ? filters : null);
  }

  async function start() {
    try {
      const response = await fetch(manifestUrl);
      if (!response.ok) throw new Error();
      manifest = await response.json();
      if (manifest.format !== 1 || manifest.fields[0] !== "id") throw new Error();
      sources = new Map(manifest.sources.map(s=>[s.id,s]));
      for (const s of manifest.sources) el("source").add(new Option(s.title + " (" + fmt(s.count) + ")", s.id));
      el("coverage").textContent = "Search " + fmt(manifest.total) + " quantities from " + sources.size +
        " sources in release " + manifest.release.replace(/^tychonides-/, "") +
        ". Each result opens its reading, interpretation, and source citation.";
      el("submit-search").disabled = false;
      el("source").addEventListener("change", () => setFacets(el("type").value, el("role").value));
      el("search-form").addEventListener("submit", event => {
        event.preventDefault();
        const filters = filtersFromForm();
        const params = new URLSearchParams(Object.entries(filters).filter(([,value]) => value));
        if (!params.size) params.set("browse","1");
        const query = "?" + params;
        if (location.search !== query) history.pushState(null, "", query);
        run(filters);
      });
      el("previous").addEventListener("click", () => {
        if (pageIndex > 0) { pageIndex--; showPage(); }
      });
      el("next").addEventListener("click", () => {
        if (pageIndex < pages.length - 1) { pageIndex++; showPage(); return; }
        el("next").disabled = el("previous").disabled = true;
        status("Loading the next matches…");
        worker?.postMessage({kind:"next"});
      });
      window.addEventListener("popstate", restore);
      restore();
    } catch {
      status("The catalog search index could not be loaded. Reload this page or use the complete download below.");
    }
  }
  start();
})();
