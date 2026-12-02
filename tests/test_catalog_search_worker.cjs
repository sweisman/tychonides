const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");
const zlib = require("node:zlib");

const code = fs.readFileSync(path.join(__dirname, "../assets/catalog-search-worker.js"), "utf8");
const fields = ["id", "quantity", "role", "expression"];

function fixture() {
  const files = new Map();
  const requests = [];
  const messages = [];
  function chunk(name, rows, packed = true) {
    const json = JSON.stringify(rows);
    files.set(name, packed ? zlib.gzipSync(json) : json);
    return {file:name, count:rows.length, first:rows[0][0], last:rows.at(-1)[0],
      types:[...new Set(rows.map(r=>r[1]))], roles:[...new Set(rows.map(r=>r[2]))]};
  }
  const many = Array.from({length:31}, (_,i) => [
    "A" + String(i).padStart(2, "0"), "right_ascension", "reading", "Mars"
  ]);
  const manifest = {fields, sources:[
    {id:"a",title:"Mästlin",author:"",chunks:[chunk("early", many.slice(0,21)),chunk("late",many.slice(21))]},
    {id:"b",title:"Tables",author:"",chunks:[chunk("other",[["B00","","prediction","Mars"]],false)]}
  ]};
  const self = {postMessage(message) { messages.push(message); }};
  async function fetch(url) {
    const filename = url.pathname.slice(1);
    requests.push(filename);
    return files.has(filename) ? new Response(files.get(filename)) : new Response("",{status:404});
  }
  vm.runInNewContext(code,{self,fetch,URL,Blob,Response,TextDecoder,Uint8Array,DecompressionStream,performance});
  async function request(filters) {
    const body = filters ? {kind:"search",manifest,manifestUrl:"https://example.test/manifest.json",
      filters:{q:"",source:"",type:"",role:"",id:"",...filters}} : {kind:"next"};
    await self.onmessage({data:body});
    return messages.at(-1);
  }
  return {request,requests,files};
}

test("all terms match across author, type and reading, and paging loses no record", async () => {
  const app = fixture();
  const first = await app.request({q:"MASTLIN right ascension mars"});
  assert.equal(first.rows.length,30);
  assert.equal(first.more,true);
  const last = await app.request();
  assert.equal(last.rows.length,1);
  assert.equal(last.more,false);
  assert.equal(new Set([...first.rows,...last.rows].map(r=>r.id)).size,31);
});

test("an exact ID with a source reads one chunk and an unassigned type is searchable", async () => {
  const app = fixture();
  const hit = await app.request({source:"a",id:"A27"});
  assert.equal(hit.rows[0].id,"A27");
  assert.deepEqual(app.requests,["late"]);
  const missing = await app.request({source:"a",id:"B00"});
  assert.equal(missing.rows.length,0);
  const blank = await app.request({type:"~",role:"prediction"});
  assert.equal(blank.rows[0].source_id,"b");
  assert.deepEqual(app.requests,["late","other"]);
});

test("a missing chunk reports an interrupted search", async () => {
  const app = fixture();
  app.files.delete("early");
  assert.equal((await app.request({source:"a"})).kind, "error");
});
