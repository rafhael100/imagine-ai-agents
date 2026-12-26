// Execute com Node.js dentro de dev/profissionais.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const js = fs.readFileSync('painel.js','utf8');
const start = js.indexOf(' const faces=');
const render = js.indexOf(' function costs()');
const end = js.indexOf(' function results()');
assert(start > 0 && start < render && render < end);
const setup = js.slice(start, js.indexOf(' function home()', start));
const display = js.slice(render, end);
for (const budget of [5, 100, 2500, 0]) {
  const s = {budget, threshold:80, usage:{}, month:'2026-12', enabled:false};
  const html = vm.runInNewContext(setup+display+'\ncosts()', {s,staff26:false,esc:String});
  const value = html.match(/name="cents" value="([^"]+)"/)[1];
  const heading = html.match(/<h2>([^<]+)<\/h2>/)[1];
  console.log('Teto em centavos',budget,'Resumo',heading,'Campo',value);
  assert.equal(Math.round(Number(value)*100), budget, 'O campo deve preservar o teto salvo');
}
