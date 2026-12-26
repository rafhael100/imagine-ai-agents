"""Obter componentes verificados e simular as duas visões sem usar uma sessão da Conta."""
import hashlib,os,re,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SUMS = {
    "profissionais.py": "90d395a1d82763fe58f51abd3fb0c3f22b02587437de188e58341327d260de45",
    "painel.js": "4038726405567a0908462c431b3db6e4bc85fc81a86dd901eab24f93721ceb61",
    "painel.css": "3660f8151ca7a59a845b5b8bbe4bcedfbcc8bc49982368143631b3adb983ef6e",
    "test_profissionais.py": "748a15e174ad30ad956e06d2a6432dad21526ad7ade0180e2d5200d2e0be99ff",
    "test_implantacoes.py": "6bd73d0de7043442c4b01008607961cc8c0ce34b177c23768ce7985acb46b6a4",
    "test_memoria_extra.py": "0505067fb0f53e8cf4b2b9d9163b0d12139416a6633c6e6f9bb012323fdd0387",
    "test_percurso.py": "ae5ab5c9a03dfa85ba97e60c618d44da7e49cd7e6e8a6879dfa467173f25a168",
    "instalar.py": "1649742ebf9ee60518e99ff620cd35bef383af8db2ed574859621490d3744d73",
    "consumo.test.cjs": "7fbe8b81a9498021751cccb10e5319b568dbb90c3ca65c167fd27de4b56e2ee3",
    "implantacoes.test.cjs": "711202e47bebc4f3b0d8e96e9e4d23d271fa23a0aef349eb5b34b291730e04db",
    "navegador.cjs": "6bad3651e82bbf14a644ce5733e23e49687242362f7b5e06be11419f421f91a3"
}  # manifesto


def main(revision):
    assert sys.flags.isolated and __debug__ and os.geteuid()!=0
    assert re.fullmatch('[0-9a-f]{40}',revision)
    folder=ROOT/('ajuda-'+revision[:10])
    folder.mkdir(mode=0o700,exist_ok=True)
    for p in (ROOT,folder):
        assert p.resolve()==p and p.stat().st_uid==os.geteuid() and p.stat().st_mode&0o022==0
    for name,digest in SUMS.items():
        path=folder/name
        assert not path.is_symlink()
        if not path.exists():
            url='https://raw.githubusercontent.com/rafhael100/imagine-ai-agents/'+revision+'/dev/profissionais/'+name
            raw=subprocess.check_output(['curl','-qfsS','--max-time','25','--max-filesize','160000',url],timeout=30)
            assert hashlib.sha256(raw).hexdigest()==digest
            with path.open('xb') as stream:stream.write(raw)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    print('Integridade OK',folder.name,flush=True)
    subprocess.run(['python3','-IB','-c','import sys,unittest;sys.path.insert(0,sys.argv.pop());unittest.main(module=None)',
                    'test_profissionais','test_percurso','test_implantacoes','test_memoria_extra',str(folder)],
                   cwd=folder,check=True,timeout=40)
    for name in ('consumo.test.cjs','implantacoes.test.cjs'):
        subprocess.run(['node',str(folder/name)],cwd=folder,check=True,timeout=12)
    subprocess.run(['node',str(folder/'navegador.cjs')],cwd=ROOT,env=dict(os.environ,TMPDIR=str(ROOT)),check=True,timeout=135)
    print('Ensaio concluído',folder.name,flush=True)


if __name__=='__main__':
    main(sys.argv[1])
