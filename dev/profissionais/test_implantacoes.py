"""Fila de ajuda do piloto, somente em SQLite temporário e com dados fictícios."""
from profissionais import Denied, request
from test_profissionais import Fixture


class Implantacoes(Fixture):
    def test_do_pedido_ao_retorno(self):
        self.assertRaises(Denied, self.send, 'help')
        self.buy()
        self.agent()
        pedido = self.send('help')['support']
        self.assertEqual(pedido['state'], 'solicitada')
        self.assertRaises(Denied, self.send, 'help')
        self.assertRaises(Denied, self.send, 'support')
        admin = self.send('read', True)
        self.assertEqual(admin['support'], pedido)
        for field in ('order', 'faq', 'suggestions', 'last', 'cases', 'tasks'):
            self.assertNotIn(field, admin)
        self.assertNotIn('Empresa fictícia', str(admin))
        self.assertEqual(set(admin['agents'][0]), {'role','state','revision'})
        checked = self.send('support', True)
        self.assertEqual(checked['support']['state'], 'em análise')
        self.assertEqual(checked['support']['id'], pedido['id'])
        self.assertEqual(checked['events'][0]['who'], 'Imagine')
        self.assertRaises(Denied, self.send, 'support', True)
        self.assertEqual(self.send('read')['support'], checked['support'])

    def test_empresa_e_titular(self):
        self.buy()
        self.send('help')
        for scope in [('empresa-b','titular'), ('empresa-a','outro')]:
            args = (self.db, scope, True)
            result = request(*args,'read',{},0,'d'*32,self.now)
            self.assertIsNone(result['lab']['support'])
            self.assertRaises(Denied,request,*args,'support',{},0,'e'*32,self.now)
        self.assertEqual(self.send('read')['support']['state'], 'solicitada')

    def test_repeticao_da_analise(self):
        self.buy()
        self.send('help')
        args = (self.db, self.scope, True, 'support', {}, self.state['v'], 'b'*32, self.now)
        first = request(*args)
        retry = request(*args)
        self.assertEqual(first['lab'],retry['lab'])
        self.assertEqual(len([evt for evt in retry['lab']['events'] if evt['op']=='support']),1)


class AjudaGuiada(Fixture):
    def setUp(self):
        super().setUp()
        self.buy()
        self.case=self.send('help',topic='memoria')['support']
        self.ref=self.case['id']

    def begin(self):
        return self.send('support',True,ref=self.ref)

    def guide(self,topic='memoria'):
        return self.send('guide',True,ref=self.ref,topic=topic,confirm=True)

    def test_ciclo_ajuste_confirmacao(self):
        self.agent()
        self.begin()
        self.send('askTopic',True,ref=self.ref)
        self.send('setTopic',ref=self.ref,topic='perfil')
        self.guide('perfil')
        original=self.send('read')['support']['timeline'][-1]
        self.assertIn('Meus agentes',original['guide'])
        self.send('adjustGuide',ref=self.ref,reason='teste',topic='perfil')
        expected=self.send('read',True)['readyGuides']['perfil']
        self.assertNotEqual(original['guide'],expected)
        result=self.guide('perfil')['support']
        self.assertEqual(result['timeline'][-1]['guide'],expected)
        self.assertEqual(result['timeline'][-3],original)
        self.assertNotIn('readyGuides',self.send('read'))
        self.send('finishGuide',ref=self.ref,confirm=True)
        self.assertEqual(self.send('read',True)['support']['state'],'concluída')
        self.assertEqual(self.send('read')['order']['status'],'paid')
        self.assertFalse(self.state['usage'])
        self.assertEqual(self.state['metrics']['complex'],0)
        self.assertRaises(Denied,self.send,'adjustGuide',ref=self.ref,reason='teste',topic='perfil')
        new=self.send('help',topic='limite')
        self.assertNotEqual(new['support']['id'],self.ref)
        self.assertEqual(new['closedHelp'][-1]['id'],self.ref)
        self.assertRaises(Denied,self.begin)

    def test_dados_anteriores_sem_migrar_no_acesso(self):
        import json
        doc=json.loads(self.db.execute('select doc from lab_v1').fetchone()[0])
        old=dict(id=self.ref,state='em análise',at=self.now)
        doc['support']=old
        with self.db:self.db.execute('update lab_v1 set doc=?',(json.dumps(doc),))
        self.assertEqual(self.send('read',True)['support'],old)
        self.assertEqual(json.loads(self.db.execute('select doc from lab_v1').fetchone()[0])['support'],old)
        r=self.guide('crm')['support']
        self.assertEqual(r['id'],self.ref)
        self.assertIsNone(r['timeline'][1]['at'])
        self.assertEqual(r['timeline'][-1]['guide'][1],'Integrações')
        self.assertEqual(self.send('read')['support'],r)

    def test_estado_identidade_e_papel(self):
        self.assertRaises(Denied,self.guide)
        self.assertRaises(Denied,self.send,'cancelHelp',True,ref=self.ref,confirm=True)
        self.assertRaises(Denied,self.send,'support',True,ref='outro')
        self.begin()
        for args in [dict(topic='crm',confirm=True),dict(topic='memoria',confirm=1),
                     dict(topic='memoria',confirm=True,note='privado'),dict(topic=['memoria'],confirm=True)]:
            self.assertRaises(Denied,self.send,'guide',True,ref=self.ref,**args)
        self.assertRaises(Denied,self.send,'guide',ref=self.ref,topic='memoria',confirm=True)
        self.assertRaises(Denied,self.send,'finishGuide',ref=self.ref,confirm=True)
        self.guide()
        self.assertRaises(Denied,self.send,'finishGuide',True,ref=self.ref,confirm=True)
        self.assertRaises(Denied,self.send,'finishGuide',ref=self.ref,confirm=False)
        self.assertRaises(Denied,self.send,'adjustGuide',ref=self.ref,reason='tema',topic='memoria')
        self.assertRaises(Denied,self.send,'adjustGuide',ref=self.ref,reason='teste',topic='limite')
        self.send('adjustGuide',ref=self.ref,reason='tema',topic='limite')
        self.guide('limite')
        self.assertEqual(self.send('read')['support']['timeline'][-1]['guide'][1],'Consumo')
        self.assertNotIn('privado',str(self.state))

    def test_repeticao_versao_e_pausa(self):
        previous=self.state['v']
        v=self.begin()['v']
        args=(self.db,self.scope,True,'guide',dict(ref=self.ref,topic='memoria',confirm=True))
        self.assertRaises(Denied,request,*args,previous,'a'*32,self.now)
        original=request(*args,v,'a'*32,self.now)
        self.assertEqual(original['lab'],request(*args,v,'a'*32,self.now)['lab'])
        self.assertEqual(sum(e['op']=='guide' for e in original['lab']['support']['timeline']),1)
        self.assertRaises(Denied,request,self.db,('empresa-b','titular'),True,'guide',args[-1],0,'a'*32,self.now)
        self.send('read')
        self.send('stop',True,value=True)
        self.assertRaises(Denied,self.send,'finishGuide',ref=self.ref,confirm=True)
        self.assertEqual(self.send('read')['support'],original['lab']['support'])
        self.send('stop',True,value=False)
        self.send('finishGuide',ref=self.ref,confirm=True)

    def test_limites_cancelamento_e_reinicio(self):
        for i in range(7):
            case=self.state['support']
            self.send('cancelHelp',ref=case['id'],confirm=True)
            self.assertRaises(Denied,self.send,'help',topic='livre')
            self.assertRaises(Denied,self.send,'help',topic='crm',note='dados')
            self.send('help',topic='crm')
        self.assertEqual(len(self.state['closedHelp']),5)
        self.assertTrue(all(c['state']=='cancelada' for c in self.state['closedHelp']))
        self.assertNotIn(self.ref,str(self.state['closedHelp']))
        self.ref=self.state['support']['id']
        self.begin()
        for i in range(15):
            self.send('askTopic',True,ref=self.ref)
            self.send('setTopic',ref=self.ref,topic='crm')
        self.assertEqual(len(self.state['support']['timeline']),24)
        self.assertEqual(self.state['support']['at'],self.now)
