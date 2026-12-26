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
        with tempfile.TemporaryDirectory() as folder,patch.object(gate,'HERE',Path(folder)),patch.object(gate.subprocess,'check_output',return_value=b'corrupt'):
            with self.assertRaisesRegex(RuntimeError,'divergente'):gate.materialize(True)
            self.assertFalse(list(Path(folder).iterdir()))


class Upgrade(unittest.TestCase):
    def setUp(self):
        self.old_panel = (gate.HERE/'painel.js').read_text().replace('(s.budget??0)/100', '(s.budget||2500)/100')
        self.new_engine = (gate.HERE/'profissionais.py').read_text()
        a = self.new_engine.index('    # Somente a fila dos agentes')
        b = self.new_engine.index("    return 'Aprovada para uso local", a)
        self.old_engine = self.new_engine[:a] + self.new_engine[b:]

    def fixture(self, panel, engine):
        text = ("# Conta com correções posteriores à V1\n"
                "def openPanel24(): pass\nTEMPLATE25="+repr('á\n'+panel)+".replace('abc','def')\n"
                "professionalsPilot={}\nexec("+repr(engine)+",professionalsPilot)\n"
                "def dispatch40(db,scope,staff,raw,b,role,user): pass\n"
                "def deniedEntryDev(host,path): pass\n")
        return text.encode()

    def test_preserves_other_changes(self):
        raw = self.fixture(self.old_panel,self.old_engine)
        new = gate.upgrade(raw)
        self.assertEqual(new,self.fixture((gate.HERE/'painel.js').read_text(), self.new_engine))
        with self.assertRaises(RuntimeError):
            gate.upgrade(new)

    def test_refuses_drift(self):
        for panel,engine in [(self.old_panel,self.old_engine+'#'),(self.old_panel.replace('Profissionais','Teste'),self.old_engine)]:
            with self.assertRaises(RuntimeError):
                gate.upgrade(self.fixture(panel,engine))

    def test_no_partial_change(self):
        raw = self.fixture(self.old_panel,self.old_engine)
        for candidate in [raw+raw, raw+b'\n# (s.budget||2500)/100\n', raw.replace(b'professionalsPilot={}',b'')]:
            with self.assertRaises(RuntimeError):
                gate.upgrade(candidate)
