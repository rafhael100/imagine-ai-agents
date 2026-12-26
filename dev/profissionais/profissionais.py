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
                crm={},cases={},tasks=[],support=None,metrics=dict(local=0,blocked=0,complex=0,
                proposed=0,confirmed=0,human=0,good=0,bad=0),events=[],pending={},config=[])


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
    if op=='help':
        need(not s['support'])
        s['support']=dict(id=uid(),state='solicitada',at=now)
        return 'Solicitação de implantação registrada no laboratório, sem cobrança.'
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


def administer(s,op,d):
    c=s['control']
    if op=='support':
        need(s['support'] and s['support']['state']=='solicitada')
        s['support']['state']='em análise'
    elif op=='job':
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
    if staff:
        data.update(agents=[{'role':a['role'],'state':a['state'],'revision':a['revision']} for a in s['agents'].values()])
    else:
        data.update({k:s[k] for k in ('agents','order','faq','suggestions','cases','tasks','provider')})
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
        msg=''
        if op!='read':
            event=sig([op,d,staff])
            prior=s['pending'].get(request_id)
            if prior:
                need(prior==event,'Pedido repetido com dados diferentes.')
                msg='Operação já registrada.'
            else:
                need(revision==s['v'],'A versão mudou. Reabra o laboratório para conferir.')
                if staff:msg=administer(s,op,d)
                elif op in ('order','accept','pay','save','test','activate','pause','budget','rotate','revoke','help'):
                    need(not s['control']['stop'] or op in ('pause','revoke'))
                    msg=activate(s,op,d,now)
                else:
                    need(not s['control']['stop'] or op in ('erase','forget','suspend'))
                    msg=operate(s,op,d,now,scope)
                changed=True
                s['v']+=1
                s['pending'][request_id]=event
                if len(s['pending'])>200:del s['pending'][next(iter(s['pending']))]
                s['events']=(s['events']+[dict(at=now,op=op,version=s['v'],who='Imagine' if staff else 'Titular',
                    ref=request_id[:8])])[-300:]
        if changed:
            doc=json.dumps(s,ensure_ascii=False)
            need(len(doc.encode())<3000000,'Capacidade do laboratório atingida.')
            db.execute('insert or replace into lab_v1 values(?,?,?)',(*scope,doc))
        return dict(lab=view(s,staff,now),message=msg)


def expire(s,now):
    return False


def operate(s,op,d,now,scope):
    raise Denied('Operação indisponível.')
