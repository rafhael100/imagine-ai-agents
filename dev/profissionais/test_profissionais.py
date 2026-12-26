import unittest, sqlite3, secrets, concurrent.futures, tempfile
from profissionais import Denied, request, quote


class Fixture(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.scope=('empresa-a','titular')
        self.now=1800000000
        self.state=self.send('read')
    def send(self,op,staff=False,**data):
        r=request(self.db,self.scope,staff,op,data,getattr(self,'state',{}).get('v',0),secrets.token_hex(16),self.now)
        self.state=r['lab']
        self.message=r['message']
        return self.state
    def buy(self,p='equipe'):
        o=self.send('order',plan=p,extras=0)['order']
        for op in ['accept','pay']:self.send(op,ref=o['id'],confirm=True)
    def agent(self,role='sdr',tools=None):
        self.send('save',job=role,tools=tools if tools is not None else self.state['jobs'][role][4],
                  channel='lab',face=1,name='Teste',brand='Empresa fictícia',tone='formal',goal='Acompanhar',personality='Gentil')
        k=list(self.state['agents'])[-1]
        a=self.send('test',id=k,revision=1)['agents'][k]
        self.send('activate',id=k,revision=1,sample=a['sample'],confirm=True)
        return k


class Onboarding(Fixture):
    def test_prices(self):
        for p,v in zip(['individual','equipe','maior','escala'],[390,970,1490,1890]):
            self.assertEqual(quote(p,1)['total'],v+290)
        self.assertEqual(quote('equipe',2)['best'],1490)
        self.assertRaises(Denied,quote,'individual',-1)
    def test_consent_and_slots(self):
        self.buy('individual')
        a=self.agent()
        self.assertRaises(Denied,self.agent)
        self.assertRaises(Denied,self.send,'order',plan='maior',extras=0)
        self.send('pause',id=a,revision=1)
        self.assertRaises(Denied,self.send,'activate',id=a,revision=2,sample='old',confirm=True)
        self.send('test',id=a,revision=2)
        self.now+=2000
        self.assertRaises(Denied,self.send,'activate',id=a,revision=2,sample=self.state['agents'][a]['sample'],confirm=True)
    def test_roles(self):
        self.buy()
        self.agent()
        self.assertRaises(Denied,self.send,'stop',value=True)
        self.assertRaises(Denied,self.send,'rotate',True)
        a=self.send('stop',True,value=True)
        self.assertNotIn('brand',a['agents'][0])
        self.assertEqual(a['agents'][0]['state'],'paused')
        self.assertFalse(request(self.db,('outra','titular'),False,'read',{},0,'f'*32)['lab']['agents'])
    def test_idempotency(self):
        args=(self.db,self.scope,False,'order',dict(plan='individual',extras=0),0)
        a=request(*args,'a'*32)
        self.assertEqual(request(*args,'a'*32)['lab'],a['lab'])
        self.assertRaises(Denied,request,*args,'b'*32)


class Sales(Fixture):
    def setUp(self):
        super().setUp()
        self.buy()
        self.a=self.agent()
        self.ref='DEMO-7'
    def lead(self):
        self.send('new',ref=self.ref,agent=self.a,consent=True)
        self.send('answer',ref=self.ref,values={'interest':'Comprar'})
        self.assertIn('bairro',self.message)
        return self.send('answer',ref=self.ref,values=dict(area='Aldeota',budget=500000,features='2 quartos',when='Julho'))['cases'][self.ref]
    def test_owner(self):
        from profissionais import Conecta
        self.assertRaises(Denied,self.send,'new',agent=self.a,ref=self.ref,consent=False)
        case=self.lead()
        self.assertEqual(case['listings'],['AP-12'])
        self.assertRaises(Denied,Conecta(self.db,('empresa-b','titular')).read,self.ref,self.now)
        self.send('new',ref=self.ref,agent=self.a,consent=True)
        self.assertIn('repetido',self.message)
        self.assertRaises(Denied,self.send,'confirm',ref=self.ref,digest=case['digest'],confirm=False,mode='ok')
        self.send('confirm',ref=self.ref,digest=case['digest'],confirm=True,mode='lost')
        self.assertEqual(self.state['cases'][self.ref]['state'],'unknown')
        self.assertRaises(Denied,self.send,'confirm',ref=self.ref,digest=case['digest'],confirm=True,mode='ok')
        self.send('reconcile',ref=self.ref,digest=case['digest'])
        self.assertRaises(Denied,self.send,'reconcile',ref=self.ref,digest=case['digest'])
        self.assertEqual(self.state['metrics']['confirmed'],1)
        other=self.agent('vendas')
        last=self.agent('pos')
        self.assertRaises(Denied,self.send,'transfer',ref=self.ref,agent=last,confirm=True)
        self.send('transfer',ref=self.ref,agent=other,confirm=True)
        self.send('transfer',ref=self.ref,agent=last,confirm=True)
        self.assertNotIn('budget',self.state['tasks'][0])
        self.send('human',ref=self.ref)
        self.send('forget',ref=self.ref)
        self.assertFalse(self.state['tasks'])
        self.assertRaises(Denied,self.send,'new',ref=self.ref,agent=self.a,consent=True)
    def test_failure(self):
        c=self.lead()
        self.send('confirm',ref=self.ref,digest=c['digest'],confirm=True,mode='fail')
        self.assertEqual(self.state['cases'][self.ref]['state'],'failed')
        self.assertFalse(self.state['metrics']['confirmed'])
    def test_expire(self):
        c=self.lead()
        self.now+=1801
        self.assertRaises(Denied,self.send,'confirm',ref=self.ref,digest=c['digest'],confirm=True,mode='ok')
        self.now+=86400
        self.assertFalse(self.send('read')['cases'])


class Memory(Fixture):
    def setUp(self):
        super().setUp()
        self.buy()
        self.a=self.agent()
        self.q='Como funciona a visita?'
        self.doc=dict(question=self.q,answer='A visita é acompanhada.',source='Guia interno',days=1,
                      agents=[self.a],alternatives='Como ocorre a visita')
    def ask(self,q,mode='local'):
        self.send('ask',agent=self.a,question=q,mode=mode)
        return self.message
    def test_review(self):
        for i in range(2):self.ask(self.q)
        k=list(self.state['suggestions'])[0]
        self.assertEqual(self.state['suggestions'][k]['count'],2)
        self.send('source',**self.doc,suggestion=k)
        ref=list(self.state['faq'])[0]
        self.assertNotIn('Local ·',self.ask(self.q))
        self.send('publish',ref=ref,v=1,confirm=True)
        self.assertIn('0 chamadas',self.ask('COMO OCORRE A VISITA?','simulate'))
        self.assertFalse(self.state['usage'])
        self.send('score',ref=self.state['last']['key'],value='good')
        self.assertIn('oficial',self.ask('Qual o preço?','simulate'))
        self.assertRaises(Denied,self.send,'source',**dict(self.doc,answer='Hoje custa R$ 80'))
        other=self.agent('atender')
        self.send('ask',agent=other,question=self.q,mode='local')
        self.assertNotIn('Local ·',self.message)
        self.send('source',**dict(self.doc,answer='Consulte a equipe.'),ref=ref,v=1)
        self.assertNotIn('Local ·',self.ask(self.q))
        self.send('restore',ref=ref,v=2,confirm=True)
        self.send('publish',ref=ref,v=3,confirm=True)
        self.assertIn('acompanhada',self.ask(self.q))
        self.send('suspend',ref=ref,v=3,confirm=True)
        self.assertNotIn('Local ·',self.ask(self.q))
        self.send('erase',ref=ref,v=3,confirm=True)
        self.assertFalse(self.state['faq'])
    def test_budget(self):
        self.send('budget',cents=5,threshold=80)
        self.send('rotate')
        self.assertIn('simulada',self.ask(self.q,'simulate'))
        self.assertIn('pausada',self.ask(self.q,'simulate'))
        self.assertEqual(self.state['usage'][self.state['month']]['spent'],5)
        self.send('revoke')
        self.assertRaises(Denied,self.ask,self.q,'simulate')
        self.now+=32*86400
        self.send('rotate')
        self.assertIn('simulada',self.ask(self.q,'simulate'))
        self.assertNotIn('token',str(self.state['events']))


class Resilience(Fixture):
    def test_concurrent(self):
        with tempfile.TemporaryDirectory() as temp:
            def write(_):
                db=sqlite3.connect(temp+'/fixture')
                try:
                    return request(db,self.scope,False,'order',dict(plan='individual',extras=0),0,'c'*32)['lab']['order']['id']
                finally:db.close()
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                self.assertEqual(len(set(pool.map(write,range(8)))),1)
    def test_handoff(self):
        self.buy()
        a=self.agent('atender')
        b=self.agent('sdr')
        args=dict(agent=b,origin=a,ref='DEMO-8',consent=True)
        self.assertRaises(Denied,self.send,'new',**args,transfer=False)
        self.send('new',**args,transfer=True)
        self.assertEqual(len(self.state['tasks']),1)
        self.send('connector',True,value=False)
        self.assertRaises(Denied,self.send,'answer',ref='DEMO-8',values=dict(area='Centro'))
    def test_stale(self):
        self.buy()
        a=self.agent()
        self.send('new',agent=a,ref='DEMO-5',consent=True)
        self.send('pause',id=a,revision=1)
        self.assertRaises(Denied,self.send,'answer',ref='DEMO-5',values=dict(area='Centro'))
    def test_fake_secrets(self):
        from profissionais import text
        for example in ['senha=nao-usar','x@example.test','sk-'+'x'*14]:
            self.assertRaises(Denied,text,example)
