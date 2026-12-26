// Dois documentos efêmeros, mesmo domínio de teste, sem chamadas de rede.
// Carrega o painel do projeto sem substituir a autenticação da Conta instalada.
const fs=require('node:fs');
const {spawn}=require('node:child_process');
const {createInterface}=require('node:readline');
const assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
const read=name=>fs.readFileSync(__dirname+'/'+name,'utf8');
const server=`
import json,secrets,sqlite3,sys
sys.path.insert(0,sys.argv[1])
from profissionais import request
db=sqlite3.connect(':memory:')
def send(staff,op,d,v):
    return request(db,('empresa-ficticia','teste'),staff,op,d,v,secrets.token_hex(16))
for row in sys.stdin:
    try:
        staff,op,d,v=json.loads(row)
        if op=='reset':
            db.close()
            db=sqlite3.connect(':memory:')
            ref=send(False,'order',dict(plan='individual',extras=0),0)['lab']['order']['id']
            send(False,'accept',dict(confirm=True,ref=ref),1)
            send(False,'pay',dict(confirm=True,ref=ref),2)
            op='read'
        print(json.dumps(send(staff,op,d,v)),flush=True)
    except Exception as error:
        print(json.dumps({'error':type(error).__name__}),flush=True)
`;
const html=staff=>'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{font:15px system-ui;background:#fafafa}main{margin:auto;width:94%}article,label{display:grid;gap:6px}'+read('painel.css')+'</style><body><main id="main"></main><script>'+
 'const staff26='+staff+',offline=false,panel40={role:"titular"},clientMenu40=[],adminMenu40=[],workViews={},screen="pilotIA";let busy=false,pending26=false;'+
 'const $=s=>document.querySelector(s),icon=()=>"",esc=t=>String(t).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(String.fromCharCode(34),"&quot;");'+
 'const rpc26=async(kind,op,d,r)=>{if(kind!=="profissionais")throw Error("Escopo");const out=await window.demo(op,d,r.v);if(out.error)throw Error(out.error);return out};'+
 read('painel.js')+';document.querySelector("main").innerHTML=workViews.pilotIA()</script></body></html>';
async function main(){
 const dir=process.cwd();
 const mod=(await import('@sparticuz/chromium')).default;
 const browser=await chromium.launch({headless:true,executablePath:await mod.executablePath(),
   env:{...process.env,FONTCONFIG_FILE:dir+'/wa-fonts.conf',LD_LIBRARY_PATH:dir+'/deps/usr/lib/x86_64-linux-gnu'}});
 const proc=spawn('python3',['-IBu','-c',server,__dirname],{stdio:['pipe','pipe','inherit']});
 const lines=createInterface({input:proc.stdout})[Symbol.asyncIterator]();
 const run=async(...data)=>{proc.stdin.write(JSON.stringify(data)+'\n');return JSON.parse((await lines.next()).value)};
 const errors=[];
 const home='https://ajuda.example.test/';
 const make=async staff=>{
  const page=await browser.newPage({serviceWorkers:'block',locale:'pt-BR'});
  page.setDefaultTimeout(4200);
  page.on('pageerror',e=>errors.push(e.message.slice(0,90)));
  await page.exposeFunction('demo',(op,d,v)=>run(staff,op,d,v));
  await page.route('**/*',route=>route.request().url()===home?route.fulfill({contentType:'text/html',body:html(staff)}):route.abort());
  return page;
 };
 const noScroll=async p=>{
   assert.deepEqual(errors,[]);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth),0);
 };
 const click=async(p,label)=>p.getByRole('button',{name:label,exact:true}).click();
 const see=async(p,label)=>{await p.getByText(label,{exact:true}).first().waitFor();await noScroll(p)};
 const confirm=async(p,k)=>{const f=p.locator('form[data-formia="'+k+'"]');await f.getByRole('checkbox').check();await f.getByRole('button').click()};
 try{
  const client=await make(false),staff=await make(true);
  for(const width of [1440,1024,768,390,320]){
   await run(false,'reset',{},0);
   for(const p of [client,staff]){
    await p.setViewportSize({width,height:900});
    await p.goto(home);
    await p.locator('#proIA article').first().waitFor();
   }
   await click(client,'Configurações');
   await client.getByLabel('Assunto',{exact:true}).selectOption('memoria');
   await click(client,'Solicitar ajuda de teste');await see(client,'solicitada');
   await click(staff,'Atualizar');await click(staff,'Analisar implantação');await see(staff,'em análise');
   await click(staff,'Pedir confirmação do assunto');await see(staff,'aguardando assunto');
   await click(client,'Atualizar');await click(client,'Confirmar assunto');await see(client,'em análise');
   await click(staff,'Atualizar');await see(staff,'Oriente o titular');
   await confirm(staff,'guide');await see(staff,'em revisão');
   await click(client,'Atualizar');await see(client,'Orientação da equipe');
   await click(client,'Abrir Memória');await click(client,'Acompanhar ajuda');
   await client.getByText('Solicitar ajuste',{exact:true}).click();
   await click(client,'Pedir ajuste à equipe');await see(client,'em análise');
   await click(staff,'Atualizar');await see(staff,'Ajuste solicitado');
   await confirm(staff,'guide');await see(staff,'em revisão');
   await click(client,'Atualizar');await see(client,'Orientação da equipe');
   await client.getByText(/Histórico do pedido/).first().click();await noScroll(client);
   await confirm(client,'finishGuide');await see(client,'concluída');
   await click(staff,'Atualizar');await see(staff,'concluída');
   await client.reload();await client.locator('#proIA article').first().waitFor();
   await click(client,'Configurações');await see(client,'concluída');
   await click(client,'Solicitar nova ajuda de teste');await see(client,'solicitada');
   await client.getByText('Cancelar a solicitação',{exact:true}).click();
   await confirm(client,'cancelHelp');await see(client,'cancelada');
   const snapshot=(await run(false,'read',{},0)).lab;
   assert.equal(snapshot.closedHelp[0].state,'concluída');
   assert.equal(snapshot.closedHelp[0].timeline.filter(x=>x.op==='guide').length,2);
   assert.deepEqual(snapshot.usage,{});
   console.log('OK',width,'px · cliente, equipe, ajuste, histórico, conclusão, novo pedido e cancelamento');
  }
 }catch(e){throw Error(errors[0]||e.message.slice(0,240))}
 finally{proc.stdin.end();await browser.close()}
}
main().catch(e=>{console.error(e.message.slice(0,320));process.exitCode=1});
