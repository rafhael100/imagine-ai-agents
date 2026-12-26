// Renderização dos dois lados da solicitação, sem rede ou sessão de usuário.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const js = require('node:fs').readFileSync('painel.js','utf8');
const source = js.slice(js.indexOf(' const faces='), js.indexOf(' function panel()'));
for (const state of [null,'solicitada','em análise']) {
  const s = {control:{disabled:[]}, agents:[], jobs:{}, support:state && {state}};
  const render = staff26 => vm.runInNewContext(source +
    "\n[tabs(), panels[staff26 ? 'Controles' : 'Configurações']()]", {s,staff26,esc:String});
  const [clientNav,client] = render(false);
  const [adminNav,admin] = render(true);
  assert(!clientNav.includes('Controles') && !adminNav.includes('Configurações'));
  assert.equal(client.includes('data-ia="help"'), !state);
  assert.equal(admin.includes('data-ia="support"'), state==='solicitada');
  assert(!client.includes('data-ia="support"') && !admin.includes('data-ia="help"'));
  if (state) assert(client.includes(state));
  if (state==='em análise') assert(admin.includes(state));
  console.log('Implantação',state || 'sem solicitação','OK');
}
