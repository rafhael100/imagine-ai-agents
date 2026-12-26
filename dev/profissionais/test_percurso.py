"""Provas adicionais de colaboração e separação usando apenas dados fictícios."""
from test_profissionais import Fixture
from profissionais import Denied

class Percurso(Fixture):
    def test_cinco_profissoes(self):
        self.buy('maior')
        recepcao,sdr,vendas,pos,satisfacao=(self.agent(k) for k in ('atender','sdr','vendas','pos','satisfacao'))
        ref='DEMO-507'
        self.send('new',ref=ref,agent=sdr,consent=True,origin=recepcao,transfer=True)
        facts=dict(interest='Comprar',area='Centro',budget=350000,features='2 quartos',when='Em setembro')
        for field,v in facts.items():
            case=self.send('answer',ref=ref,values={field:v})['cases'][ref]
        self.assertEqual(case['listings'],['AP-17'])
        self.send('confirm',ref=ref,digest=case['digest'],mode='ok',confirm=True)
        for dest in (vendas,pos,satisfacao):
            case=self.send('transfer',ref=ref,agent=dest,confirm=True)['cases'][ref]
            self.assertEqual(case['assignee'],dest)
        self.assertEqual([t['target'] for t in self.state['tasks']],[sdr,vendas,pos,satisfacao])
        self.assertNotIn('350000',str(self.state['tasks']))
        self.assertEqual(self.state['metrics']['confirmed'],1)
        redacted=self.send('read',True)
        self.assertNotIn('DEMO-507',str(redacted))
        self.assertNotIn('350000',str(redacted))
        self.assertNotIn('Em setembro',str(redacted))
        self.now+=86401
        self.assertFalse(self.send('read')['tasks'])
        self.assertFalse(self.state['cases'])
        self.assertEqual(self.db.execute('select count(*) from crm_fixture').fetchone()[0],0)

    def test_memoria_por_escopo(self):
        self.buy()
        a,b=self.agent(),self.agent('atender')
        q='Como visitar o apartamento?'
        self.send('source',question=q,answer='Solicite um guia da equipe.',source='Guia da visita',days=1,agents=[a])
        k=next(iter(self.state['faq']))
        self.send('publish',ref=k,v=1,confirm=True)
        self.send('ask',agent=a,question=q,mode='local')
        self.assertIn('0 chamadas',self.message)
        self.send('ask',agent=b,question=q,mode='local')
        self.assertNotIn('Solicite um guia',self.message)
        self.assertNotIn(q,str(self.send('read',True)))
        for scope in [('empresa-b','titular'),('empresa-a','outro')]:
            self.scope=scope
            self.assertFalse(self.send('read')['faq'])
            self.assertFalse(self.state['suggestions'])
            self.assertFalse(self.state['agents'])
            self.assertFalse(self.state['events'])
        self.scope=('empresa-a','titular')
        self.now+=86401
        self.send('read')
        self.send('ask',agent=a,question=q,mode='local')
        self.assertNotIn('Solicite um guia',self.message)

    def test_controle_interrompe_aceite(self):
        self.buy()
        a=self.agent()
        ref='DEMO-9'
        self.send('new',ref=ref,agent=a,consent=True)
        values=dict(interest='Comprar',area='Centro',budget=350000,features='2 quartos',when='Em setembro')
        case=self.send('answer',ref=ref,values=values)['cases'][ref]
        self.send('connector',True,value=False)
        self.send('connector',True,value=True)
        self.assertRaises(Denied,self.send,'confirm',ref=ref,digest=case['digest'],mode='ok',confirm=True)
        self.assertEqual(self.send('read')['cases'][ref]['state'],'cancelled')
        self.assertFalse(self.state['metrics']['confirmed'])
