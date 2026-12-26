import unittest, tempfile
from unittest.mock import patch
from pathlib import Path
import instalar as gate

class Install(unittest.TestCase):
    def test_failsafe(self):
        state=[b'base']
        restarts=[]
        def switch():restarts.append(state[-1])
        def health():
            if state[-1]==b'new':raise RuntimeError('Indisponível')
        with self.assertRaisesRegex(RuntimeError,'Indisponível'):
            gate.transition(b'base',b'new',True,lambda:state[-1],state.append,switch,health,lambda live:self.assertFalse(live))
        self.assertEqual(state,[b'base',b'new',b'base'])
        self.assertEqual(restarts,[b'new',b'base'])

    def test_protect_changes(self):
        writes=[]
        with self.assertRaisesRegex(RuntimeError,'mudou'):
            gate.transition(b'base',b'new',True,lambda:b'edit',writes.append,None,None,None)
        self.assertFalse(writes)

    def test_happy(self):
        state=[b'base']
        with self.subTest('apply'):
            gate.transition(b'base',b'new',True,lambda:state[-1],state.append,lambda:None,lambda:None,self.assertTrue)
        with self.subTest('back'):
            gate.transition(b'new',b'base',False,lambda:state[-1],state.append,lambda:None,lambda:None,self.assertFalse)
        self.assertEqual(state,[b'base',b'new',b'base'])

    def test_manifest(self):
        root=Path(__file__).resolve().parent
        for name,expected in gate.SUMS.items():
            self.assertEqual(expected,gate.digest((root/name).read_bytes()))

    def test_stop_before_build(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(gate,'HERE',Path(folder)),patch.object(gate,'check_permissions',lambda x:x):
            first=next(iter(gate.SUMS))
            (Path(folder)/first).write_bytes(b'corrupt')
            with self.assertRaisesRegex(RuntimeError,'Revisar'):gate.materialize()


class Upgrade(unittest.TestCase):
    def setUp(self):
        self.engine='class Old: pass'
        self.panel='// painel antigo'
        self.style='/* estilo antigo */'
        parts={'painel.js':('// painel',len(self.panel),gate.digest(self.panel.encode())),
               'painel.css':('/* estilo',len(self.style),gate.digest(self.style.encode()))}
        for key,value in [('PARTS',parts),('V2_ENGINE',gate.digest(self.engine.encode()))]:
            mock=patch.object(gate,key,value)
            mock.start()
            self.addCleanup(mock.stop)

    def fixture(self, panel, style, engine):
        text = ("# Conta com outras alterações\ndef openPanel24(): pass\nTEMPLATE25="+
                repr('á\n'+style+'\n'+panel)+"".join(".replace('a','abc')" for _ in range(2))+"\n"
                "professionalsPilot={}\nexec("+repr(engine)+",professionalsPilot)\n"
                "def dispatch40(db,scope,staff,raw,b,role,user): pass\n"
                "def deniedEntryDev(host,path): pass\n")
        return text.encode()

    def test_preserves_other_changes(self):
        raw=self.fixture(self.panel,self.style,self.engine)
        new=gate.upgrade(raw)
        self.assertEqual(new,self.fixture(*[(gate.HERE/name).read_text() for name in
                        ('painel.js','painel.css','profissionais.py')]))
        with self.assertRaises(RuntimeError):gate.upgrade(new)

    def test_refuses_drift(self):
        for p,c,e in [(self.panel,self.style,self.engine+'#'),(self.panel[:-1]+'X',self.style,self.engine),
                      (self.panel,self.style[:-1]+'X',self.engine),(self.panel*2,self.style,self.engine)]:
            with self.assertRaises(RuntimeError):gate.upgrade(self.fixture(p,c,e))

    def test_no_partial_change(self):
        raw=self.fixture(self.panel,self.style,self.engine)
        for candidate in [raw+raw,raw.replace(b'TEMPLATE25=',b'PAGE='),raw.replace(b'professionalsPilot={}',b'')]:
            with self.assertRaises(RuntimeError):gate.upgrade(candidate)
