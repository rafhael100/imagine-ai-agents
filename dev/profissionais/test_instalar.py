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
