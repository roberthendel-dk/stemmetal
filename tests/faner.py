"""Browsertest af fanerne i Stemmetals-værksted. Kræver Python-pakken playwright og Chrome. Kør: python3 tests/faner.py"""
from playwright.sync_api import sync_playwright
import tempfile,pathlib,json,re,html
APP=(pathlib.Path(__file__).parent.parent/'index.html').as_uri(); O=tempfile.mkdtemp()+'/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1300,'height':950}); g=c.new_page(); err=[]
    g.on('pageerror',lambda e:err.append(str(e))); g.on('console',lambda m:m.type=='error' and err.append(m.text))
    navne=lambda:g.evaluate("pr.tabs.map(t=>t.name)"); PR=lambda:json.loads(g.evaluate("JSON.stringify(tjekProjekt(samle()))"))
    klik=lambda n:g.click('.fane>button:text-is(%s)'%json.dumps(n))
    def ny(valg,navn): g.click('#nyfane'); g.click(f'#menu button:text-is("{valg}")'); g.fill('#fanenavn',navn); g.keyboard.press('Enter')
    def adm(valg): g.click('.mere3'); g.click(f'#menu button:text-is("{valg}")')
    def kode(omfang='alle',f='0'):
        g.click('#export'); g.select_option('#omfang',omfang) if g.is_visible('#omfang') else None; g.select_option('#format',f); k=g.input_value('#code'); g.click('#close'); return k
    g.goto(APP); assert navne()==['Grafik 1'] and g.is_disabled('#test') and g.locator('[data-d=titleMode]').is_hidden()
    # 1 og 15: én fane giver samme kode som uden faner
    g.click('#eks'); assert kode()==g.evaluate('iframe()') and 'radio' not in kode() and g.is_hidden('#omfang')
    # med én fane vises kun knappen til at tilføje en
    assert g.locator('.fane').count()==0 and g.inner_text('#faner')=='+ Tilføj fane'; g.screenshot(path=O+'en-fane.png')
    ny('Ny tom grafik','Ekstra'); assert g.locator('.fane').count()==2; klik('Grafik 1')
    # omdøb med dobbeltklik, fortryd og gentag
    g.dblclick('.fane>button'); g.fill('#fanenavn','Personlige stemmer'); g.keyboard.press('Enter'); assert navne()==['Personlige stemmer','Ekstra']; g.click('#undo'); assert navne()==['Grafik 1','Ekstra']; g.click('#redo'); assert navne()==['Personlige stemmer','Ekstra']
    g.dblclick('.fane>button'); g.fill('#fanenavn','Forkert'); g.keyboard.press('Escape'); assert navne()==['Personlige stemmer','Ekstra']
    klik('Ekstra'); adm('Slet'); assert navne()==['Personlige stemmer'] and g.locator('.fane').count()==0; g.click('#msg button')
    # duplikér: kopien er uafhængig
    ny('Duplikér nuværende grafik','Kopi'); assert navne()==['Personlige stemmer','Kopi'] and PR()['tabs'][0]['chart']==PR()['tabs'][1]['chart']
    g.fill('[data-s=title]','Kun i kopien'); g.fill('input[data-valg="2025"]','9'); g.click('[data-v=kurve]'); g.click('#ny'); a,k=[t['chart'] for t in PR()['tabs']]; assert a['title']!='Kun i kopien' and a['punkter'][0]['t']['2025']['k']==1874 and a['visning']=='soejler' and len(a['punkter'])==1 and k['visning']=='kurve'
    klik('Personlige stemmer'); assert g.input_value('[data-s=title]')=='Borgmesterens stemmetal er mere end firedoblet' and g.get_attribute('[data-v=soejler]','aria-pressed')=='true'
    klik('Kopi'); assert g.input_value('[data-s=title]')=='Kun i kopien'; g.click('[data-v=kurve]'); g.click('#eks')
    # fortryd går til den fane, der blev ændret, og faneskift er ikke et trin
    klik('Personlige stemmer'); g.fill('[data-s=kilde]','Kilde: Test'); klik('Kopi'); g.click('#undo'); assert PR()['tabs'][0]['chart']['kilde']==''; g.click('#redo'); assert PR()['tabs'][0]['chart']['kilde']=='Kilde: Test'
    # tom fane kommer ikke med, før den har tal
    ny('Ny tom grafik','Rangliste & "top"'); assert 'ingen tal' in g.inner_text('#faner') and kode().count('type=&quot;radio')==2; g.click('#export'); assert 'Uden tal' in g.inner_text('#info') and g.locator('#omfang option').nth(1).is_disabled(); g.click('#close'); g.click('[data-v=liste]'); g.click('#eks')
    # rækkefølge med menu og med træk og slip
    adm('Flyt til venstre'); assert navne()==['Personlige stemmer','Rangliste & "top"','Kopi']; g.click('#undo'); assert navne()[2].startswith('Rang'); g.click('#redo'); adm('Flyt til højre'); assert navne()[2].startswith('Rang')
    g.drag_and_drop('.fane:nth-child(3)','.fane:nth-child(1)',target_position={'x':4,'y':10}); assert navne()==['Rangliste & "top"','Personlige stemmer','Kopi'],navne(); g.click('#undo'); assert navne()==['Personlige stemmer','Kopi','Rangliste & "top"']
    # menuen kan bruges fra tastaturet
    g.focus('#nyfane'); g.keyboard.press('Enter'); g.keyboard.press('ArrowDown'); assert g.evaluate('document.activeElement.textContent')=='Duplikér nuværende grafik'; g.keyboard.press('Escape'); assert g.locator('#menu').count()==0 and g.evaluate('document.activeElement.id')=='nyfane'
    g.wait_for_timeout(500); g.screenshot(path=O+'editor.png')
    # standardfane
    klik('Kopi'); adm('Vis først for læseren'); assert 'vises først' in g.inner_text('.fane.valgt')
    # den samlede kode: ingen scripts, ingen eksterne kilder, gyldig og med unikke ID'er
    K=kode(); src=html.unescape(re.search(r'srcdoc="([^"]*)"',K)[1])
    for forbudt in ('<script','javascript:','onclick','onchange','onload','allow-scripts','postMessage','<link','@import','url(','src="http','<iframe'): assert forbudt not in src,forbudt
    assert not re.search(r'<[^>]*\son\w+=',src) and 'sandbox=""' in K and K.count('<iframe')==1 and not re.search(r'srcdoc="[^"]*[<>]',K) and src.count('http')==src.count('http://www.w3.org/2000/svg')
    ids=re.findall(r'\sid="([^"]*)"',src); assert len(ids)==3==len(set(ids)) and all(re.fullmatch(r'[a-z][\w-]*',i) for i in ids) and set(re.findall(r'<label for="([^"]*)"',src))==set(ids) and 'Rangliste &amp; &quot;top&quot;' in src
    # hvad læseren ser: ét panel ad gangen, standardfanen først, ingen beskæring og næsten ingen tom plads under den højeste
    MÅL="""()=>{let v=e=>getComputedStyle(e).display!=='none',S=[...document.querySelectorAll('section')].filter(v),a=document.querySelector('.st-faner'),l=[...document.querySelectorAll('.st-faner label')].map(e=>e.getBoundingClientRect());return{paneler:S.map(e=>e.getAttribute('aria-label')),svg:[...S[0].querySelectorAll('svg')].filter(v).length,smal:!!S[0].querySelector('.st-smal')&&v(S[0].querySelector('.st-smal')),bund:S[0].getBoundingClientRect().bottom,h:innerHeight,b:innerWidth,sb:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,højre:Math.max(...l.map(r=>r.right)),aktiv:[...document.querySelectorAll('.st-faner label')].filter(e=>getComputedStyle(e).fontWeight==='700').map(e=>getComputedStyle(e).borderBottomColor+e.textContent)}}"""
    def prøv(K,navn,vent,bredder=(300,320,360,375,414,447,449,520,598,599,600,601,640,760,900,1100)):
        f=O+navn+'.html'; open(f,'w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+K); h=c.new_page(); h.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
        for w in bredder:
            h.set_viewport_size({'width':w,'height':1000}); h.goto(pathlib.Path(f).as_uri()); fr=h.frames[1]; bunde=[]
            d=fr.evaluate(MÅL); assert d['paneler']==[vent['først']],(navn,w,d)
            for n in vent['faner']:
                fr.locator('.st-faner label').filter(has_text=re.compile('^'+re.escape(n)+'$')).click(); d=fr.evaluate(MÅL)
                assert d['paneler']==[n] and d['svg']==1 and d['aktiv']==['rgb(246, 139, 31)'+n] and d['sb']<=d['b'] and d['højre']<=d['b'] and d['sh']<=d['h']+1 and d['bund']<=d['h']+.5,(navn,w,n,d)
                if vent.get('bred',True): assert d['smal']==(w<600),(navn,w,d)
                bunde.append(d['h']-d['bund'])
                if w in(375,760): h.screenshot(path=O+f'{navn}-{w}-{len(bunde)}.png')
            assert min(bunde)<=vent.get('luft',6),(navn,w,bunde)
        h.close()
    V={'først':'Kopi','faner':['Personlige stemmer','Kopi','Rangliste & "top"']}
    prøv(K,'egen',V)
    # tastatur: Tab til fanerne og piletaster skifter
    h=c.new_page(); h.goto(pathlib.Path(O+'egen.html').as_uri()); h.wait_for_timeout(300); h.keyboard.press('Tab'); h.wait_for_timeout(100); h.keyboard.press('ArrowRight'); h.wait_for_timeout(100); d=h.frames[1].evaluate(MÅL); assert d['paneler']==['Rangliste & "top"'],d; assert h.frames[1].evaluate("getComputedStyle(document.querySelector('.st-faner label:nth-child(3)')).outlineStyle")=='solid'; h.screenshot(path=O+'fokus.png'); h.close()
    # testknappen viser nøjagtig den kode, man kopierer. En rettelse slår den fra igen
    g.click('#test'); assert g.evaluate("$('paper').querySelector('iframe').srcdoc")==src and g.evaluate("$('paper').querySelector('iframe').getAttribute('sandbox')")=='' and g.evaluate("(()=>{let d=document.createElement('div');d.innerHTML=embedKode('alle',0);return d.innerHTML===$('paper').innerHTML})()")
    fr=g.query_selector('#paper iframe').content_frame(); fr.click('label >> nth=0'); assert fr.evaluate(MÅL)['paneler']==['Personlige stemmer']; g.screenshot(path=O+'test.png'); g.click('#test'); assert g.locator('#paper iframe').count()==0
    # mobilvisningen har alle faner
    g.click('#mobilvis'); fr=g.query_selector('#mobilramme iframe').content_frame(); fr.click('label >> nth=2'); d=fr.evaluate(MÅL); assert d['paneler']==['Rangliste & "top"'] and d['smal']; g.screenshot(path=O+'mobilvis.png'); g.click('#mobilluk')
    # fælles overskrift og forklaring
    g.select_option('[data-d=titleMode]','faelles'); assert g.input_value('[data-d=title]')==g.evaluate('s.title') and g.locator('[data-s=title]').is_hidden(); g.fill('[data-d=title]','Kampen om Næstved: tre kandidater, tre valg og én borgmester i spil'); g.select_option('[data-d=descriptionMode]','faelles'); g.fill('[data-d=description]','Sådan har vælgerne fordelt de personlige stemmer siden 2009. Tallene er opdigtede.')
    K=kode(); src=html.unescape(re.search(r'srcdoc="([^"]*)"',K)[1]); assert 'Tre kandidater, tre retninger' not in src and src.index('Kampen om')<src.index('class="st-faner"'); prøv(K,'faelles',V)
    assert 'Kampen om' in kode('denne') and 'Tre kandidater, tre retninger' not in kode('denne')
    g.select_option('[data-d=titleMode]','begge'); assert 'Underoverskrift' in g.inner_text('[data-egen=titleMode]') and 'Tre kandidater, tre retninger' in kode(); prøv(kode(),'begge',V); g.locator('#paper').screenshot(path=O+'begge-editor.png')
    g.select_option('[data-d=titleMode]','ingen'); g.select_option('[data-d=descriptionMode]','ingen'); src=kode(); assert 'Kampen om' not in src and 'Tre kandidater, tre retninger' not in src and 'Opdigtet eksempel' not in src; prøv(src,'ingen',V)
    g.select_option('[data-d=titleMode]','begge')
    # projektfil
    with g.expect_download() as d: g.click('[data-gem=json]')
    d.value.save_as(O+'p.json'); F=json.load(open(O+'p.json')); assert F['version']==2 and [t['name'] for t in F['data']['tabs']]==V['faner'] and F['data']['sharedSettings']['titleMode']=='begge'; før,fk=PR(),kode()
    g.wait_for_timeout(600); g.reload(); assert kode()==fk; g.click('#reset'); g.set_input_files('#file',O+'p.json'); g.wait_for_timeout(200); assert PR()==før and kode()==fk
    # skjult fane kommer ikke med, men bliver i projektet
    klik('Kopi'); adm('Skjul for læseren'); src=kode(); assert src.count('type=&quot;radio')==2 and 'Kopi' not in src and 'vises først' in g.inner_text('.fane:nth-child(1)'); g.screenshot(path=O+'skjult.png'); klik('Personlige stemmer'); adm('Skjul for læseren')
    # én synlig fane: samme kode som uden faner
    assert kode()==g.evaluate("med(pr.tabs[2],()=>iframe())") and 'radio' not in kode() and 'De fik flest personlige stemmer' in kode() and g.locator('[data-d=titleMode]').is_hidden()
    klik('Rangliste & "top"'); g.click('.mere3'); assert g.locator('#menu button:text-is("Skjul for læseren")').is_disabled(); g.keyboard.press('Escape'); klik('Kopi'); adm('Vis for læseren igen'); klik('Personlige stemmer'); adm('Vis for læseren igen'); assert kode()==fk
    # eksport
    def gem(e,valg=None):
        with g.expect_download() as d:
            g.click(f'[data-gem={e}]')
            if valg: g.click(f'#menu button:text-is("{valg}")')
        f=O+(valg or 'fil').replace(' ','_')[:18]+'.'+e; d.value.save_as(f); return f
    x=open(gem('pdf','Alle aktive faner som separate sider'),'rb').read(); assert x.count(b'/Type/Page/')==3 and b'/Count 3' in x; assert open(gem('pdf','Aktuel fane'),'rb').read().count(b'/Type/Page/')==1
    gem('svg'); gem('png'); t=open(gem('html','Samlet interaktiv grafik med alle faner')).read(); assert '<script' not in t and t.count('type="radio"')==3
    h=c.new_page(); h.goto(pathlib.Path(O+'Samlet_interaktiv_.html').as_uri()); h.click('label >> nth=2'); assert h.evaluate(MÅL)['paneler']==['Rangliste & "top"']; h.screenshot(path=O+'html.png'); h.close(); assert 'radio' not in open(gem('html','Aktuel grafik')).read()
    # to samlede grafikker i samme artikel, både som iframe og som ren HTML
    A,A1=kode(),kode(f='1'); klik('Kopi'); g.fill('[data-s=kilde]','Anden'); B,B1=kode(),kode(f='1'); f=O+'artikel.html'; open(f,'w').write('<!doctype html><meta charset="utf-8"><body>'+A1+B1+A+B); h=c.new_page(); h.goto(pathlib.Path(f).as_uri())
    ids=h.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.id)"); assert len(ids)==6==len(set(ids)); syn="[...document.querySelectorAll('section')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.getAttribute('aria-label'))"
    assert h.evaluate(syn)==['Kopi','Kopi']; h.locator('label').nth(2).click(); assert h.evaluate(syn)==['Rangliste & "top"','Kopi']; h.frames[1].click('label >> nth=0'); assert h.frames[1].evaluate(MÅL)['paneler']==['Personlige stemmer'] and h.frames[2].evaluate(MÅL)['paneler']==['Kopi']; h.close()
    # blandede bredder og baggrunde, og alle smalle
    g.select_option('[data-s=bredde]','smal'); g.select_option('[data-s=bg]','#ffffff'); prøv(kode(),'blandet',{**V,'bred':False,'luft':8}); fr=None
    for n in V['faner']: klik(n); g.select_option('[data-s=bredde]','smal')
    prøv(kode(),'smalle',{**V,'bred':False,'luft':8})
    # mange faner med lange navne
    for i in range(9): ny('Duplikér nuværende grafik',f'Kommune nummer {i+1} med langt navn til test'[:40])
    N=navne(); assert len(N)==12; g.evaluate("()=>{for(let t of pr.tabs)t.chart.bredde='bred';sync();commit()}"); prøv(kode(),'mange',{'først':'Kopi','faner':[N[0],N[5],N[11]],'luft':45},(320,375,520,599,600,760,1100)); g.screenshot(path=O+'mange-editor.png')
    # slet: advarsel ved indhold, fortryd, og den sidste kan ikke slettes
    n=len(navne()); adm('Slet'); assert g.is_visible('#sletdialog'); g.click('#sletnej'); assert len(navne())==n; adm('Slet'); g.click('#sletja'); assert len(navne())==n-1; g.click('#undo'); assert len(navne())==n
    ny('Ny tom grafik','Tom'); adm('Slet'); assert g.is_hidden('#sletdialog') and len(navne())==n
    g.evaluate("()=>{pr=nytProjekt(init());s=aktiv().chart;sync();commit()}"); assert g.locator('.mere3').count()==0
    # gammel projektfil og gammel lagring bliver til den første fane
    g.click('#eks'); gl=PR()['tabs'][0]['chart']; tegning=g.evaluate('tegnAlt().t'); json.dump({'format':'stemmetal-projekt','version':1,'data':gl},open(O+'gammel.json','w')); g.click('#reset'); g.set_input_files('#file',O+'gammel.json'); g.wait_for_timeout(200); assert navne()==['Grafik 1'] and g.evaluate('tegnAlt().t')==tegning and PR()['tabs'][0]['chart']==gl
    h=c.browser.new_context().new_page(); h.goto(APP); h.evaluate("d=>{addEventListener('pagehide',()=>localStorage.setItem('stemmetals-vaerksted',d))}",json.dumps(gl)); h.reload(); assert h.evaluate('tegnAlt().t')==tegning; h.close()
    # filer udefra bliver kontrolleret
    assert g.evaluate("[{tabs:[]},{tabs:[{chart:{}}]},{tabs:[null]}].map(tjekProjekt)")==[None]*3 and g.evaluate("(()=>{let c=init(),r=tjekProjekt({activeTabId:'x',sharedSettings:{titleMode:'constructor',title:5},tabs:[{id:'\"><b',name:'<i>',visible:false,chart:c},{id:'ta',chart:c},{id:'ta',chart:c}]});return[r.tabs.map(t=>/^t[a-z0-9]+$/.test(t.id)),new Set(r.tabs.map(t=>t.id)).size,r.sharedSettings.titleMode+r.sharedSettings.title,r.activeTabId===r.tabs[0].id]})()")==[[True]*3,3,'egen',True]
    ny('Ny tom grafik','X'); g.dblclick('.fane>button'); g.fill('#fanenavn','<img src=x onerror=alert(1)>'); g.keyboard.press('Enter'); assert g.locator('#faner img').count()==0
    m=b.new_page(viewport={'width':375,'height':800}); m.goto(APP); m.click('#eks'); m.click('#nyfane'); m.click('#menu button >> nth=1'); m.keyboard.press('Enter'); m.screenshot(path=O+'mobileditor.png'); assert m.evaluate('document.documentElement.scrollWidth')<=375
    assert not err,err; b.close(); print('Alle fanetest bestået. Filer:',O)
