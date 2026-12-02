"use strict";

// A worker holds one source chunk and yields only matches requested by the reader.
const PAGE_SIZE = 30;
let matches;
let lookahead;
let busy = false;

function normalize(value) {
  return value.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "")
    .replaceAll("_", " ").replace(/[‐‑–—]/g, "-");
}

async function readChunk(url, chunk) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("Could not load a catalog search file.");
  const bytes = new Uint8Array(await response.arrayBuffer());
  let payload;
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
    if (typeof DecompressionStream !== "function")
      throw new Error("This browser cannot open compressed search files. Use a current browser or download the CSV.");
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    payload = await new Response(stream).json();
  } else {
    // A web server can apply Content-Encoding: gzip to an already compressed file.
    payload = JSON.parse(new TextDecoder().decode(bytes));
  }
  if (payload.length !== chunk.count || payload[0][0] !== chunk.first || payload.at(-1)[0] !== chunk.last)
    throw new Error("A search file does not match this release. Reload the page to try again.");
  return payload;
}

function filterValue(selection, value) {
  return !selection || (selection === "~" ? !value : value === selection);
}

async function* scan({manifest, manifestUrl, filters}) {
  const fields = manifest.fields;
  const type = fields.indexOf("quantity");
  const role = fields.indexOf("role");
  const terms = normalize(filters.q).split(/\s+/).filter(Boolean);
  const candidates = [];
  for (const source of manifest.sources) {
    if (filters.source && filters.source !== source.id) continue;
    const reference = normalize([source.id, source.title, source.author].join(" "));
    const remaining = terms.filter(term => !reference.includes(term));
    for (const chunk of source.chunks) {
      if (filters.id && (filters.id < chunk.first || filters.id > chunk.last)) continue;
      if (!chunk.types.some(value => filterValue(filters.type, value))) continue;
      if (!chunk.roles.some(value => filterValue(filters.role, value))) continue;
      candidates.push({source, remaining, chunk});
    }
  }
  let lastUpdate = -Infinity;
  for (const [index, {source, remaining, chunk}] of candidates.entries()) {
    if (performance.now() - lastUpdate > 180) {
      self.postMessage({kind:"progress", current:index + 1, total:candidates.length});
      lastUpdate = performance.now();
    }
    const rows = await readChunk(new URL(chunk.file, manifestUrl), chunk);
    for (const cells of rows) {
      if (filters.id && cells[0] !== filters.id) continue;
      if (!filterValue(filters.type, cells[type]) || !filterValue(filters.role, cells[role])) continue;
      if (remaining.length) {
        const text = normalize(cells.join(" "));
        if (!remaining.every(term => text.includes(term))) continue;
      }
      const row = Object.fromEntries(fields.map((field, i) => [field, cells[i]]));
      yield {...row, source_id:source.id};
      if (filters.id) return;
    }
  }
}

self.onmessage = async ({data}) => {
  if (busy) return;
  busy = true;
  try {
    if (data.kind === "search") {
      matches = scan(data);
      lookahead = await matches.next();
    }
    const rows = [];
    while (!lookahead.done && rows.length < PAGE_SIZE) {
      rows.push(lookahead.value);
      lookahead = await matches.next();
    }
    self.postMessage({kind:"page", rows, more:!lookahead.done});
  } catch (error) {
    self.postMessage({kind:"error", message:error.message || "Search could not finish."});
  } finally {
    busy = false;
  }
};
