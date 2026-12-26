"""Instalação manual e exclusiva do laboratório Dev de Agentes. Não usar como webhook."""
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


REVISION = 'fb75dbaadd83ffb5a1a137273dc8b4cd77da53fa'
SUMS = {'profissionais.py': '863e659d4cfefaf9c70ccd5abc793042df74746c9ea7264a8345d8b5b722bbdd',
        'build.py': '31c002cd1fb2a5012213ed86f73b84464441a9e5d393ca9f7d3254028b82f6db',
        'painel.js': 'd94b48c080906d3088870bec431878eee7b1c759974684828cff82b4b24ee429',
        'painel.css': '61a52bcd75d2b48bb5729c9cb0a2d67761b30e959d74f7eae87584ac07dfd41a',
        'test_profissionais.py': '748a15e174ad30ad956e06d2a6432dad21526ad7ade0180e2d5200d2e0be99ff'}

def materialize(download):
    for name, expected in SUMS.items():
        f = HERE / name
        if not f.exists():
            require(download, 'Ausente componente local '+name)
            url = 'https://raw.githubusercontent.com/rafhael100/imagine-ai-agents/'+REVISION+'/dev/profissionais/'+name
            data = subprocess.check_output(['curl','-qfsS','--max-time','25','--max-filesize','120000',url],timeout=30)
            require(digest(data)==expected, 'Conteúdo divergente '+name)
            with f.open('xb') as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
        require(digest(check_permissions(f).read_bytes()) == expected, 'Revisar '+name)
    space = {'__file__': str(HERE/'build.py'), '__name__':'build'}
    exec((HERE/'build.py').read_bytes(),space)
    return space['build']


def isolated_tests():
    # Apenas arquivos da revisão verificada e dados sintéticos. Não usa o DB do cliente.
    script = ("import sys,unittest;sys.path.insert(0,"+repr(str(HERE))+");"
              "import test_profissionais;unittest.main(module=test_profissionais)")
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
    require(b'/via-conta/entrar/agents' in request('agents','/via-conta/entrar'), 'Entrada de Agentes indisponível')
    for name in ('portal','crm'):
        path='/via-conta/entrar/'+name
        start=request(name,'/via-conta/entrar')
        token=re.search(br'name="chave" value="([0-9a-f]{64})"',start)
        require(token and path.encode() in start, 'Não iniciou '+name)
        form=request('whatsapp',path,name,b'chave='+token[1])
        require(b'expired677' in form and b'id="signin"' in form, 'Login ausente '+name)
        screen=request('whatsapp',path)
        require(b'data-entry677' in screen and b'id="signin"' not in screen, 'Reinício ausente '+name)
    print('HTTPS Agentes, Portal e CRM, chave inicial, formulário e recuperação conferidos')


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
    backup = ops / 'profissionais-v1.before'
    with (x.D/'lock').open('a') as lock, (ops/'cliente52/qa/lock').open('a') as qa:
        for fd in (lock, qa):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        active = path.read_bytes()
        base = check_permissions(backup).read_bytes() if backup.exists() else active
        require(b'def centralAdminDev(' in base and b'def render25(' in base and b'R106' in base and b'def site81(path,nonce):' in base, 'Base Dev não reconhecida')
        require(b'def restartEntry677(' in base and b'professionalsPilot' not in base, 'Base da Conta divergente')
        build = materialize(action in ('plan','apply'))
        updated = build(base)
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
for dest in ('portal','crm'):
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
    body=dict(kind='profissionais',op='read',id='b'*32,v=0,data={})
    call=g['dispatch40']
    for scope,staff,role,user in [(('outra','titular-teste'),False,'',''),(('ficticia','titular-teste'),True,'titular','outro')]:
        try:call(None,scope,staff,None,body,role,user)
        except PermissionError:pass
        else:raise RuntimeError('Escopo aberto')
    for staff in (True,False):
        r=call(None,('ficticia','titular-teste'),staff,None,body,'titular' if staff else '','operador' if staff else '')
        assert len(r['lab']['jobs'])==5
    assert (pathlib.Path(root)/'profissionais-lab-v1.sqlite').stat().st_mode&0o777==0o600
"""
        probe = subprocess.run(['runuser','-u','imagine-conta21','-g','www-data','-G','imagine-conta21',
                                '--','python3','-IBu','-'],input=script.encode(),capture_output=True,timeout=60)
        require(probe.returncode == 0, 'Ensaio local da Conta falhou')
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
