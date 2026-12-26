"""Adaptação incremental da área autenticada. Nenhuma rota ou cookie novo."""
import ast
from pathlib import Path
D=Path(__file__).resolve().parent


def once(data,find,replacement):
    if data.count(find)!=1:raise ValueError('Versão de painel divergente')
    return data.replace(find,replacement)


def build(raw):
    code=raw.decode()
    line,=[l for l in code.splitlines() if l.startswith('TEMPLATE25=')]
    expr=ast.parse(line).body[0].value
    while isinstance(expr,ast.Call) and isinstance(expr.func,ast.Attribute) and expr.func.attr=='replace':
        expr=expr.func.value
    html=ast.literal_eval(expr)
    tail=line.encode()[expr.end_col_offset:].decode()
    html=once(html,'</style></head>',(D/'painel.css').read_text()+'\n</style></head>')
    key='Object.assign(workViews,{central41,'
    html=once(html,key,(D/'painel.js').read_text()+'\n'+key)
    code=once(code,line,'TEMPLATE25='+repr(html)+tail)
    pos='def dispatch40(db,scope,staff,raw,b,role,user):\n'
    engine=(D/'profissionais.py').read_text()
    hook="""
    if b.get('kind')=='profissionais':
        require(globals().get('ENV56')=='dev' and globals().get('PROD56') is False)
        require(scope==(O,P) and (not staff or (user==ADMIN26 and role=='titular' and role40(db,user)==role)))
        require(set(b)=={'kind','op','id','v','data'})
        import os,stat
        path=DB.parent/'profissionais-lab-v1.sqlite'
        try:
            fd=os.open(path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
            try:
                info=os.fstat(fd)
                require(stat.S_ISREG(info.st_mode) and info.st_uid==os.geteuid() and info.st_nlink==1 and not info.st_mode&0o077)
            finally:os.close(fd)
            with closing(sqlite3.connect(path,timeout=4)) as lab:
                return professionalsPilot['request'](lab,scope,staff,b['op'],b['data'],b['v'],b['id'])
        except professionalsPilot['Denied'] as exc:
            raise Invalid25(str(exc)) from None
        except (OSError,sqlite3.Error):
            raise Invalid25('Laboratório indisponível. Atualize para consultar o resultado.') from None
"""
    injection="professionalsPilot={}\nexec("+repr(engine)+",professionalsPilot)\n"
    code=once(code,pos,injection+pos+hook)
    compile(code,'api.py','exec')
    return code.encode()
