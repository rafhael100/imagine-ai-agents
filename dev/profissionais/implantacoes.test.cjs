// Fluxo com contratos de tela reais e estados fictícios, sem rede.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const js = require('node:fs').readFileSync(__dirname+'/painel.js','utf8');
const source = js.slice(js.indexOf(' const faces='), js.indexOf(' function panel()'));
const states=[null,'solicitada','em análise','aguardando assunto','em revisão','concluída','cancelada'];
const guide=['Respostas locais','Memória','Texto da equipe'];
function render(state,staff26,stop=false,paid=true){
 const s = {control:{disabled:[],stop}, agents:[], jobs:{},helpGuides:{memoria:guide},helpReasons:{passo:'Opção'},
  order:paid?{status:'paid'}:null,support:state && {state,id:'123abcde0123',at:1800000000,topic:'memoria',
    timeline:[{op:'help',who:'Titular',at:1800000000},...(state==='em revisão'?[{op:'guide',who:'Imagine',guide,at:1800000010}]:[])]}};
 const scope={s,staff26,esc:x=>String(x).replaceAll('<','&lt;')};
 return vm.runInNewContext(source +
   "\n[tabs(), panels[staff26 ? 'Controles' : 'Configurações']()]",scope);
}
const has=(doc,op)=>doc.includes('data-formia="'+op+'"')||doc.includes('data-ia="'+op+'"');
for (const state of states){
 const [clientNav,client]=render(state,false),[adminNav,admin]=render(state,true);
 assert(!clientNav.includes('Controles')&&!adminNav.includes('Configurações'));
 assert.equal(has(client,'help'),[null,'concluída','cancelada'].includes(state));
 assert.equal(has(admin,'support'),state==='solicitada');
 assert.equal(has(admin,'guide'),state==='em análise');
 assert.equal(has(client,'setTopic'),state==='aguardando assunto');
 assert.equal(has(client,'finishGuide'),state==='em revisão');
 assert.equal(has(client,'adjustGuide'),state==='em revisão');
 if(state==='em revisão')assert(client.includes('Abrir Memória')&&client.includes('Texto da equipe'));
 for(const op of ['support','guide','askTopic'])assert(!has(client,op));
 for(const op of ['help','finishGuide','adjustGuide','cancelHelp','setTopic'])assert(!has(admin,op));
 for(const staff of [true,false]){
   const paused=render(state,staff,true)[1];
   for(const op of ['support','guide','askTopic','help','finishGuide','adjustGuide','cancelHelp','setTopic'])assert(!has(paused,op));
 }
 if(state)assert(client.includes(state)&&admin.includes(state)&&client.includes('#123ABCDE'));
}
assert(!has(render(null,false,false,false)[1],'help'));
console.log('OK · sete situações, dois perfis, pausa e pré-requisito do plano');
