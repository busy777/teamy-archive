import threading,http.server,functools,os,sys
sys.path.insert(0,os.path.join(os.getcwd(),'pylibs'))
from playwright.sync_api import sync_playwright
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory='repo')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8770),handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
exe=os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-linux64/chrome-headless-shell')
R=[]
def chk(name,cond,detail=''):
    R.append((name,bool(cond),detail))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
    for w in (390,1180):
        ctx=b.new_context(viewport={'width':w,'height':1000})
        pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://127.0.0.1:8770/index.html'); pg.wait_for_timeout(2500)
        chk(f'{w} no JS errors',not errs,str(errs[:2]))
        chk(f'{w} rows 50',pg.evaluate("document.querySelectorAll('#tbody tr').length")==50)
        chk(f'{w} total pill', '1,433' in pg.evaluate("document.getElementById('resultPill').textContent"))
        # search variants
        for q,exp in [('1433',None),('2026-12-31',None),('constructor',0),('愛美',None),('收藏',0)]:
            pg.fill('#search',q); pg.wait_for_timeout(600)
            n=pg.evaluate("document.querySelectorAll('#tbody tr').length")
            if exp is not None: chk(f'{w} search {q}={exp}',n==exp,f'got {n}')
            else: chk(f'{w} search {q} hits',n>0,f'got {n}')
        pg.click('#clearSearch'); pg.wait_for_timeout(500)
        # chips tri-state
        pg.click("[data-cat='member']"); pg.wait_for_timeout(600)
        chk(f'{w} member filter',pg.evaluate("document.querySelectorAll('#tbody tr').length")>0)
        pg.click("[data-cat='member']"); pg.wait_for_timeout(600)
        chk(f'{w} member neg', '1,219' in pg.evaluate("document.getElementById('resultPill').textContent"),pg.evaluate("document.getElementById('resultPill').textContent"))
        pg.click('#resetBtn'); pg.wait_for_timeout(600)
        # random
        pg.click('#randomBtn'); pg.wait_for_timeout(600)
        chk(f'{w} random 1 row',pg.evaluate("document.querySelectorAll('#tbody tr').length")==1)
        pg.click('#randomBtn'); pg.wait_for_timeout(600)
        chk(f'{w} random redraw 1 row',pg.evaluate("document.querySelectorAll('#tbody tr').length")==1)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        pg.click('#resetBtn'); pg.wait_for_timeout(600)
        chk(f'{w} reset 50 rows',pg.evaluate("document.querySelectorAll('#tbody tr').length")==50)
        # pagination next
        pg.evaluate("document.querySelectorAll('#pages .page-btn')[1]?.click()"); pg.wait_for_timeout(600)
        chk(f'{w} page2 first num',pg.evaluate("document.querySelector('#tbody tr td')?.textContent") not in (None,'','1'))
        # covers loaded
        chk(f'{w} cover imgs',pg.evaluate("[...document.querySelectorAll('#tbody img')].filter(i=>i.src.startsWith('data:')).length")>0)
        ctx.close()
    b.close()
srv.shutdown()
for n,ok,d in R: print(('PASS' if ok else 'FAIL'),n,d if not ok else '')
print('total',len(R),'fail',sum(1 for _,ok,_ in R if not ok))
