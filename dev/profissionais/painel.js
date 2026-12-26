// Profissionais · painel autenticado do Imagine Agentes
if(!offline && (!staff26 || panel40.role==='titular')){
 const menu=staff26?adminMenu40:clientMenu40;
 menu.splice(1,0,['pilotIA','Profissionais · Dev','bot',...(staff26?[]:['profissionais'])]);
 let s,tab=staff26?'Controles':'Início',message='',edit=null,source=null,question=null,loading=false;
 const faces=["Retrato 1","Retrato 2","Retrato 3","Retrato 4"],keys=Object.keys,vals=Object.values;
 const br=n=>n.toLocaleString('pt-BR',{style:'currency',currency:'BRL',maximumFractionDigits:0});
 const usd=n=>'US$ '+(n/100).toFixed(2).replace('.',',');
 const timeIA=at=>new Date(at*1000).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo',dateStyle:'short',timeStyle:'short'});
 const title={active:'Ativo',draft:'Rascunho',tested:'Em aprovação',paused:'Pausado',paid:'Pagamento simulado',accepted:'Aceito',unknown:'Consultar CRM',review:'Em aprovação',confirmed:'Confirmado',interview:'Qualificação',failed:'Falha',cancelled:'Cancelado',published:'Aprovada'};
 const tools={faq:'Respostas locais',contexto:'Transferir contexto',crm:'CRM fictício',imoveis:'Consultar imóveis de teste'};
 const btnI=(action,label,data={},css='')=>`<button type="button" class="${css}" data-ia="${action}" data-val="${esc(JSON.stringify(data))}">${esc(label)}</button>`;
 const go=(key,label=key,css='')=>btnI('tab',label,{key},css);
 const badge=(word,yes=false)=>`<span class="badgeIA ${yes?'yesIA':''}">${esc(word)}</span>`;
 const field=(k,label,value='',type='text',extra='')=>`<label>${esc(label)}<input type="${type}" name="${k}" value="${esc(value)}" ${extra} required></label>`;
 const area=(k,label,v='',n=300)=>`<label>${label}<textarea name="${k}" rows="3" maxlength="${n}" required>${esc(v)}</textarea></label>`;
 const opt=(k,label,entries,v='')=>`<label>${label}<select name="${k}" required>${entries.map(([id,name])=>`<option value="${esc(id)}"${String(id)===String(v)?' selected':''}>${esc(name)}</option>`).join('')}</select></label>`;
 const check=(k,label,v,checked=false,required=false)=>`<label><input type="checkbox" name="${k}" value="${esc(v)}" ${checked?'checked':''} ${required?'required':''}> ${esc(label)}</label>`;
 const form=(action,body,label,meta={})=>`<form class="stackIA" data-formia="${action}" data-val="${esc(JSON.stringify(meta))}">${body}<div><button class="ctaIA" type="submit">${label}</button></div></form>`;
 const art=html=>`<article class="stackIA">${html}</article>`,cols=html=>`<div class="colsIA">${html}</div>`;
 const empty=msg=>art(`<p>${msg}</p>${go('Profissões','Escolher profissão','ctaIA')}`);
 const active=tool=>vals(s.agents).filter(a=>a.state==='active' && a.tools.includes(tool)).map(a=>[a.id,a.name+' · '+s.jobs[a.role][0]]);
 const tabs=()=>staff26?['Controles','Atividades','Resultados','Consumo']:['Início','Profissões','Meus agentes','Memória','Integrações','Atividades','Resultados','Consumo','Configurações'];
 function home(){
  const o=s.order,paid=o?.status==='paid',n=vals(s.agents).filter(a=>a.state==='active').length;
  const step=!o?0:!paid?1:!keys(s.agents).length?2:!n?3:4;
  return `<div class="heroIA"><span class="avatarIA">${icon('bot')}</span><div class="stackIA"><div class="eyebrow">Faísca · Passo ${step+1} de 5</div><h2>${['Monte sua equipe digital','Revise seu pedido de teste','Escolha uma profissão','Teste e aprove o agente','Experimente um atendimento'][step]}</h2><p>${['Compare os pacotes. Use só dados fictícios.','O aceite e o pagamento são simulados em etapas separadas.','Comece pelo SDR para qualificar um lead imobiliário.','Cada versão exige um novo teste antes da ativação.','Use a memória ou simule uma oportunidade com o SDR.'][step]}</p><ol class="pathIA">${['Plano','Pedido','Profissão','Teste e aceite','Atendimento'].map((v,i)=>`<li class="${i===step?'onIA':''}">${i<step?'✓ ':''}${v}</li>`).join('')}</ol></div>${step>=2?go(['','','Profissões','Meus agentes','Integrações'][step],'Continuar','ctaIA'):''}</div>`+
  cols((!o||o.status==='draft'?art('<h2>Planos de teste</h2>'+form('order',opt('plan','Pacote mensal',keys(s.plans).map(k=>[k,s.plans[k][0]+' · '+s.plans[k][1]+' vaga(s) · '+br(s.plans[k][2])]),o?.plan)+field('extras','Vagas adicionais · '+br(s.extra)+'/mês cada',o?.extras||0,'number','min="0" max="20"')+'<small>Sete vagas a R$ 1.890 em avaliação. A revisão para R$ 1.950 continua pendente.</small>','Simular pedido')):'')+
  art(o?`<div class="rowIA splitIA"><h2>${esc(o.title)}</h2>${badge(title[o.status],paid)}</div><span class="statIA">${br(o.total)} / mês</span><p>${o.seats} vaga(s) · ${n} em uso · ${o.extras} adicional(is)</p>${o.total>o.best?`<b>Economize ${br(o.total-o.best)} com ${esc(o.alternative)} + ${o.more} vaga(s).</b>`:''}<small>Pedido fictício #${esc(o.id.slice(0,8))} · OpenAI à parte</small>`+(paid?go('Consumo','Ajustar orçamento'):form(o.status==='draft'?'accept':'pay',check('confirm','Confirmo a simulação sem contrato nem cobrança.',1,false,true),o.status==='draft'?'Aceitar pedido de teste':'Simular pagamento',{ref:o.id})):
  '<h2>O que está incluído?</h2><p>Identidade, conhecimento, testes e supervisão dos agentes. Cada agente ocupa uma vaga. As conexões nativas não duplicam a licença.</p><p>O consumo da API é separado e seria pago ao provedor. Aqui, todas as chamadas são fictícias.</p>'));
 }
 function jobs(){
  const j=edit&&s.jobs[edit.role];
  if(j)return art(`<div class="rowIA splitIA"><h2>${esc(j[0])}</h2>${go('Profissões','Voltar ao catálogo')}</div><p>${esc(j[2])} ${esc(j[3])}</p>`+form('save',cols(field('name','Nome do agente',edit.name||'Lia')+field('brand','Empresa fictícia',edit.brand||'Imobiliária Horizonte')+
    '<div class="rowIA">'+faces.map((f,i)=>'<span class="stackIA">'+face(i)+'<small>'+f+'</small></span>').join('')+'</div>'+opt('face','Identidade visual',faces.map((f,i)=>[i,f]),edit.face)+field('tone','Tom de voz',edit.tone||'Consultivo')+field('personality','Personalidade',edit.personality||'Atenta e objetiva')+opt('channel','Canal autorizado',[['lab','Conversa no laboratório']]))+
    area('goal','Objetivo da empresa',edit.goal||j[1])+'<b>Ferramentas permitidas</b><div class="rowIA">'+j[4].map(k=>check('tools',tools[k],k,(edit.tools||j[4]).includes(k))).join('')+'</div><small>Voz e mensagens externas indisponíveis. Cada nova versão precisa de aceite.</small>','Salvar configuração',{id:edit.id||'',job:edit.role}));
  return cols(keys(s.jobs).map((k,i)=>{const j=s.jobs[k];return art(`<div class="rowIA splitIA">${face(i%4)}${badge('Modelo v'+s.version)}</div><h2>${esc(j[0])}</h2><p>${esc(j[1])}</p><details><summary>Método e limites</summary><p>${esc(j[2])} ${esc(j[3])}</p><small>${j[4].map(t=>tools[t]).join(' · ')}</small></details><div>${s.control.disabled.includes(k)?badge('Suspenso'):s.order?.status==='paid'?btnI('edit','Personalizar',{role:k},'ctaIA'):go('Início','Simular contratação')}</div>`)}).join(''));
 }
 function agents(){
  if(!keys(s.agents).length)return empty('Seu primeiro agente começa com uma profissão pronta.');
  return cols(vals(s.agents).map(a=>{const id={id:a.id,revision:a.revision};return art(`<div class="rowIA splitIA">${face(a.face)}${badge(title[a.state],a.state==='active')}</div><h2>${esc(a.name)}</h2><b>${esc(s.jobs[a.role][0])} · v${a.revision}</b><p>${esc(a.brand)} · ${esc(a.tone)} · ${esc(a.personality)}</p><p>${esc(a.goal)}</p><small>${a.tools.map(k=>tools[k]).join(' · ')} · Laboratório</small>${a.preview?`<div class="noticeIA">${esc(a.preview)}</div>`:''}`+
   (a.state==='active'?`<div class="rowIA">${go(a.role==='sdr'?'Integrações':'Memória','Usar agente','ctaIA')}${btnI('pause','Pausar',id)}</div>`:
   (a.state==='tested'?form('activate',check('confirm','Aprovo esta versão e as ferramentas listadas.',1,false,true),'Ativar no laboratório',{...id,sample:a.sample}):'')+`<div class="rowIA">${btnI('test','Testar agente',id,'darkIA')}${btnI('edit','Editar',id)}</div>`))}).join(''));
 }
 function connect(){
  const agents=active('crm'),origin=active('contexto').filter(([id])=>s.agents[id].role==='atender');
  const cases=vals(s.cases).reverse().map(c=>{
   const ref=c.ref,meta={ref,digest:c.digest};
   const a=s.agents[c.assignee],next={sdr:'vendas',vendas:'pos',pos:'satisfacao'}[a?.role];
   const receivers=active('contexto').filter(([id])=>s.agents[id].role===next);
   return art(`<div class="rowIA splitIA"><h2>${esc(ref)}</h2>${badge(title[c.state],c.state==='confirmed')}</div><p>${esc(c.summary||c.question)}</p><small>${esc(a?.name||'Revisão humana')} · Contexto até ${timeIA(c.expires)}</small>`+
    (c.state==='interview'?form('answer',cols([['interest','Interesse','Comprar'],['area','Bairro','Aldeota'],['budget','Orçamento em reais',500000],['features','Características','2 quartos'],['when','Prazo','Três meses']].map(([key,label,val])=>field(key,label,c.facts[key]||val,key==='budget'?'number':'text')).join('')),'Qualificar no laboratório',{ref}):'')+
    (c.next?`<b>${esc(c.next)}</b><small>${esc(c.fit)} · Catálogo fictício · ${esc(c.listings.join(', ')||'sem indicação')}</small>`:'')+
    (c.state==='review'?form('confirm',opt('mode','Cenário de retorno',[['ok','Sucesso'],['fail','Falha antes da gravação'],['lost','Resposta perdida']])+check('confirm','Autorizo atualizar e encaminhar ao corretor fictício.',1,false,true),'Confirmar no CRM de teste',meta)+btnI('reject','Recusar',{ref}):'')+
    (c.state==='unknown'?btnI('reconcile','Consultar protocolo',meta,'ctaIA'):'')+
    (c.receipt?badge('Recibo '+c.receipt.slice(0,10),true):'')+
    (c.state==='confirmed'&&receivers.length?form('transfer',opt('agent','Próximo responsável',receivers)+check('confirm','Compartilhar apenas a região e o interesse.',1,false,true),'Transferir tarefa',{ref}):'')+
    `<div class="rowIA">${a?btnI('human','Pedir revisão humana',{ref}):''}${btnI('forget','Apagar contexto',{ref})}</div>`);
  }).join('');
  return `<div class="heroIA"><div><h2>Imagine Conecta</h2><p>CRM imobiliário fictício · A confirmação é consultada antes de marcar uma oportunidade como encaminhada.</p></div>${badge(s.control.connector?'Teste interno':'Pausado')}</div>`+
   '<div class="stackIA">'+(agents.length?art(form('new',cols(opt('agent','SDR',agents)+field('ref','Referência fictícia','DEMO-'+(keys(s.cases).length+1),'text','pattern="DEMO-[0-9]{1,8}"'))+(origin.length?opt('origin','Origem da triagem', [['direto','Entrada direta'],...origin])+check('transfer','Autorizo transferir a triagem de Atendimento ao SDR.',1):'')+check('consent','O contato fictício autorizou a qualificação neste canal.',1,false,true),'Receber lead de teste')):empty('Ative um SDR com a ferramenta de CRM para receber oportunidades.'))+cases+
    art('<h3>Outras integrações</h3><p>WhatsApp e CRM Imagine exigem direitos próprios. Conexões externas por API, webhook ou sincronização dependem de homologação. Nenhuma mensagem sai deste laboratório.</p>')+'</div>';
 }
 function memory(){
  const ag=active('faq');
  const f=source?s.faq[source]:null;
  const v=question?s.suggestions[question]:null;
  const top=ag.length?cols(
   art('<h2>Pergunte ao agente</h2>'+form('ask',opt('agent','Agente autorizado',ag)+field('question','Pergunta fictícia','Como funciona a visita?')+opt('mode','Se não houver resposta',[['local','Sugerir revisão'],['simulate','Simular geração · US$ 0,05']]),'Consultar')+
   (s.last?'<div class="rowIA">'+['good','bad'].map((value,i)=>btnI('score',i?'Precisa melhorar':'Foi útil',{value,ref:s.last.key})).join('')+'</div>':'')+
   '<h3>Aprendizado sugerido</h3>'+(keys(s.suggestions).map(ref=>`<div class="lineIA"><p>${esc(s.suggestions[ref].q)} · ${s.suggestions[ref].count} vez(es)</p>${btnI('learn','Revisar',{ref})} ${btnI('dismiss','Descartar',{ref})}</div>`).join('')||'<small>Dúvidas novas ficam em revisão por até 24 horas.</small>'))+
   art('<h2>'+(f?'Corrigir resposta':v?'Revisar sugestão':'Ensinar uma resposta')+'</h2>'+form('source',
    field('question','Pergunta',f?.q||v?.q||'Como funciona a visita?')+
    '<label>Variantes opcionais, uma por linha<textarea name="alternatives" rows="2">'+esc(f?.variants.join('\n')||'')+'</textarea></label>'+
    area('answer','Resposta estável',f?.answer||'',1500)+'<label>Importar texto fictício · TXT até 6 KB<input type="file" data-txtia accept=".txt"></label>'+
    field('source','Fonte',f?.source||'Guia da empresa')+field('days','Validade em dias',30,'number','min="1" max="90"')+
    '<b>Quem pode consultar</b>'+ag.map(([id,name])=>check('agents',name,id,f?f.agents.includes(id):v?v.agent===id:ag.length===1)).join(''),
    'Salvar para revisão',{ref:source,v:f?.v,suggestion:question}))):empty('Ative um agente com acesso a respostas locais.');
  return '<div class="stackIA">'+top+cols(keys(s.faq).map(ref=>{
   const x=s.faq[ref],m={ref,v:x.v,confirm:true};
   return art(`<div class="rowIA splitIA">${badge(title[x.state]+' · v'+x.v)}<small>Até ${timeIA(x.until)}</small></div><h3>${esc(x.q)}</h3><p>${esc(x.answer)}</p><small>${esc(x.source)} · ${esc(x.agents.map(id=>s.agents[id]?.name).join(', '))}</small><div class="rowIA">${x.state==='published'?btnI('suspend','Suspender',m):btnI('publish','Aprovar resposta',m,'ctaIA')}${btnI('correct','Corrigir',{ref})}${x.history.length?btnI('restore','Recuperar anterior',m):''}${btnI('erase','Excluir',m)}</div>`);
  }).join(''))+'</div>';
 }
 function costs(){
  const u=s.usage[s.month]||{count:0,spent:0,alerts:[],byAgent:{}};
  return cols(art(`<div class="eyebrow">${esc(s.month)} · Provedor simulado</div><h2>${usd(u.spent)} de ${usd(s.budget)}</h2><progress aria-label="Orçamento usado" max="${s.budget||1}" value="${u.spent}"></progress><p>${u.count} gerações simuladas · 0 chamadas reais</p><small>Alertas atingidos · ${esc(u.alerts.map(n=>n+'%').join(', ')||'nenhum')}</small><p>O teto pausa novas gerações simuladas. Consultas locais permanecem disponíveis.</p>`+
   (!staff26?keys(u.byAgent).map(id=>esc(s.agents[id]?.name)+' · '+usd(u.byAgent[id])).join('<br>'):''))+
   (staff26?'':art('<h2>Controle do titular</h2>'+form('budget',field('cents','Orçamento mensal de teste (US$)',(s.budget??0)/100,'number','min="0" step="0.01" max="10000"')+field('threshold','Primeiro alerta (%)',s.threshold,'number','min="1" max="100"'),'Atualizar teto')+
    '<h3>Conexão de teste</h3>'+badge(s.enabled?'Habilitada':'Desligada',s.enabled)+'<p>O simulador não pede chaves nem usa a OpenAI. A conta da API será separada da mensalidade.</p><div class="rowIA">'+btnI('rotate',s.enabled?'Renovar simulação':'Habilitar simulação')+(s.enabled?btnI('revoke','Revogar'):'')+'</div>')));
 }
 function results(){
  const m=s.metrics,quality=m.good+m.bad;
  return cols([['Respostas locais',m.local],['Gerações simuladas',m.complex],['Qualificações',m.proposed],['Confirmadas pelo CRM',m.confirmed],['Revisões humanas',m.human],['Bloqueios e falhas',m.blocked],['Respostas úteis',quality?m.good+' de '+quality:'Sem avaliação'],['Economia hipotética',usd(m.local*5)]].map(([label,n])=>art(`<small>${label}</small><span class="statIA">${n}</span>`)).join(''))+
   '<p class="lineIA">A estimativa considera US$ 0,05 fictícios por resposta local se cada uma substituísse uma geração. Sem custo real medido.</p>';
 }
 const labels={order:'Pedido simulado',accept:'Aceite do pedido',pay:'Pagamento simulado',save:'Configuração',test:'Teste da versão',activate:'Ativação',pause:'Pausa',new:'Evento recebido',answer:'Qualificação',confirm:'Decisão de envio ao CRM fictício',reconcile:'Consulta de protocolo',reject:'Recusa',transfer:'Transferência',human:'Revisão humana',forget:'Exclusão de contexto',ask:'Consulta',score:'Avaliação',source:'Rascunho de resposta',publish:'Aprovação de resposta',suspend:'Suspensão',erase:'Exclusão',restore:'Revisão de versão',budget:'Orçamento',rotate:'Conexão simulada',revoke:'Revogação',stop:'Controle geral',job:'Modelo',connector:'Conector',support:'Implantação',help:'Pedido de ajuda',dismiss:'Descarte'};
 function log(){
  return cols((!staff26?art('<h2>Decisões e tarefas</h2>'+go('Integrações','Revisar oportunidades')+go('Memória','Revisar respostas')+s.tasks.slice().reverse().map(t=>`<p class="lineIA">${esc(t.case)} · ${esc(s.agents[t.target]?.name||'Revisão humana')}<br>${esc(t.task)} · ${esc(t.area||'')}</p>`).join('')):'')+
   art('<h2>Últimas atividades</h2>'+(s.events.map(r=>`<div class="lineIA"><b>${esc(helpNames[r.op]||labels[r.op])}</b> ${r.result?badge(title[r.result]||r.result):''}<p>${esc(r.who)} · ${timeIA(r.at)} · #${esc(r.ref)}</p></div>`).join('')||'Nenhum evento.')));
 }
 const helpNames={help:'Ajuda solicitada',support:'Análise iniciada',askTopic:'Assunto solicitado',setTopic:'Assunto confirmado',guide:'Orientação enviada',adjustGuide:'Ajuste solicitado',finishGuide:'Ajuda concluída',cancelHelp:'Ajuda cancelada'};
 const closedIA=c=>['concluída','cancelada'].includes(c.state);
 const codeIA=c=>'#'+String(c.id).slice(0,8).toUpperCase();
 const helpTopic=k=>s.helpGuides[k]?.[0]||'Assunto a definir';
 const topicIA=(chosen,k='topic')=>opt(k,'Assunto',keys(s.helpGuides).map(t=>[t,helpTopic(t)]),chosen);
 function timelineIA(c){
  const history=c.timeline||[{op:'help',who:'Titular',at:c.at},...(c.state==='em análise'?[{op:'support',who:'Imagine'}]:[])];
  return '<details class="histIA"><summary>Histórico do pedido '+esc(codeIA(c))+'</summary><ol>'+
   history.slice().reverse().map(e=>'<li><b>'+esc(helpNames[e.op])+'</b><small>'+esc(e.who)+(e.at?' · '+timeIA(e.at):' · Registro anterior')+'</small>'+
    (e.topic?'<p>'+esc(helpTopic(e.topic))+'</p>':'')+(e.reason?'<p>'+esc(s.helpReasons[e.reason])+'</p>':'')+(e.guide?'<p>'+esc(e.guide[2])+'</p>':'')+'</li>').join('')+'</ol><small>Até 24 etapas por pedido no ambiente de teste.</small></details>';
 }
 function openHelpIA(){
  if(staff26)return '<p>Não há pedidos de ajuda em andamento.</p>';
  if(s.control.stop)return '';
  if(s.order?.status!=='paid')return '<p>Para testar a ajuda, conclua primeiro a simulação do plano.</p>'+go('Início','Ver plano de teste');
  return form('help',topicIA('perfil')+'<small>Escolha um assunto para receber a orientação da equipe neste painel. Use apenas dados fictícios.</small>',s.support?'Solicitar nova ajuda de teste':'Solicitar ajuda de teste');
 }
 function controlsIA(c){
  const ref=c.id,step=c.state;
  if(s.control.stop)return '<p>A consulta continua disponível durante a pausa.</p>';
  if(staff26){
   if(step==='solicitada')return btnI('support','Analisar implantação',{ref},'ctaIA');
   if(step!=='em análise')return '<p>O titular pode responder em Configurações. Use Atualizar para conferir o retorno.</p>';
   const topics=c.topic?[c.topic]:keys(s.helpGuides);
   const review=topics.map(topic=>{
    const [name,,guide]=(s.readyGuides||s.helpGuides)[topic];
    const inner=form('guide','<p>'+esc(guide)+'</p>'+check('confirm','Revisei esta orientação para o titular de teste.',1,false,true),'Enviar orientação no painel',{ref,topic});
    return topics.length===1?inner:'<details><summary>'+esc(name)+'</summary>'+inner+'</details>';
   }).join('');
   return '<h3>Oriente o titular</h3>'+(!c.topic?'<p>Se o assunto ainda não estiver claro, peça a confirmação antes de orientar.</p>':'')+review+
    btnI('askTopic','Pedir confirmação do assunto',{ref});
  }
  if(step==='aguardando assunto')return form('setTopic',topicIA(c.topic),'Confirmar assunto',{ref});
  if(step!=='em revisão')return '<p>Quando houver uma resposta, ela aparecerá aqui. Use Atualizar para consultá-la.</p>';
  const guide=c.timeline[c.timeline.length-1].guide;
  return go(guide[1],'Abrir '+guide[1],'darkIA')+
   form('finishGuide',check('confirm','Testei a orientação e ela resolveu minha dúvida.',1,false,true),'Concluir ajuda de teste',{ref})+
   '<details><summary>Solicitar ajuste</summary>'+form('adjustGuide',
     opt('reason','O que aconteceu?',Object.entries(s.helpReasons))+topicIA(c.topic)+
     '<small>Mantenha o assunto atual ou escolha “Preciso de outro assunto” para trocar.</small>','Pedir ajuste à equipe',{ref})+'</details>';
 }
 function helpIA(){
  const c=s.support,archived=s.closedHelp||[];
  const head='<div class="rowIA splitIA"><div class="eyebrow">Implantação guiada · Laboratório</div>'+(c?badge(c.state,closedIA(c)&&c.state==='concluída'):'')+'</div>';
  if(!c)return art(head+'<h2>Ajuda para configurar agentes</h2>'+openHelpIA());
  const finished=closedIA(c),owner=['aguardando assunto','em revisão'].includes(c.state);
  const index=finished?3:c.state==='solicitada'?0:c.state==='em revisão'?2:1;
  const last=c.timeline?.[c.timeline.length-1];
  const title=finished?'Pedido '+c.state.replace(/a$/,'o'):owner?'Com o titular':'Com a equipe Imagine';
  const path='<ol class="stepsIA" aria-label="Progresso do pedido">'+['Pedido','Análise','Revisão',c.state==='cancelada'?'Cancelado':'Conclusão'].map((n,i)=>'<li'+(i===index?' aria-current="step"':'')+'>'+n+'</li>').join('')+'</ol>';
  const note=last?.guide?'<div class="readIA"><strong>Orientação da equipe</strong><p>'+esc(last.guide[2])+'</p></div>':
   last?.reason?'<div class="readIA"><strong>Ajuste solicitado</strong><p>'+esc(s.helpReasons[last.reason])+'</p></div>':'';
  const body='<div class="stackIA">'+head+'<h2>'+esc(helpTopic(c.topic))+'</h2><small>Protocolo '+esc(codeIA(c))+' · Aberto em '+timeIA(c.at)+'</small>'+path+
   '<strong class="ownerIA">'+title+'</strong>'+note+timelineIA(c)+'</div>';
  const decisions=finished?openHelpIA():controlsIA(c);
  const cancel=!finished&&!staff26&&!s.control.stop?'<details><summary>Cancelar a solicitação</summary>'+form('cancelHelp',check('confirm','Cancelar apenas este pedido de ajuda fictício.',1,false,true),'Confirmar cancelamento',{ref:c.id})+'</details>':'';
  const history=archived.length?'<details><summary>Pedidos anteriores ('+archived.length+')</summary>'+archived.slice().reverse().map(timelineIA).join('')+'<small>São exibidos os últimos cinco pedidos encerrados.</small></details>':'';
  return '<section class="assistIA" aria-label="Ajuda de implantação">'+cols(body+'<div class="stackIA decideIA">'+decisions+cancel+history+'</div>')+'</section>';
 }
 function helpShortcutIA(){
  if(!s||staff26||tab==='Configurações'||!s.support||closedIA(s.support))return '';
  return '<div class="rowIA splitIA shortIA"><span><b>Ajuda '+esc(codeIA(s.support))+'</b> · '+esc(s.support.state)+'</span>'+go('Configurações','Acompanhar ajuda')+'</div>';
 }
 function admin(){
  const c=s.control;
  return helpIA()+cols(art('<h2>Empresa de teste</h2><p>'+s.agents.length+' agente(s) · acesso exclusivo do titular</p>'+btnI('stop',c.stop?'Liberar novos testes':'Pausar o laboratório',{value:!c.stop})+btnI('connector',c.connector?'Pausar Conecta':'Retomar Conecta',{value:!c.connector})+'<small>A liberação exige repetir o teste dos agentes pausados.</small>')+
   art('<h2>Modelos profissionais</h2>'+keys(s.jobs).map(job=>`<div class="rowIA splitIA lineIA"><b>${esc(s.jobs[job][0])} · v${s.version}</b>${btnI('job',c.disabled.includes(job)?'Liberar':'Suspender',{job})}</div>`).join('')));
 }
 const panels={'Início':home,'Profissões':jobs,'Meus agentes':agents,'Memória':memory,'Integrações':connect,'Consumo':costs,'Resultados':results,'Atividades':log,'Controles':admin,
 'Configurações':()=>helpIA()+art('<h2>Configurar por conta própria</h2><div class="rowIA">'+go('Meus agentes','Identidade e permissões')+go('Consumo','Limites de IA')+'</div>')};
 function panel(){
  if(!s&&!loading)queueMicrotask(()=>run('read'));
  return `<section id="proIA"><div class="rowIA splitIA"><div><small class="eyebrow">Imagine Agentes · Homologação</small><h1 tabindex="-1">Profissionais digitais</h1></div>${btnI('read','Atualizar')}</div><p>Ambiente de teste · Use somente dados fictícios. Sem cobranças ou envios.</p><div role="navigation" class="tabsIA" aria-label="Profissionais digitais">${tabs().map(k=>`<button type="button" data-ia="tab" data-val="${esc(JSON.stringify({key:k}))}" ${tab===k?'aria-current="page"':''}>${esc(k)}</button>`).join('')}</div>${s?.control.stop?'<p class="noticeIA">Laboratório pausado pela administração.</p>':''}<div role="status" tabindex="-1" class="${message?'noticeIA':''}">${esc(message)}</div>${helpShortcutIA()}${s?panels[tab]():message?'':'Carregando…'}</section>`;
 }
 function paint(){
  if(screen!=='pilotIA')return;
  $('#main').innerHTML=panel();
  $('#proIA .tabsIA [aria-current]')?.scrollIntoView({block:'nearest',inline:'center'});
  const focus=$('#proIA '+(message?'[role=status]':'h1'));focus?.focus({preventScroll:true});
  $('#proIA').scrollIntoView({block:'start'});
 }
 async function run(action,d={}){
  if(loading||busy)return;
  if(['erase','forget','stop','job','connector','revoke'].includes(action)&&!confirm(['erase','forget'].includes(action)?'Excluir este conteúdo e suas versões do teste?':'Confirmar a mudança no laboratório?'))return;
  if(action==='read'&&pending26&&!confirm('Atualizar e descartar edições não salvas?'))return;
  message='';
  if(['tab','edit','learn','correct'].includes(action)){
   if(pending26&&!confirm('Descartar edições não salvas?'))return;
   pending26=false;
   tab=action==='tab'?d.key:action==='edit'?'Profissões':'Memória';
   edit=action==='edit'?(d.id?s.agents[d.id]:d):null;source=action==='correct'?d.ref:null;question=action==='learn'?d.ref:null;
   paint();return;
  }
  loading=true;
  try{
   const res=await rpc26('profissionais',action,d,{v:s?.v||0});
   s=res.lab;message=res.message;pending26=false;
   if(action==='save'){tab='Meus agentes';edit=null}
   if(['source','erase','dismiss','read'].includes(action)){source=null;question=null;edit=null}
   if(action==='pay')tab='Profissões';
   paint();
  }catch(e){
   message=e.message||'Consulte o estado do laboratório.';
   if(screen==='pilotIA'){
    const elm=$('#proIA [role=status]');elm.textContent=message;elm.className='noticeIA';elm.focus();
   }
  }finally{loading=false}
 }
 workViews.pilotIA=panel;
 document.addEventListener('click',e=>{
  const b=e.target.closest('#proIA [data-ia]');if(!b)return;
  e.preventDefault();run(b.dataset.ia,JSON.parse(b.dataset.val));
 },true);
 document.addEventListener('submit',e=>{
  const f=e.target;if(!f.matches('#proIA [data-formia]'))return;
  e.preventDefault();e.stopImmediatePropagation();
  const formdata=new FormData(f),op=f.dataset.formia,obj={...JSON.parse(f.dataset.val),...Object.fromEntries(formdata)};
  for(const name of ['extras','face','threshold','budget','days'])if(name in obj)obj[name]=Number(obj[name]);
  if(op==='budget')obj.cents=Math.round(Number(obj.cents)*100);
  if(op==='save')obj.tools=formdata.getAll('tools');
  if(op==='source')obj.agents=formdata.getAll('agents');
  if(obj.origin==='direto')delete obj.origin;
  for(const k of ['consent','confirm','transfer'])if(k in obj)obj[k]=true;
  run(op,op==='answer'?{ref:obj.ref,values:Object.fromEntries(Object.entries(obj).filter(([k])=>k!=='ref'))}:obj);
 },true);
 document.addEventListener('change',async e=>{
  if(e.target.matches('[data-txtia]')){
   const file=e.target.files[0];if(!file)return;
   if(!/\.txt$/i.test(file.name)||file.size>6000)return notify('Selecione um arquivo TXT de até 6 KB.');
   const content=await file.text();
   if(content.length>1500)return notify('O texto deve ter até 1.500 caracteres.');
   e.target.form.elements.answer.value=content;pending26=true;
  }
 });
 document.addEventListener('input',e=>{if(e.target.closest('#proIA form'))pending26=true});
}
