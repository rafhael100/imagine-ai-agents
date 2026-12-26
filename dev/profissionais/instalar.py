"""Instalação manual e exclusiva do laboratório Dev de Agentes. Não usar como webhook."""
import ast
import fcntl
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
R106 = '6431db7c54c4a6cb219bbf9f2bebb16cece5eeb53387aba8e1014924021e513d'


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def check_permissions(path):
    require(path.resolve() == path and path.stat().st_uid == 0 and not path.stat().st_mode & 0o022,
            'Caminho não confiável')
    return path


def digest(b):
    return hashlib.sha256(b).hexdigest()


SUMS = {
    "profissionais.py": "90d395a1d82763fe58f51abd3fb0c3f22b02587437de188e58341327d260de45",
    "painel.js": "4038726405567a0908462c431b3db6e4bc85fc81a86dd901eab24f93721ceb61",
    "painel.css": "3660f8151ca7a59a845b5b8bbe4bcedfbcc8bc49982368143631b3adb983ef6e",
    "test_profissionais.py": "748a15e174ad30ad956e06d2a6432dad21526ad7ade0180e2d5200d2e0be99ff",
    "test_implantacoes.py": "6bd73d0de7043442c4b01008607961cc8c0ce34b177c23768ce7985acb46b6a4",
    "test_memoria_extra.py": "0505067fb0f53e8cf4b2b9d9163b0d12139416a6633c6e6f9bb012323fdd0387",
    "test_percurso.py": "ae5ab5c9a03dfa85ba97e60c618d44da7e49cd7e6e8a6879dfa467173f25a168"
}  # manifesto
V2_ENGINE = 'dfc05ea4af40e753c4bce840f2c654fcc9882db5fb1daa9e6e8ccf7f62e459c0'
ADMIN_RELEASE = '3580d00ec119f4e17b34a4a00c912d55479d4bd5dcea70e751112748f956e501'
PARTS = {
    'painel.js': ('// Profissionais · painel autenticado do Imagine Agentes',21549,
                  'ec4d0651abb474acc7ee24cd2b09fb019c6095299ca34d2b0ea5c0e21dc03b77'),
    'painel.css': ('#proIA{--accentIA:',3984,
                   '61a52bcd75d2b48bb5729c9cb0a2d67761b30e959d74f7eae87584ac07dfd41a')
}


def admin_base(ops):
    # Reconstituir em memória a última instalação, sem importar o build legado.
    root=check_permissions(ops/'admin-c4c0cc10f3')
    release=check_permissions(root/'release.py')
    raw=release.read_bytes()
    require(digest(raw)==ADMIN_RELEASE,'Revisar a instalação do Admin')
    admin={'__file__':str(release),'__name__':'previous_admin'}
    exec(raw,admin)
    for key,expected in admin['FILES'].items():
        admin['verified'](root/key,expected)
    builder={'__file__':str(root/'build.py'),'__name__':'admin_builder2612'}
    exec(admin['verified'](root/'build.py',admin['FILES']['build.py']),builder)
    return builder['integrate'](check_permissions(ops/'admin-integrado-2612.before').read_bytes())


def materialize():
    for key,expected in SUMS.items():
        require(digest(check_permissions(HERE/key).read_bytes())==expected,'Revisar '+key)


def upgrade(raw):
    """Troca somente os três componentes conhecidos sem remontar a Conta."""
    code = raw.decode()
    prefix, suffix = 'professionalsPilot={}\nexec(', ',professionalsPilot)\n'
    require(code.count(prefix) == code.count(suffix) == 1, 'Motor do piloto incompatível')
    literal = code.split(prefix, 1)[1].split(suffix, 1)[0]
    engine = ast.literal_eval(literal)
    require(isinstance(engine, str) and literal == repr(engine)
            and digest(engine.encode()) == V2_ENGINE, 'Revisar motor instalado')
    matches=[l for l in code.splitlines() if l.startswith('TEMPLATE25=')]
    require(len(matches)==1,'Modelo de página inesperado')
    line=matches[0]
    expr=ast.parse(line).body[0].value
    while isinstance(expr,ast.Call) and isinstance(expr.func,ast.Attribute) and expr.func.attr=='replace':
        expr=expr.func.value
    html=ast.literal_eval(expr)
    for key,(prefix_part,size,expected) in PARTS.items():
        require(html.count(prefix_part)==1,'Componente ausente ou repetido '+key)
        start=html.index(prefix_part)
        original=html[start:start+size]
        require(digest(original.encode())==expected,'Revisar componente instalado '+key)
        content=(HERE/key).read_text()
        require('</style' not in content.lower() and '</script' not in content.lower(),'Formato inválido '+key)
        html=html[:start]+content+html[start+size:]
    tail=line.encode()[expr.end_col_offset:].decode()
    new_engine=(HERE/'profissionais.py').read_text()
    compile(new_engine,'profissionais.py','exec')
    code=code.replace(line,'TEMPLATE25='+repr(html)+tail,1)
    code=code.replace(prefix+literal+suffix,prefix+repr(new_engine)+suffix,1)
    compile(code,'api.py','exec')
    return code.encode()


def isolated_tests():
    # Apenas arquivos da revisão verificada e dados sintéticos. Não usa o DB do cliente.
    script = ("import sys,unittest;sys.path.insert(0,"+repr(str(HERE))+");"
              "unittest.main(module=None,argv=['suite','test_profissionais','test_percurso',"
              "'test_memoria_extra','test_implantacoes'])")
    test=subprocess.run(['/usr/bin/python3','-IB','-c',script],cwd=HERE,timeout=30)
    require(not test.returncode,'Testes de domínio falharam')


def probe_http():
    import re
    def request(app,path,origin=None,payload=None):
        host=app+'-dev.imaginecomunica.com.br'
        cmd=['curl','-qfsS','--max-time','8','--noproxy','*','--resolve',host+':443:127.0.0.1','https://'+host+path]
        if payload:
            cmd.extend(['-H','Origin: https://'+origin+'-dev.imaginecomunica.com.br','--data-binary','@-'])
        return subprocess.check_output(cmd, input=payload, timeout=10)
    for app in ('portal','crm'):
        require(('/via-conta/entrar/'+app).encode() in request(app,'/via-conta/entrar'),
                'Entrada indisponível '+app)
    name = 'agents'
    path='/via-conta/entrar/'+name
    start=request(name,'/via-conta/entrar')
    token=re.search(br'name="chave" value="([0-9a-f]{64})"',start)
    require(token and path.encode() in start, 'Não iniciou '+name)
    form=request('whatsapp',path,name,b'chave='+token[1])
    require(b'expired677' in form and b'id="signin"' in form, 'Login ausente '+name)
    screen=request('whatsapp',path)
    require(b'data-entry677' in screen and b'id="signin"' not in screen, 'Reinício ausente '+name)
    for path in ('/imagine-admin/','/admin'):
        require(b'data-im-ui="admin-2612"' in request(name,path),'Tela administrativa divergente')
    require(b'data-whatsapp="whatsapp-837-v019"' in request('comercial','/servicos/imagine-whatsapp/'),'Vitrine divergente')
    print('HTTPS Agentes, Conta, Administração e Comercial OK',flush=True)


def transition(active, target, installed, read, write, restart, health, check):
    require(read() == active, 'O serviço mudou durante o ensaio')
    try:
        write(target)
        restart()
        health()
        check(installed)
        require(read() == target, 'Arquivo ativo divergente')
    except BaseException:
        if read() == target:
            write(active)
            restart()
            health()
            check(not installed)
            require(read() == active, 'Reversão incompleta')
            print('Base anterior restaurada e verificada')
        raise


def release(action, ops, env_flag):
    require(sys.flags.isolated and __debug__ and os.geteuid() == 0, 'Use python3 -IB como administrador no Dev')
    require(action in ('plan', 'apply', 'verify', 'back'), 'Escolha plan, apply, verify ou back')
    os.umask(0o077)
    check_permissions(ops)
    check_permissions(HERE)
    check_permissions(ops/'cliente106')
    old = check_permissions(ops/'cliente106/release106.py')
    require(digest(old.read_bytes()) == R106, 'Instalador local não reconhecido')
    def dev():
        require(check_permissions(env_flag).read_text().strip() == 'dev', 'Somente Dev')
    dev()
    # Reutiliza as primitivas locais de substituição, restart e saúde da Conta.
    # Exclui a entrada de execução da R106. Não chama o instalador nem o WhatsApp.
    ns = {'__file__': str(old), '__name__':'qa677'}
    pre, sep, _ = old.read_text().rpartition("with (x.D/'lock').open")
    require(sep and 'def new106(' in pre, 'Base de operações incompatível')
    exec(pre, ns)
    x = ns['x']
    path = x.code
    require(path.is_file() and path.resolve() == path and path.stat().st_nlink == 1, 'Arquivo ativo inválido')
    backup = ops / 'profissionais-v3.before'
    with (x.D/'lock').open('a') as lock, (ops/'cliente52/qa/lock').open('a') as qa:
        for fd in (lock, qa):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        active = path.read_bytes()
        base = check_permissions(backup).read_bytes() if backup.exists() else active
        require(b'def centralAdminDev(' in base and b'def render25(' in base and b'R106' in base and b'def site81(path,nonce):' in base, 'Base Dev não reconhecida')
        require(all(marker in base for marker in (b'def restartEntry677(', b'def openPanel24(',
                b'def deniedEntryDev(', b'professionalsPilot={}')), 'Base da Conta divergente')
        require(base==admin_base(ops),'A Conta mudou após a instalação do Admin')
        materialize()
        updated = upgrade(base)
        require(active in (base,updated), 'A versão ativa foi alterada')
        installed = active == updated
        print('Atual',digest(active),'candidato',digest(updated),flush=True)
        if action != 'back':
            probe_http()
            isolated_tests()
        if action == 'verify' or installed == (action != 'back'):
            require(action != 'verify' or installed, 'Laboratório ainda ausente')
            print('Estado conferido')
            return
        target = base if action == 'back' else updated
        x.verify(target.decode())
        script = "g={'__name__':'qa'}\nexec("+repr(target.decode())+",g)\n"
        script += """assert not g['PROD56'] and g['ENV56']=='dev'
assert 'data-avisos="R106"' in g['PAGE80']
assert 'function chat25()' in g['PAGE74']
assert 'data-crm=' in g['site81']('/servicos/imagine-crm/','check')
assert 'data-performance=' in g['site81']('/servicos/anuncios-patrocinados/','check')
for dest in ('portal','crm','agents','sites','seo','universidade','performance'):
    page=g['login'](dest,'1'*64)[0]
    assert 'id="signin"' in page
    if 'restartEntry677' in g:
        assert 'expired677' in page
        assert 'data-entry677' in g['restartEntry677'](dest)[0]
"""
        if action!='back':
            script += """import tempfile, pathlib
with tempfile.TemporaryDirectory() as root:
    g.update(DB=pathlib.Path(root)/'vinculos',O='ficticia',P='titular-teste',ADMIN26='operador')
    assert 'Profissionais · Dev' in g['TEMPLATE25']
    assert '(s.budget??0)/100' in g['TEMPLATE25']
    assert '(s.budget||2500)/100' not in g['TEMPLATE25']
    body=dict(kind='profissionais',op='read',id='b'*32,v=0,data={})
    call=g['dispatch40']
    for scope,staff,role,user in [(('outra','titular-teste'),False,'',''),(('ficticia','titular-teste'),True,'titular','outro')]:
        try:call(None,scope,staff,None,body,role,user)
        except PermissionError:pass
        else:raise RuntimeError('Escopo aberto')
    for staff in (True,False):
        r=call(None,('ficticia','titular-teste'),staff,None,body,'titular' if staff else '','operador' if staff else '')
        assert len(r['lab']['jobs'])==5
    def lab_test(op, version, staff=False, **data):
        import secrets
        b=dict(kind='profissionais',op=op,id=secrets.token_hex(16),v=version,data=data)
        return call(None,('ficticia','titular-teste'),staff,None,b,
                    'titular' if staff else '','operador' if staff else '')['lab']
    order=lab_test('order',0,plan='individual',extras=0)['order']
    for i,op in enumerate(('accept','pay'),1):
        lab_test(op,i,ref=order['id'],confirm=True)
    ticket=lab_test('help',3)['support']
    assert ticket['state']=='solicitada'
    inbox=lab_test('read',4,True)
    assert inbox['support']==ticket and not {'faq','cases','order','tasks'} & inbox.keys()
    checked=lab_test('support',4,True)['support']
    assert checked['state']=='em análise' and checked['id']==ticket['id']
    assert lab_test('read',5)['support']==checked
    for view in ('TEMPLATE25','agentView2612'):
        assert 'function helpIA(' in g[view] and 'Acompanhar ajuda' in g[view]
    assert 'imQueueGuide' in g['agentView2612'] and 'im-projects' in g['ADMIN79']
    ref=ticket['id']
    lab_test('askTopic',5,True,ref=ref)
    lab_test('setTopic',6,ref=ref,topic='perfil')
    lab_test('guide',7,True,ref=ref,topic='perfil',confirm=True)
    lab_test('adjustGuide',8,ref=ref,topic='perfil',reason='teste')
    lab_test('guide',9,True,ref=ref,topic='perfil',confirm=True)
    result=lab_test('finishGuide',10,ref=ref,confirm=True)
    assert result['support']['state']=='concluída' and not result['usage']
    assert lab_test('read',11,True)['support']==result['support']
    assert (pathlib.Path(root)/'profissionais-lab-v1.sqlite').stat().st_mode&0o777==0o600
"""
        probe = subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                                '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=60)
        require(probe.returncode == 0, 'Ensaio local da Conta falhou')
        if action != 'back':
            print('Conta Dev e implantação fictícia conferidas em banco temporário')
        if action == 'plan':
            print('Plano validado, sem instalação')
            return
        dev()
        if not backup.exists():
            with backup.open('xb') as stream:
                stream.write(base)
                stream.flush()
                os.fsync(stream.fileno())
        require(check_permissions(backup).read_bytes() == base, 'Falha ao conferir backup')
        def health():
            time.sleep(2)
            x.ns['health']()
        def verify_http(expect_latest):
            probe_http()
        transition(active, target, action == 'apply', path.read_bytes, lambda data: ns['new106'](path,data),
                   x.ns['restart'], health, verify_http)
        print('Laboratório Dev OK' if action == 'apply' else 'Versão anterior OK')


if __name__ == '__main__':
    try:
        release(sys.argv[1], Path('/var/lib/imagine-ops'), Path('/etc/imagine-marketing56/active'))
    except Exception as e:
        print(type(e).__name__, str(e)[:120] if type(e) in (RuntimeError, ValueError) else 'Conferir ambiente Dev')
        sys.exit(1)
