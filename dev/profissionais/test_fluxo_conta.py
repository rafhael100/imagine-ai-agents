"""Integração do cliente e da administração com o adaptador da Conta.

Só usa a referência local de teste da Conta e os dados da pasta temporária.
Cada operação serializa o pedido, abre a base pelo serviço e lê o JSON de volta.
"""
import json
import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


@unittest.skipUnless(os.getenv("AIA_REFERENCE"), "Requer a referência de teste da Conta")
class FluxoConta(unittest.TestCase):
    def setUp(self):
        from test_painel import fixture

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        network = patch("socket.socket.connect", side_effect=AssertionError("Rede indisponível"))
        network.start()
        self.addCleanup(network.stop)
        self.g = g = fixture(folder.name)
        self.assertEqual(g["DB"].parent.resolve(), Path(folder.name).resolve())
        self.assertTrue(g["ENV56"] == "dev" and not g["PROD56"])
        self.cookie = secrets.token_hex(32)
        self.version = 0
        self.ref = "DEMO-235"
        order = self.send("order", plan="individual", extras=0)["order"]
        for op in ("accept", "pay"):
            self.send(op, confirm=True, ref=order["id"])
        agents = self.send(
            "save", job="sdr", face=0, name="Agente fictício", brand="Imobiliária fictícia",
            tone="Formal", personality="Consultiva", goal="Qualificar a oportunidade",
            channel="lab", tools=["faq", "contexto", "crm", "imoveis"]
        )["agents"]
        self.agent, = agents
        sample = self.send("test", id=self.agent, revision=1)["agents"][self.agent]["sample"]
        self.send("activate", id=self.agent, revision=1, sample=sample, confirm=True)

    def send(self, op, *, staff=False, success=True, version=None, key=None, **data):
        g = self.g
        api = g["Access"]()
        api.headers = {"Content-Type": "application/json"}
        if staff:
            api.headers["X-Owner"] = g["ADMIN26"]
            proof = g["digest"]("admin35-" + g["CSRF26"] + g["ADMIN26"])
        else:
            proof = g["digest"]("agents26-" + self.cookie)
        api.headers["X-CSRF-TOKEN"] = proof
        body = dict(kind="profissionais", op=op, id=key or secrets.token_hex(16),
                    v=self.version if version is None else version, data=data)
        raw, fmt, _ = g["service26"](api, False, g["ORIGIN"]["agents"],
                                    g["AUTH"] + "=" + self.cookie, json.dumps(body), "", staff)
        self.assertEqual(fmt, "json")
        result = json.loads(raw)
        self.assertIs(result["ok"], success, op)
        if not success:
            self.assertNotIn("lab", result)
            return result["error"]
        self.version = result["lab"]["v"]
        self.message = result["message"]
        return result["lab"]

    def prepare(self):
        self.send("new", ref=self.ref, consent=True, agent=self.agent)
        facts = dict(interest="Comprar", area="Aldeota", features="2 quartos",
                     budget=500000, when="No próximo semestre")
        case = self.send("answer", ref=self.ref, values=facts)["cases"][self.ref]
        self.assertEqual(case["listings"], ["AP-12"])
        self.assertEqual(case["state"], "review")
        return dict(ref=self.ref, digest=case["digest"])

    def test_resposta_perdida_recibo_unico(self):
        decision = self.prepare()
        original = self.version
        key = secrets.token_hex(16)
        args = dict(**decision, mode="lost", confirm=True, key=key, version=original)
        uncertain = self.send("confirm", **args)
        self.assertEqual(uncertain["cases"][self.ref]["state"], "unknown")
        self.assertEqual(uncertain["metrics"]["confirmed"], 0)
        self.assertEqual(self.send("confirm", **args), uncertain)
        self.send("confirm", success=False, **decision, mode="ok", confirm=True)
        result = self.send("reconcile", **decision)
        receipt = result["cases"][self.ref]["receipt"]
        self.assertTrue(receipt)
        self.send("reconcile", success=False, **decision)
        reloaded = self.send("read")
        self.assertEqual(reloaded["cases"][self.ref]["receipt"], receipt)
        self.assertEqual(reloaded["metrics"]["confirmed"], 1)
        self.assertEqual(sum(e["op"] == "confirm" for e in reloaded["events"]), 1)
        self.assertEqual(sum(e["op"] == "reconcile" for e in reloaded["events"]), 1)

    def test_pausa_administrativa_entre_revisao_e_aceite(self):
        args = dict(**self.prepare(), mode="ok", confirm=True)
        previous = self.version
        self.send("connector", staff=True, value=False)
        self.assertIn("versão", self.send("confirm", version=previous, success=False, **args))
        self.send("connector", staff=True, value=True)
        self.send("confirm", success=False, **args)
        client = self.send("read")
        self.assertEqual(client["cases"][self.ref]["state"], "cancelled")
        admin = self.send("read", staff=True)
        self.assertEqual(admin["metrics"]["confirmed"], 0)
        self.assertNotIn("cases", admin)
        for private in (self.ref, "Aldeota", "500000", "Agente fictício"):
            self.assertNotIn(private, str(admin))

    def test_memoria_local_apos_revogar_provedor(self):
        query = dict(question="Como funciona a visita?", agent=self.agent, mode="simulate")
        self.send("budget", cents=5, threshold=80)
        self.send("rotate")
        used = self.send("ask", **query)
        self.send("ask", **query)
        self.assertIn("pausada", self.message)
        self.send("revoke")
        self.send("ask", success=False, **query)
        draft = self.send("source", question=query["question"], agents=[self.agent],
                          answer="A equipe acompanha a visita.", source="Guia fictício", days=1)
        ref, = draft["faq"]
        self.send("publish", ref=ref, v=1, confirm=True)
        local = self.send("ask", **query)
        self.assertIn("0 chamadas", self.message)
        self.assertEqual(local["usage"], used["usage"])
        self.assertEqual(local["metrics"]["local"], 1)
        self.assertEqual(local["metrics"]["complex"], 1)
        self.assertNotIn(query["question"], str(self.send("read", staff=True)))

    def test_ajuda_com_duas_visoes(self):
        case=self.send("help",topic="memoria")["support"]
        key=case['id']
        s=self.send('support',staff=True,ref=key)
        self.assertNotIn('order',s)
        self.send('askTopic',staff=True,ref=key)
        self.send('setTopic',ref=key,topic='memoria')
        self.send('guide',success=False,ref=key,topic='memoria',confirm=True)
        self.send('guide',staff=True,ref=key,topic='memoria',confirm=True)
        self.send('adjustGuide',ref=key,reason='passo',topic='memoria')
        self.send('guide',staff=True,ref=key,topic='memoria',confirm=True)
        self.send('finishGuide',staff=True,success=False,ref=key,confirm=True)
        result=self.send('finishGuide',ref=key,confirm=True)
        self.assertEqual(result['support']['state'],'concluída')
        self.assertEqual(self.send('read',staff=True)['support'],result['support'])
        self.assertEqual(result['usage'],{})
