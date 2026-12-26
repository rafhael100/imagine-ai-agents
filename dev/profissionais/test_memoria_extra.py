"""Execute dentro de dev/profissionais. A fixture usa SQLite em memória."""
import unittest
from test_profissionais import Fixture


class Sugestoes(Fixture):
    def setUp(self):
        super().setUp()
        self.buy()
        self.ana = self.agent()
        self.bia = self.agent('atender')
        self.q = 'Como funciona o atendimento?'
        self.alt = 'Como começa o atendimento?'
        self.outra = 'Como obter ajuda?'

    def base(self):
        self.send('source',question=self.q, alternatives=self.alt,
                  answer='A equipe ouve o cliente e registra uma síntese.',
                  source='Guia de teste',days=1,agents=[self.ana])
        ref = next(iter(self.state['faq']))
        for agent,q in ((self.ana,self.q),(self.ana,self.alt),(self.ana,self.outra),(self.bia,self.q)):
            self.send('ask',agent=agent,question=q,mode='local')
        self.assertEqual(len(self.state['suggestions']),4)
        return ref

    def test_aprovar_sem_revisao_repetida(self):
        ref=self.base()
        self.send('publish',ref=ref,v=1,confirm=True)
        self.send('ask',agent=self.ana,question=self.alt,mode='local')
        self.assertIn('0 chamadas',self.message)
        itens=list(self.state['suggestions'].values())
        self.assertEqual(len(itens),2)
        self.assertEqual({(s['agent'],s['q']) for s in itens},
                         {(self.ana,self.outra),(self.bia,self.q)})

    def test_suspensao_volta_a_sugerir(self):
        ref=self.base()
        self.send('publish',ref=ref,v=1,confirm=True)
        self.send('suspend',ref=ref,v=1,confirm=True)
        self.send('ask',agent=self.ana,question=self.q,mode='local')
        self.assertNotIn('Local ·',self.message)
        novas=[i for i in self.state['suggestions'].values()
               if i['agent']==self.ana and i['q']==self.q]
        self.assertEqual([i['count'] for i in novas],[1])


if __name__=='__main__':
    unittest.main()
