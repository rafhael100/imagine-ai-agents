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
