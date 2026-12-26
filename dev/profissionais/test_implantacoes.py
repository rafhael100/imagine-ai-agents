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
