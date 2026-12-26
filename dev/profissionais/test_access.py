"""Negativas do adaptador no serviço real reconstruído com identidades descartáveis."""
import json, os, secrets, tempfile, unittest
from pathlib import Path

@unittest.skipUnless(os.getenv('AIA_REFERENCE'),'Requer a referência de homologação da Conta')
class Access(unittest.TestCase):
    def setUp(self):
        from test_painel import fixture
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name,'profissionais-lab-v1.sqlite')
        self.g=g=fixture(folder.name)
        self.scope=(g['O'],g['P'])
        self.input=dict(kind='profissionais',op='read',id='a'*32,v=0,data={})
        self.assertEqual(g['DB'].parent,Path(folder.name))

    def test_scope(self):
        g=self.g
        run=g['dispatch40']
        for scope,staff,role,user in [
          (('empresa-dois',g['P']),False,'',''),((g['O'],'pessoa-dois'),False,'',''),
          (self.scope,True,'titular','outro'),(self.scope,True,'financeiro',g['ADMIN26'])]:
            with self.assertRaises(PermissionError):
                run(None,scope,staff,None,self.input,role,user)
        with self.assertRaises(PermissionError):
            run(None,self.scope,False,None,dict(self.input,org='outra'),'','')
        g.update(PROD56=True,ENV56='prod')
        with self.assertRaises(PermissionError):
            run(None,self.scope,False,None,self.input,'','')
        self.assertFalse(self.path.exists())

    def test_origin_and_csrf(self):
        g=self.g
        srv=g['Access']()
        cookie=secrets.token_hex(32)
        proof=g['digest']('agents26-'+cookie)
        origin=g['ORIGIN']['agents']
        for host,csrf in ((origin,''),('https://outro.example.test',proof)):
            srv.headers={'Content-Type':'application/json','X-CSRF-TOKEN':csrf}
            with self.assertRaises(PermissionError):
                g['service26'](srv,False,host,g['AUTH']+'='+cookie,json.dumps(self.input),'')
        self.assertFalse(self.path.exists())

    def test_file(self):
        g=self.g
        r=g['dispatch40'](None,self.scope,False,None,self.input,'','')
        self.assertEqual(len(r['lab']['jobs']),5)
        self.assertEqual(self.path.stat().st_mode&0o777,0o600)
        self.path.chmod(0o644)
        with self.assertRaises(g['Invalid25']):
            g['dispatch40'](None,self.scope,False,None,self.input,'','')
