"""Exercita o adaptador na cópia privada R41 reconstruída, com duas sessões de teste."""
import json, os, tempfile, uuid, secrets, sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from build import build

def fixture(folder):
    path=Path(os.environ['AIA_REFERENCE'])
    ids=[str(uuid.uuid4()) for _ in range(5)]+['empresa@example.test']
    Path(folder,'titular.json').write_text(json.dumps(ids))
    g={'__name__':'teste'}
    code=build(path.read_bytes()).decode().replace('/opt/imagine-conta21',folder).replace('/var/lib/imagine-conta21',folder)
    exec(code,g)
    g.update(ENV56='dev',PROD56=False)
    return g

def lab(browser,w,admin=False):
    with tempfile.TemporaryDirectory() as folder:
        g=fixture(folder)
        access=g['Access']()
        access.tag352=lambda:'demo'
        access.time352=lambda key:900
        host=g['ORIGIN']['agents']
        cookie=g['AUTH']+'='+secrets.token_hex(32)
        pg=browser.new_page(viewport=dict(width=w,height=910),locale='pt-BR')
        errors=[]
        pg.on('pageerror',lambda err:errors.append(str(err)))
        pg.set_default_timeout(3200)
        def serve(route):
            req=route.request
            url=urlsplit(req.url)
            if url.path not in ('/via-conta/painel','/via-conta/gestao','/implantacoes'):
                return route.fulfill(status=404,body='')
            access.headers={'X-Owner':g['ADMIN26'],'Content-Type':'application/json',
                            'X-CSRF-TOKEN':req.all_headers().get('x-csrf-token','')}
            body,kind,_=g['service26'](access,req.method=='GET',req.headers.get('origin',''),cookie,req.post_data or '','',admin)
            route.fulfill(body=body,content_type='application/json' if kind=='json' else 'text/html')
        pg.route('**/*',serve)
        def click(name,i=0):
            (pg if admin else pg.locator('#proIA')).get_by_role('button',name=name,exact=True).nth(i).click()
            pg.wait_for_function('!document.body.inert')
            assert not errors,errors
            assert pg.locator(".tabsIA").evaluate("n=>n.getBoundingClientRect().bottom<=n.nextElementSibling.getBoundingClientRect().top+1"),name
            assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),name
        def shot(tag):
            if out:=os.getenv('AIA_EVIDENCE'):pg.screenshot(path=f'{out}/{w}-{tag}.png',full_page=True)
        def see(q):
            pg.locator('#proIA').get_by_text(q,exact=False).first.wait_for()
        try:
            pg.goto(host+'/via-conta/painel'+('' if admin else '#profissionais'))
            if admin:
                if not pg.locator('[data-route40=pilotIA]').is_visible():pg.locator('#toggle40').click()
                click('Profissionais · Dev')
                see('Pausar o laboratório')
                shot('admin')
                print('OK administrativo',w)
                return
            see('Simular pedido')
            pg.keyboard.press('Tab')
            assert pg.evaluate("document.activeElement.tagName!='BODY'")
            shot('inicio')
            click('Simular pedido')
            pg.locator('#proIA [name=confirm]').check()
            click('Aceitar pedido de teste')
            pg.locator('#proIA [name=confirm]').check()
            click('Simular pagamento')
            see('Personalizar')
            shot('catalogo')
            click('Personalizar')
            click('Salvar configuração')
            click('Testar agente')
            pg.locator('#proIA [name=confirm]').check()
            click('Ativar no laboratório')
            see('Usar agente')
            click('Usar agente')
            pg.locator('#proIA [name=consent]').check()
            click('Receber lead de teste')
            click('Qualificar no laboratório')
            see('AP-12')
            shot('revisao')
            pg.locator('#proIA [name=confirm]').check()
            click('Confirmar no CRM de teste')
            see('Recibo ')
            click('Memória')
            pg.locator('#proIA textarea[name=answer]').fill('Um corretor acompanha sua visita.')
            click('Salvar para revisão')
            click('Aprovar resposta')
            click('Consultar')
            see('0 chamadas')
            click('Resultados')
            shot('resultados')
            click('Consumo')
            click('Atualizar teto')
            click('Habilitar simulação')
            click('Atividades')
            click('Configurações')
            click('Meus agentes')
            click('Pausar')
            pg.reload()
            click('Meus agentes')
            see('Pausado')
            print('OK',w,'R41 · CSRF, pagamento fictício, SDR, recibo, FAQ, controles, pausa e recarga')
        except BaseException:
            print(errors,pg.locator('body').inner_text()[-680:])
            raise
        finally:pg.close()

if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.getenv('CHROMIUM') or None,args=['--disable-gpu','--no-zygote'])
        for w in (1440,768,390,320):
            lab(b,w)
            lab(b,w,True)
        b.close()
