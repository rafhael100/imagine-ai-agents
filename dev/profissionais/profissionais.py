"""Domínio de homologação do Imagine Agentes. Sem transporte de rede."""
import datetime as dt
import hashlib
import json
import re
import secrets
import sqlite3
import time
import unicodedata
from zoneinfo import ZoneInfo

PLANS = {'individual': ('Individual',1,390), 'equipe': ('Equipe',3,970),
         'maior': ('Operação maior',5,1490), 'escala': ('Escalando a operação',7,1890)}
EXTRA = 290
# Objetivo, método, instrução obrigatória, ferramentas, exemplo de avaliação.
JOBS = {
 'sdr': ('SDR · Pré-vendas','Qualificar um contato e combinar o próximo passo.',
         'Entenda o interesse, a região, a faixa de preço, o perfil e o prazo.',
         'Pergunte uma coisa por vez. Nunca prometa disponibilidade.',
         ['faq','contexto','crm','imoveis'],'Qual é a região de sua preferência?'),
 'vendas': ('Comercial · Vendas','Transformar interesse em proposta para revisão.',
            'Confirme a necessidade, compare alternativas e registre a objeção.',
            'Exija aprovação para desconto ou compromisso.',
            ['faq','contexto','imoveis'],'Qual critério pesa mais na sua decisão?'),
 'atender': ('Atendimento','Resolver dúvidas e encaminhar exceções.',
            'Identifique o assunto, consulte fontes aprovadas e confirme a resolução.',
            'Encaminhe ao responsável se faltar uma fonte válida.',
            ['faq','contexto'],'Sobre qual serviço você gostaria de conversar?'),
 'pos': ('Pós-vendas','Acompanhar a entrega e ajudar nos primeiros passos.',
         'Verifique a entrega, levante pendências e combine o acompanhamento.',
         'Não declare uma entrega sem confirmação do responsável.',
         ['faq','contexto'],'Como foi sua primeira experiência com o serviço?'),
 'satisfacao': ('Satisfação e relacionamento','Identificar pontos de melhoria.',
         'Peça permissão, registre a avaliação e priorize reclamações.',
         'Não envie pesquisas sem consentimento.',
         ['faq','contexto'],'Você gostaria de avaliar o atendimento?')}
NEXT = {'atender':'sdr','sdr':'vendas','vendas':'pos','pos':'satisfacao'}
VERSION = '1.0'
MONTH = ZoneInfo('America/Sao_Paulo')


class Denied(ValueError):
    pass


def need(ok, reason='Confira a etapa, os dados e a permissão.'):
    if not ok:
        raise Denied(reason)


def uid():
    return secrets.token_hex(12)


def sig(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, allow_nan=False).encode()).hexdigest()


def text(s,n=160):
    need(type(s) is str and 0<len(s.strip())<=n)
    need(not re.search(r'(?i)(sk-[a-z0-9_-]{10,}|bearer\s+|senha\s*[:=]|@|\d{9,}|[\x00-\x08\x0b-\x1f])',s),
         'Use somente dados fictícios, sem credenciais, e-mails ou identificadores pessoais.')
    return s.strip()


def number(v,low,high):
    need(type(v) is int and low<=v<=high)
    return v


def norm(s):
    s=unicodedata.normalize('NFKD',s.casefold())
    return ' '.join(re.findall(r'\w+', ''.join(c for c in s if not unicodedata.combining(c))))


def quote(plan,extras):
    need(type(plan) is str and plan in PLANS)
    number(extras,0,20)
    title,seats,monthly=PLANS[plan]
    size=seats+extras
    choices=[(p+max(0,size-k)*EXTRA,max(0,size-k),name) for name,k,p in PLANS.values()]
    best,more,option=min(choices)
    return dict(plan=plan,title=title,seats=size,total=monthly+EXTRA*extras,
                alternative=option,more=more,best=best,extras=extras,version=VERSION)


def start():
    return dict(v=0,order=None,agents={},control={'stop':False,'disabled':[],'connector':True},
                usage={},budget=0,provider=0,enabled=False,threshold=80,faq={},suggestions={},
                cases={},tasks=[],support=None,metrics=dict(local=0,blocked=0,complex=0,
                proposed=0,confirmed=0,human=0,good=0,bad=0),events=[],pending={})


def template(role):
    return sig([VERSION,JOBS[role]])


def profile(state,aid,tool=None):
    a=state['agents'][aid]
    need(not state['control']['stop'] and state['order']['status']=='paid'
         and a['state']=='active' and a['role'] not in state['control']['disabled']
         and a['version']==template(a['role']),'Agente inativo, suspenso ou com versão desatualizada.')
    if tool:
        need(tool in JOBS[a['role']][4] and tool in a['tools'],'Ferramenta não autorizada.')
    return a


def activate(s,op,d,now):
    if op=='order':
        need(not s['order'] or s['order']['status']=='draft','Já existe um pedido de teste confirmado.')
        s['order']=dict(quote(d['plan'],d['extras']),id=uid(),status='draft')
        return 'Simulação salva. Confira a mensalidade antes de aceitar.'
    if op in ('accept','pay'):
        o=s['order']
        need(o and o['id']==d['ref'] and d['confirm'] is True)
        need(o['status']==('draft' if op=='accept' else 'accepted'))
        if op=='pay':
            o.update(status='paid',receipt=uid(),paid=now)
            return 'Pagamento fictício confirmado. Escolha sua primeira profissão.'
        o.update(status='accepted',accepted=now)
        return 'Aceite de demonstração registrado. Falta simular o pagamento.'
    need(s['order'] and s['order']['status']=='paid','Confirme o pedido fictício antes de continuar.')
    if op=='budget':
        s['budget']=number(d['cents'],0,1000000)
        s['threshold']=number(d['threshold'],1,100)
        return 'Teto mensal do simulador atualizado.'
    if op in ('rotate','revoke'):
        s['provider']+=1
        s['enabled']=op=='rotate'
        return 'Conexão fictícia renovada.' if s['enabled'] else 'Gerações bloqueadas. As respostas locais continuam disponíveis.'
    if op=='save':
        role=d['job']
        need(role in JOBS and role not in s['control']['disabled'])
        aid=d.get('id') or uid()
        old=s['agents'].get(aid)
        need((not d.get('id') and len(s['agents'])<s['order']['seats']) or
             (old and old['role']==role and old['state']!='active'),'Confira o limite de vagas ou pause antes de editar.')
        tools=d['tools']
        need(type(tools) is list and set(tools)<=set(JOBS[role][4]))
        need(d['channel']=='lab' and d['face'] in (0,1,2,3) and type(d['face']) is int)
        data={k:text(d[k],120 if k!='goal' else 300) for k in ['name','brand','tone','goal','personality']}
        s['agents'][aid]=dict(data,id=aid,role=role,tools=sorted(set(tools)),face=d['face'],channel='lab',
            version=template(role),revision=(old or {}).get('revision',0)+1,state='draft')
        return 'Configuração salva. Teste esta versão antes de ativar.'
    a=s['agents'][d['id']]
    need(a['revision']==d['revision'])
    if op=='pause':
        need(a['state']=='active')
        a.update(state='paused',revision=a['revision']+1)
        return 'Pausado. A retomada exige novo teste e aprovação.'
    need(a['role'] not in s['control']['disabled'] and a['version']==template(a['role']))
    if op=='test':
        need(a['state'] in ('draft','paused','tested'))
        first=JOBS[a['role']][5]
        greeting='Olá' if norm(a['tone'])!='formal' else 'Boas-vindas'
        a.update(state='tested',preview=f"{greeting}! Sou {a['name']}, da {a['brand']}. {first}",
                 sample=uid(),until=now+1800)
        return 'Teste local pronto. Confira o roteiro e as ferramentas.'
    need(op=='activate' and a['state']=='tested' and a['sample']==d['sample'] and a['until']>now and d['confirm'] is True)
    a.update(state='active',activated=now)
    return 'Agente ativo apenas no laboratório.'


# Roteiros locais. Nenhum dado de conversas ou instrução livre passa à equipe.
GUIDES = {
    'perfil': ('Identidade e permissões', 'Meus agentes',
               'Abra o agente de teste e confira o nome, o objetivo e as ferramentas permitidas. '
               'Teste a versão e leia a prévia antes de decidir se deseja ativá-la.'),
    'memoria': ('Respostas locais', 'Memória',
                'Escolha um agente ativo com respostas locais. Cadastre uma pergunta estável, '
                'a resposta e a fonte. Após revisar e aprovar, repita a pergunta e confira “0 chamadas”.'),
    'crm': ('Qualificação no CRM fictício', 'Integrações',
            'Escolha um SDR ativo com CRM fictício. Use uma referência de teste inédita e confira '
            'o consentimento antes da qualificação. Se o retorno se perder, consulte o protocolo sem reenviar.'),
    'limite': ('Limite de consumo', 'Consumo',
               'Confira o teto e o saldo do simulador. O limite zero impede novas gerações. '
               'As respostas locais aprovadas continuam disponíveis mesmo com a simulação desligada.'),
}
REASONS = {'passo':'Não encontrei a opção', 'teste':'O resultado foi diferente', 'tema':'Preciso de outro assunto'}
HINTS = {
    'perfil': ('Em Profissionais, escolha Meus agentes. Se ainda não houver um agente, comece em Profissões.',
               'Confira se a versão testada ainda é a atual. Se o perfil mudou, teste outra vez antes de aprovar.'),
    'memoria': ('Em Profissionais, abra Memória e procure Ensinar uma resposta. Essa tela exige um agente ativo com acesso às respostas locais.',
                'Confira a validade, o agente autorizado e se a pergunta é uma variante aprovada. Valores e dados variáveis exigem uma fonte atual.'),
    'crm': ('Em Profissionais, abra Integrações e procure Receber lead de teste. É necessário um SDR ativo com a ferramenta de CRM.',
            'Confira a referência e o estado do recibo. Um retorno incerto não autoriza outro envio. Consulte o protocolo.'),
    'limite': ('Em Profissionais, abra Consumo. O titular encontra o campo de teto em Controle do titular.',
               'Verifique se o simulador está ligado, se o teto é maior que zero e se há saldo no mês. Respostas locais não consomem saldo.'),
}


def guide_for(case,topic):
    guide=list(GUIDES[topic])
    for event in reversed(case.get('timeline',[])):
        if event['op']=='guide':break
        if event.get('topic')==topic and event.get('reason') in ('passo','teste'):
            guide[2]=HINTS[topic][int(event['reason']=='teste')]
            break
    return guide


FINAL_HELP = ('concluída', 'cancelada')
# Operação -> papel da equipe, etapas válidas, destino e campos específicos.
HELP_MOVES = {
    'support': (True, ('solicitada',), 'em análise', ()),
    'askTopic': (True, ('em análise',), 'aguardando assunto', ()),
    'setTopic': (False, ('aguardando assunto',), 'em análise', ('topic',)),
    'guide': (True, ('em análise',), 'em revisão', ('topic','confirm')),
    'adjustGuide': (False, ('em revisão',), 'em análise', ('reason','topic')),
    'finishGuide': (False, ('em revisão',), 'concluída', ('confirm',)),
    'cancelHelp': (False, ('solicitada','em análise','aguardando assunto','em revisão'), 'cancelada', ('confirm',))
}


def assistance(s,staff,op,d,now):
    need(not s['control']['stop'], 'O laboratório está pausado. Consulte o histórico.')
    need(s['order'] and s['order']['status']=='paid', 'Confirme primeiro o pagamento fictício.')
    case=s['support']
    if op=='help':
        need(not staff and (not case or case['state'] in FINAL_HELP), 'Confira o pedido de ajuda em andamento.')
        need(not d or (set(d)=={'topic'} and type(d['topic']) is str and d['topic'] in GUIDES))
        if case:
            s['closedHelp']=(s.get('closedHelp',[])+[case])[-5:]
        case=s['support']=dict(id=uid(),state='solicitada',at=now,topic=d.get('topic'),timeline=[])
    else:
        is_team,allowed,next_state,fields=HELP_MOVES[op]
        need(staff is is_team and case and case['state'] in allowed, 'Esta etapa não está disponível para o seu perfil.')
        # A versão anterior enviava a análise inicial sem campos e validava a revisão global.
        need((op=='support' and not d) or (set(d)=={'ref',*fields} and d['ref']==case['id']),
             'Atualize a tela e confira o protocolo.')
        if 'confirm' in fields:need(d['confirm'] is True, 'Confirme a decisão para continuar.')
        if 'topic' in fields:
            need(type(d['topic']) is str and d['topic'] in GUIDES)
            if op=='guide':
                need(not case.get('topic') or case['topic']==d['topic'], 'Confirme o assunto com o titular.')
            if op=='adjustGuide':
                need(type(d['reason']) is str and d['reason'] in REASONS)
                need((d['topic']!=case.get('topic'))==(d['reason']=='tema'),
                     'Selecione outro assunto apenas se precisar mudar de tema.')
            case['topic']=d['topic']
        if 'timeline' not in case:
            # Pedido v2. A data de entrada é conhecida, a de análise pode já ter saído do log.
            case['timeline']=[dict(op='help',at=case['at'],who='Titular')]
            if case['state']=='em análise':
                case['timeline'].append(dict(op='support',at=None,who='Imagine'))
        case['state']=next_state
    log=dict(op=op,at=now,who='Imagine' if staff else 'Titular')
    if case.get('topic'):log['topic']=case['topic']
    if op=='adjustGuide':log['reason']=d['reason']
    if op=='guide':
        # Conservar o texto revisado mesmo que o catálogo mude depois.
        log['guide']=guide_for(case,case['topic'])
    case['timeline']=(case['timeline']+[log])[-24:]
    case['updated']=now
    return {'help':'Pedido de teste registrado. Acompanhe por aqui.',
            'support':'Análise iniciada. Confira o assunto da solicitação.',
            'askTopic':'Aguardando o titular indicar o assunto.',
            'setTopic':'Assunto confirmado. A equipe já pode revisar.',
            'guide':'Orientação disponível para revisão do titular no laboratório.',
            'adjustGuide':'Ajuste solicitado. O protocolo continua aberto.',
            'finishGuide':'Ajuda concluída pelo titular. Nenhum agente foi ativado por esta ação.',
            'cancelHelp':'Pedido de ajuda cancelado. Seu plano e seus agentes continuam iguais.'}[op]


def administer(s,op,d):
    c=s['control']
    if op=='job':
        role=d['job']
        need(role in JOBS)
        if role in c['disabled']:c['disabled'].remove(role)
        else:c['disabled'].append(role)
    else:
        need(op in ('stop','connector') and type(d['value']) is bool)
        c[op]=d['value']
    if op in ('stop','job','connector'):
        for a in s['agents'].values():
            if (c['stop'] or a['role'] in c['disabled']) and a['state'] in ('active','tested'):
                a.update(state='paused',revision=a['revision']+1)
        for case in s['cases'].values():
            if case['state']=='review':case['state']='cancelled'
    return 'Controle registrado no laboratório.'


def view(s,staff,now):
    data={k:s[k] for k in ('v','metrics','control','support','budget','enabled','threshold','usage')}
    data.update(plans=PLANS,jobs=JOBS,version=VERSION,month=dt.datetime.fromtimestamp(now,MONTH).strftime('%Y-%m'),
                extra=EXTRA,events=s['events'][-25:][::-1])
    data.update(helpGuides=GUIDES,helpReasons=REASONS,closedHelp=s.get('closedHelp',[]))
    if staff:
        if s['support'] and s['support']['state']=='em análise':
            data['readyGuides']={key:guide_for(s['support'],key) for key in GUIDES}
        data.update(agents=[{'role':a['role'],'state':a['state'],'revision':a['revision']} for a in s['agents'].values()])
    else:
        data.update({k:s[k] for k in ('agents','order','faq','suggestions','cases','tasks','provider')})
        data['last']=s.get('last')
    return data


def request(db,scope,staff,op,d,revision,request_id,now=None):
    need(len(scope)==2 and all(isinstance(x,str) and x for x in scope))
    need(type(d) is dict and type(op) is str and type(staff) is bool)
    need(type(request_id) is str and re.fullmatch('[a-f0-9]{32}',request_id))
    need(type(revision) is int and len(json.dumps(d))<24000)
    now=int(time.time()) if now is None else now
    db.execute('pragma secure_delete=on')
    with db:
        db.execute('begin immediate')
        db.execute('create table if not exists lab_v1 (tenant text, holder text, doc text not null, primary key(tenant,holder))')
        row=db.execute('select doc from lab_v1 where tenant=? and holder=?',scope).fetchone()
        s=json.loads(row[0]) if row else start()
        changed=expire(s,now)
        if db.execute("select 1 from sqlite_master where type='table' and name='crm_fixture'").fetchone():
            db.execute('delete from crm_fixture where org=? and holder=? and until<=?',(*scope,now))
        msg=''
        if op!='read':
            event=sig([op,d,staff])
            prior=s['pending'].get(request_id)
            if prior:
                need(prior==event,'Pedido repetido com dados diferentes.')
                msg='Operação já registrada.'
            else:
                need(revision==s['v'],'A versão mudou. Reabra o laboratório para conferir.')
                if op=='help' or op in HELP_MOVES:msg=assistance(s,staff,op,d,now)
                elif staff:msg=administer(s,op,d)
                elif op in ('order','accept','pay','save','test','activate','pause','budget','rotate','revoke'):
                    need(not s['control']['stop'] or op in ('pause','revoke'))
                    msg=activate(s,op,d,now)
                else:
                    need(not s['control']['stop'] or op in ('erase','forget','suspend'))
                    msg=operate(s,op,d,now,scope,db)
                changed=True
                s['v']+=1
                s['pending'][request_id]=event
                if len(s['pending'])>200:del s['pending'][next(iter(s['pending']))]
                s['events']=(s['events']+[dict(at=now,op=op,version=s['v'],who='Imagine' if staff else 'Titular',
                    ref=request_id[:8],result=(s['cases'].get(d.get('ref'),{}).get('state','') if type(d.get('ref')) is str else ''))])[-300:]
        if changed:
            doc=json.dumps(s,ensure_ascii=False)
            need(len(doc.encode())<3000000,'Capacidade do laboratório atingida.')
            db.execute('insert or replace into lab_v1 values(?,?,?)',(*scope,doc))
        return dict(lab=view(s,staff,now),message=msg)



FIELDS=('interest','area','budget','features','when')
PROMPTS=('Você quer comprar ou alugar?', 'Em que bairro procura?', 'Qual é a faixa de valor?',
         'Quais características são essenciais?', 'Para quando planeja a mudança?')
LISTINGS=[('AP-12','Aldeota',450000,'2 quartos e varanda'),('AP-17','Centro',315000,'2 quartos')]


class Conecta:
    """Contrato CRM v1 local. Só o adaptador pode confirmar um efeito no sistema fictício."""
    def __init__(self,db,scope):
        self.db,self.scope=db,tuple(scope)
        db.execute('''create table if not exists crm_fixture(org text,holder text,event text,
            source text,receipt text,until integer,primary key(org,holder,event))''')

    def seed(self,ref,consent,now):
        need(type(consent) is bool and type(ref) is str and re.fullmatch('DEMO-[0-9]{1,8}',ref))
        row={'version':1,'kind':'lead.created','event':ref,'allow':consent,'purpose':'imoveis','channel':'lab'}
        old=self.db.execute('select source from crm_fixture where org=? and holder=? and event=?',
                            (*self.scope,ref)).fetchone()
        if old:
            need(json.loads(old[0])==row,'Evento divergente. Confira o consentimento e use outra referência fictícia.')
        else:
            self.db.execute('insert into crm_fixture values(?,?,?,?,null,?)',
                            (*self.scope,ref,json.dumps(row),now+86400))
        return row

    def read(self,ref,now):
        r=self.db.execute('select source,receipt from crm_fixture where org=? and holder=? and event=? and until>?',
                          (*self.scope,ref,now)).fetchone()
        need(r,'Evento de outra empresa, ausente ou expirado.')
        row=json.loads(r[0])
        need(row==dict(version=1,kind='lead.created',event=ref,allow=True,purpose='imoveis',channel='lab'),
             'Sem consentimento de contato. Nenhuma mensagem foi enviada.')
        return json.loads(r[1]) if r[1] else None

    def confirm(self,case,mode,now):
        ref=case['ref']
        receipt=self.read(ref,now)
        key=case['digest']
        if mode=='check':
            need(receipt and receipt['key']==key,'Não houve confirmação. Revise no CRM antes de qualquer nova tentativa.')
            return receipt
        need(not receipt and mode in ('ok','fail','lost'))
        if mode=='fail':return None
        receipt=dict(key=key,protocol=uid(),opportunity='Qualificada',owner='Corretor de teste',
                     summary=case['summary'],next=case['next'],at=now)
        cur=self.db.execute('update crm_fixture set receipt=? where org=? and holder=? and event=? and receipt is null',
                            (json.dumps(receipt),*self.scope,ref))
        need(cur.rowcount==1)
        return receipt if mode=='ok' else None


def expire(s,now):
    remove=[k for k,c in s['cases'].items() if c['expires']<=now]
    for k in remove:del s['cases'][k]
    if remove:s['tasks']=[t for t in s['tasks'] if t['case'] not in remove]
    expired=[k for k,v in s['suggestions'].items() if v['until']<=now]
    for k in expired:del s['suggestions'][k]
    return bool(remove or expired)


def qualify(s,c,agent,values,now):
    need(type(values) is dict and set(values)<=set(FIELDS) and c['state']=='interview')
    for k,v in values.items():
        if v:c['facts'][k]=number(v,1,100000000) if k=='budget' else text(v,90)
    facts=c['facts']
    for k,q in zip(FIELDS,PROMPTS):
        if k not in facts:
            c['question']=q
            return q
    results=[]
    if 'imoveis' in agent['tools'] and norm(facts['interest']) in ['comprar','compra']:
        results=[code for code,area,cost,features in LISTINGS if norm(facts['area'])==norm(area)
                 and cost<=facts['budget'] and norm(facts['features']) in norm(features)]
    c['summary']=' · '.join([facts['interest'],facts['area'],'R$ '+str(facts['budget']),facts['features'],facts['when']])
    c.update(state='review',listings=results,until=now+1800,question='',
             **{'next':'Validar opções com o corretor' if results else 'Pedir ao corretor uma busca personalizada'})
    c['digest']=sig([c['ref'],c['facts'],c['next'],agent['version'],agent['revision'],c['until']])
    s['metrics']['proposed']+=1
    c['fit']='Possível correspondência' if results else 'Revisão do corretor'
    return 'Revise a qualificação antes de atualizar o CRM de teste.'


def operate(s,op,d,now,scope,db):
    if op in ('source','publish','suspend','erase','restore','ask','score','dismiss'):
        return knowledge(s,op,d,now)
    need(op in ('forget','new','transfer','answer','reject','human','confirm','reconcile'))
    crm=Conecta(db,scope)
    ref=d['ref']
    if op=='forget':
        need(ref in s['cases'])
        del s['cases'][ref]
        s['tasks']=[t for t in s['tasks'] if t['case']!=ref]
        # The source keeps its own idempotency receipt without the deleted summary.
        db.execute("update crm_fixture set receipt=? where org=? and holder=? and event=?",
                   (json.dumps({'erased':True}),*scope,ref))
        return 'Contexto removido. A referência fica bloqueada durante a retenção de teste.'
    need(s['control']['connector'],'O conector está pausado.')
    if op=='new':
        a=profile(s,d['agent'],'crm')
        need(a['role']=='sdr')
        crm.seed(ref,d['consent'],now)
        current=crm.read(ref,now)
        if ref in s['cases']:return 'Evento repetido. O atendimento já existe.'
        need(not current and len(s['cases'])<50)
        s['cases'][ref]=dict(ref=ref,agent=a['id'],revision=a['revision'],expires=now+86400,
            state='interview',question=PROMPTS[0],facts={},assignee=a['id'],version=a['revision'])
        if d.get('origin'):
            origin=profile(s,d['origin'],'contexto')
            need(origin['role']=='atender' and 'contexto' in a['tools'] and d.get('transfer') is True,
                 'Confirme a transferência de Atendimento ao SDR.')
            s['tasks'].append(dict(case=ref,target=a['id'],at=now,task='Atendimento → SDR · qualificar oportunidade'))
        return f"{a['name']} · "+PROMPTS[0]
    c=s['cases'][ref]
    if op=='human':
        need(c['assignee']!='human' and c['state']!='unknown','Consulte o protocolo de entrega antes de transferir.')
        c['assignee']='human'
        if c['state']!='confirmed':c['state']='cancelled'
        s['metrics']['human']+=1
        s['tasks'].append(dict(case=ref,target='human',at=now,task='Revisar atendimento'))
        return 'Aguardando revisão humana no laboratório.'
    if op=='transfer':
        need(c['state']=='confirmed' and d['confirm'] is True)
        source=profile(s,c['assignee'],'contexto')
        dest=profile(s,d['agent'],'contexto')
        need(source['revision']==c['version'] and NEXT.get(source['role'])==dest['role'])
        c.update(assignee=dest['id'],version=dest['revision'])
        s['tasks'].append(dict(case=ref,target=dest['id'],at=now,task=JOBS[dest['role']][1],
                               area=c['facts']['area'],intent=c['facts']['interest']))
        return 'Tarefa transferida com região e interesse. Histórico de conversa preservado na origem.'
    a=profile(s,c['agent'],'crm')
    need(c['revision']==a['revision'] and c['assignee']==a['id'])
    crm.read(ref,now)
    if op=='answer':return qualify(s,c,a,d['values'],now)
    if op=='reject':
        need(c['state']=='review')
        c['state']='cancelled'
        return 'Atualização recusada. Sem encaminhamento.'
    need(op in ('confirm','reconcile') and d['digest']==c['digest'])
    if op=='confirm':
        need(c['state']=='review' and c['until']>now and d['confirm'] is True and d['mode'] in ('ok','lost','fail'))
        c.update(approved=now,state='approved')
        mode=d['mode']
    else:
        need(c['state']=='unknown')
        mode='check'
    received=crm.confirm(c,mode,now)
    if received:
        c.update(state='confirmed',receipt=received['protocol'],confirmed=now)
        s['metrics']['confirmed']+=1
        return 'CRM de teste confirmou a atualização e o encaminhamento ao corretor.'
    c['state']='unknown' if mode=='lost' else 'failed'
    s['metrics']['blocked']+=1
    return 'Resultado incerto. Consulte o protocolo sem reenviar.' if mode=='lost' else 'Falha antes da atualização. Sem encaminhamento.'


CURRENT=re.compile(r'\b(?:precos?|valor(?:es)?|custa|custam|custos?|estoque|saldo|pagamento|contrato|agenda|agendar|disponivel|disponibilidade|desconto|prazo|pedido|fatura|garantia|pix|senha|cancelar|pagamento|promocao|hoje|aluguel|quanto|financeiro|parcelas?|renda|situacao|status|orcamento|cpf|rg|saude|diagnostico|cartao|vagas?|reservar|reembolso|telefone|endereco|cadastro|entrega)\b')


def static_only(q):
    return not (CURRENT.search(norm(q)) or re.search(r'\d|\$|%|https?://',q,re.I))


def meter(s,agent,now):
    need(s['enabled'],'Sem conexão fictícia. Use a memória aprovada ou renove o simulador.')
    month=dt.datetime.fromtimestamp(now,MONTH).strftime('%Y-%m')
    item=s['usage'].setdefault(month,dict(spent=0,count=0,byAgent={},reserved=0,alerts=[]))
    # Centavos de dólar inteiramente fictícios, apenas para a validação do teto.
    estimate=5
    if item['spent']+item['reserved']+estimate>s['budget']:
        s['metrics']['blocked']+=1
        if item['spent']>=s['budget'] and 100 not in item['alerts']:item['alerts'].append(100)
        return 'Geração pausada. O custo estimado excede o saldo de teste. Use uma resposta local.'
    item['reserved']+=estimate
    # No external I/O. Debit is settled atomically inside the test transaction.
    item['spent']+=estimate
    item['reserved']-=estimate
    item['count']+=1
    item['byAgent'][agent]=item['byAgent'].get(agent,0)+estimate
    for edge in [s['threshold'],90,100]:
        if item['spent']*100>=s['budget']*edge and edge not in item['alerts']:item['alerts'].append(edge)
    s['metrics']['complex']+=1
    return 'Geração simulada · US$ 0,05 de teste. Sugestão para revisão humana. Nenhuma consulta externa.'


def knowledge(s,op,d,now):
    if op=='score':
        old=s.get('last')
        need(old and old['key']==d['ref'] and d['value'] in ('good','bad'))
        s['metrics'][d['value']]+=1
        del s['last']
        return 'Avaliação registrada.'
    if op=='dismiss':
        need(d['ref'] in s['suggestions'])
        del s['suggestions'][d['ref']]
        return 'Sugestão descartada.'
    if op=='ask':
        a=profile(s,d['agent'],'faq')
        q=text(d['question'],240)
        name=norm(q)
        need(name and d['mode'] in ('local','simulate'))
        s.pop('last',None)
        if not static_only(q):
            s['metrics']['blocked']+=1
            return 'Consulte a fonte oficial atual ou um responsável. A memória não confirma esse assunto.'
        hits=[(k,x) for k,x in s['faq'].items() if x['state']=='published' and x['until']>now
              and a['id'] in x['agents'] and name in x['variants']]
        if len(hits)==1:
            k,entry=hits[0]
            s['metrics']['local']+=1
            s['last']={'key':uid(),'id':k,'v':entry['v']}
            return f"Local · {entry['answer']} · {entry['source']} · v{entry['v']} · 0 chamadas"
        if hits:
            s['metrics']['blocked']+=1
            return 'Há fontes conflitantes. Revise as respostas antes de reutilizar.'
        k=sig([name,a['id']])[:24]
        if k not in s['suggestions'] and len(s['suggestions'])<80:
            s['suggestions'][k]=dict(q=q,count=0,agent=a['id'],until=now+86400)
        if k in s['suggestions']:s['suggestions'][k]['count']+=1
        if d['mode']=='simulate':return meter(s,a['id'],now)
        return 'Sem resposta publicada para este agente. Revise a sugestão ou solicite uma simulação.'
    ref=d.get('ref')
    item=s['faq'].get(ref)
    if op=='source':
        need((not ref and len(s['faq'])<40) or (item and item['v']==d['v']))
        q=text(d['question'],240)
        response=text(d['answer'],1500)
        roles=d['agents']
        need(type(roles) is list and 0<len(roles)<=len(s['agents']))
        for aid in roles:profile(s,aid,'faq')
        variants=[q]+[text(a,240) for a in d.get('alternatives','').splitlines() if a.strip()]
        need(len(variants)<=6 and all(norm(x) and static_only(x) for x in variants+[response]),
             'Use uma resposta estável. Para informações variáveis, consulte o sistema responsável.')
        before=(item or {}).get('history',[])
        if item and item['state'] in ('published','paused'):
            before=(before+[{k:v for k,v in item.items() if k!='history'}])[-4:]
        if d.get('suggestion'):
            suggestion=s['suggestions'][d['suggestion']]
            need(suggestion['agent'] in roles)
            del s['suggestions'][d['suggestion']]
        ref=ref or uid()
        s['faq'][ref]=dict(q=q,answer=response,variants=sorted(set(map(norm,variants))),
                source=text(d['source']),agents=sorted(set(roles)),state='draft',v=1+(item or {}).get('v',0),
                history=before,until=now+number(d['days'],1,90)*86400)
        s.pop('last',None)
        return 'Rascunho salvo. Revise a fonte, as variantes e os agentes autorizados.'
    need(item and item['v']==d['v'] and d['confirm'] is True)
    s.pop('last',None)
    if op=='erase':
        del s['faq'][ref]
        s['suggestions']={k:r for k,r in s['suggestions'].items() if norm(r['q']) not in item['variants']}
        return 'Fonte e versões excluídas do laboratório.'
    if op=='suspend':
        need(item['state']=='published')
        item['state']='paused'
        return 'Resposta suspensa.'
    if op=='restore':
        need(item['history'])
        prev=item['history'].pop()
        prev.update(state='draft',v=item['v']+1,history=item['history'])
        s['faq'][ref]=prev
        return 'Versão anterior recuperada para nova revisão.'
    need(op=='publish' and item['state'] in ('draft','paused') and item['until']>now)
    for aid in item['agents']:profile(s,aid,'faq')
    for key,r in s['faq'].items():
        if key!=ref and r['state']=='published' and r['until']>now and set(r['agents'])&set(item['agents']):
            need(not set(item['variants'])&set(r['variants']),'Já existe resposta vigente para uma destas perguntas.')
    item.update(state='published',approved=now)
    # Somente a fila dos agentes e das perguntas cobertas por esta versão.
    s['suggestions'] = {
        key: row for key, row in s['suggestions'].items()
        if row['agent'] not in item['agents'] or norm(row['q']) not in item['variants']
    }
    return 'Aprovada para uso local pelos agentes escolhidos.'
