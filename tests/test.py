"""Browsertest af Stemmetals-værksted. Kræver Python-pakken playwright og Chrome. Kør: python3 tests/test.py"""
from playwright.sync_api import sync_playwright
import tempfile,pathlib
APP=(pathlib.Path(__file__).parent.parent/'index.html').as_uri(); O=tempfile.mkdtemp()+'/'
KANT="""fo=>{let d=document.createElement('div');d.style.width=FORM[fo].w+'px';d.innerHTML=tegnAlt(fo).t;document.body.append(d);let w=FORM[fo].w,o=d.getBoundingClientRect(),T=[...d.querySelectorAll('text')].map(t=>{let b=t.getBoundingClientRect();return{t:t.textContent,x:b.x-o.x,y:b.y-o.y,w:b.width,h:b.height}});d.remove();
let ud=T.filter(b=>b.x<36||b.x+b.w>w-36||b.y<0||b.y+b.h>o.height).map(b=>'kant: '+b.t);T.forEach((a,i)=>T.slice(i+1).forEach(b=>{let x=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),y=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);if(x>1.5&&y>5.5)ud.push('overlap: '+a.t+' / '+b.t)}));return ud}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1300,'height':950}); g=c.new_page(); err=[]
    g.on('pageerror',lambda e:err.append(str(e))); g.on('console',lambda m:m.type=='error' and err.append(m.text))
    def gem(e,n):
        with g.expect_download() as d: g.click(f'[data-gem={e}]')
        d.value.save_as(O+n)
    def igen(): # Under pres kan Chrome give en ældre kopi af lageret ved genindlæsning. Det gemte må stadig ikke gå tabt
        J="JSON.stringify(tjek(s))"; g.wait_for_timeout(600); f=g.evaluate(J)
        for _ in range(4):
            g.reload()
            if g.evaluate(J)==f: return
            g.wait_for_timeout(500)
        raise AssertionError('Arbejdet blev ikke gemt')
    def kant(hvad):
        for fo in ('smal','bred'):
            fejl=g.evaluate(KANT,fo); assert not fejl,(hvad,fo,fejl[:5])
    def vis(v): g.click(f'[data-v={v}]')
    T=lambda:g.evaluate("tegnAlt().t.replaceAll('\u00a0',' ')")
    g.goto(APP); assert g.is_disabled('#export')
    # orange er standard, og sort, egen farve og partifarver kan vælges
    g.fill('[data-p=n]','A'); g.select_option('[data-p=p]','S'); g.fill('input[data-valg="2025"]','9'); F=lambda:g.evaluate("farve(s.punkter[0],'2025')"); assert F()=='#f58b1b' and g.is_hidden('#egen')
    g.select_option('#farve','#231f20'); assert F()=='#231f20'; g.select_option('#farve','egen'); g.fill('#egen','#12ab34'); assert F()=='#12ab34' and '#12ab34' in T() and '#f58b1b' not in T(); igen(); assert F()=='#12ab34' and g.is_visible('#egen')
    assert g.evaluate("[{partifarver:true},{partifarver:false,color:'#0064af'},{farve:'x'},{farve:'egen',egen:'red'}].map(o=>tjek({v:1,valg:[],punkter:[],...o})).map(r=>r.farve+r.egen)")==['parti#c2185b','#0064af#c2185b','#f58b1b#c2185b','egen#c2185b']
    g.click('#reset'); g.select_option('#farve','parti'); g.click('#msg button')
    # skriv tal i hånden. Enter går til næste felt
    g.fill('[data-p=n]','Anna Eksempel'); g.select_option('[data-p=p]','S')
    g.click('input[data-valg="2009"]')
    for t in ('412','655','1.204','1688','1 874'): g.keyboard.type(t); g.keyboard.press('Enter')
    K="s.punkter.map(q=>s.valg.map(v=>celle(q,v).k))"; assert g.evaluate(K)==[[412,655,1204,1688,1874]]
    assert 'Fra 412 i 2009 til 1.874 i 2025: +1.462 (+355 %)' in T() and 'Anna Eksempel (S)' in T()
    # søjlernes højde svarer til tallene
    H=g.evaluate("[...document.querySelectorAll('#paper rect[fill=\"#F04D46\"]')].map(e=>+e.getAttribute('height'))"); assert all(abs(h/H[-1]-k/1874)<.002 for h,k in zip(H,[412,655,1204,1688,1874])),H
    # ulæseligt tal bliver ikke gættet
    g.fill('input[data-valg="2025"]','1.87'); g.keyboard.press('Tab'); assert g.is_visible('#msg') and g.evaluate(K)[0][4] is None; g.fill('input[data-valg="2025"]','1874'); g.keyboard.press('Tab'); assert g.is_hidden('#msg')
    assert g.evaluate("['1204','1.204','12.345','1.234.567','0','-','','1,5','1.20','12x','-5'].map(t=>læsTal(t)??(t===''?'tom':'fejl'))")==[1204,1204,12345,1234567,0,'-','tom','fejl','fejl','fejl','fejl']
    # ændring, note, partiskift og valg uden opstilling
    g.select_option('[data-s=aendring]','antal'); assert '+243' in T() and '+186' in T(); g.select_option('[data-s=aendring]','procent'); assert '+59 %' in T()
    g.click('[data-mere="2009"]'); g.fill('.mere input','Ikke valgt'); g.select_option('.mere select','SF'); assert 'Ikke valgt' in T() and '#C52E26' in T() and '>SF<' in T()
    g.fill('input[data-valg="2013"]','-'); assert 'Stillede' in T() and '+59 %' not in T() and T().count('Ikke oplyst')==0; g.screenshot(path=O+'skift.png'); kant('skift')
    # ændringen springer aldrig hen over et valg uden tal
    assert g.evaluate("ændring(s.punkter[0],'2017')")=='' and g.evaluate("ændring(s.punkter[0],'2021')")=='+40\u00a0%'
    vis('kurve'); assert g.locator('#paper path').count()==2; kant('hul i kurve'); g.screenshot(path=O+'ene-kurve.png')
    # lodret: samme tal, liggende søjler, hele partinavnet og lange noter
    vis('soejler'); g.click('[data-r=lodret]'); assert 'I parentes' not in T() and '(+' in T(); g.check('[data-s=aendtekst]'); H=g.evaluate("[...document.querySelectorAll('#paper rect[fill=\"#F04D46\"]')].map(e=>+e.getAttribute('width'))"); assert len(H)==3 and all(abs(h/H[-1]-k/1874)<.002 for h,k in zip(H,[1204,1688,1874])),H
    assert 'Socialistisk Folkeparti · Ikke valgt' in T() and 'Stillede ikke op' in T() and 'I parentes: ændring siden valget før' in T(); kant('lodret'); g.click('[data-r=vandret]'); assert 'Under årstallet' in T()
    assert not g.evaluate("erLodret('smal')"); g.evaluate("()=>{s.punkter[0].t['2021'].u='Blev borgmester efter et konstituerende møde, der varede hele natten'}"); assert g.evaluate("erLodret('smal')&&!erLodret('bred')"); kant('lang note'); g.click('#undo')
    # tomt felt fjerner hele linjen over tallene, også når enheden skifter
    assert 'Personlige stemmer ved kommunalvalg. Under' in T() and 'ved kommunalvalg' in g.inner_text('#fvisvalg'); g.uncheck('[data-s=visvalg]'); assert 'Personlige stemmer. Under' in T() and 'ommunalvalg' not in T(); igen(); assert not g.is_checked('[data-s=visvalg]'); g.check('[data-s=visvalg]'); assert g.evaluate('tjek({v:1,valg:[],punkter:[]}).visvalg')
    M=g.input_value('[data-s=maal]'); g.click('[data-r=lodret]'); g.fill('[data-s=maal]',''); assert 'I parentes: ændring' in T() and 'ommunalvalg' not in T(); g.uncheck('[data-s=aendtekst]'); assert 'ommunalvalg' not in T() and 'parentes' not in T() and '(+' in T(); kant('uden linje'); g.locator('#paper svg').screenshot(path=O+'uden.png'); g.fill('[data-s=maal]',M); g.click('[data-r=vandret]')
    # navnet over grafikken kan skjules, når der kun er én, og bemærkningen står over kilden
    BEM='Kommunalvalget i 2001 fandt sted i den daværende Næstved Kommune. Fra valget i 2005 omfattede vælgergrundlaget også de tidligere kommuner Fladså, Fuglebjerg, Holmegaard og Suså.'; g.fill('[data-s=bem]',BEM); g.fill('[data-s=kilde]','Kilde: Test')
    for v,ret in (('soejler','vandret'),('soejler','lodret'),('kurve','')):
        vis(v); ret and g.click(f'[data-r={ret}]'); assert 'Anna Eksempel (S)</text>' in T(); g.uncheck('[data-s=visnavn]'); assert 'Anna Eksempel (S)</text>' not in T() and 'Anna Eksempel (S)' in T() and 'Fra 412' in T() and T().index('Kommunalvalget i 2001 fandt',T().index('</title>'))<T().rindex('Kilde: Test</text>'); kant(('bemærkning',v,ret)); g.locator('#paper svg').screenshot(path=O+f'bem-{v}-{ret}.png'); v=='soejler' and ret=='vandret' and igen(); assert not g.is_checked('[data-s=visnavn]') and g.input_value('[data-s=bem]')==BEM; g.check('[data-s=visnavn]')
    assert 'italic' not in T(); g.check('[data-s=bemkursiv]'); g.check('[data-s=bemlille]'); assert T().count('font-size="12" font-weight="400" fill="#5f5852" font-style="italic"')>=2; kant('kursiv'); g.locator('#paper svg').screenshot(path=O+'kursiv.png')
    gem('pdf','bem.pdf'); vis('soejler'); g.click('[data-r=vandret]'); g.fill('[data-s=bem]',''); g.fill('[data-s=kilde]',''); assert 'fandt sted' not in T() and g.evaluate("tjek({v:1,valg:[],punkter:[]}).visnavn")
    # en lang sætning kan stå i linjen over tallene og bliver delt over flere linjer
    L='Ved tre ud af de seneste fire valg har Anna Eksempel fået flere personlige stemmer end ved valget før, og ved det seneste kommunalvalg blev det til flere end nogen anden kandidat i kommunen'; h0=g.evaluate("document.querySelector('[data-s=maal]').offsetHeight"); g.fill('[data-s=maal]',L+'\n'); g.uncheck('[data-s=visvalg]'); assert g.evaluate("målt()").startswith(L) and g.evaluate("document.querySelector('[data-s=maal]').offsetHeight")>h0+30; kant('lang linje'); g.screenshot(path=O+'langlinje.png'); igen(); assert g.input_value('[data-s=maal]').strip()==L; g.check('[data-s=visvalg]'); g.fill('[data-s=maal]',M)
    # valgår
    g.fill('#valgtekst','2005'); g.click('#nytvalg button'); assert g.evaluate('s.valg')[0]=='2005'; g.click('[data-fjernvalg="2009"]'); assert g.is_visible('#msg') and '2009' not in g.evaluate('s.valg'); g.click('#undo'); assert g.evaluate(K)[0][:2]==[None,412]
    g.select_option('[data-s=type]','fv'); assert g.is_visible('#msg') and '2025' in g.evaluate('s.valg'); g.click('#reset'); g.select_option('[data-s=type]','fv'); assert g.evaluate('s.valg')==['2011','2015','2019','2022','2026']; g.click('#reset')
    # indsæt fra tekst
    def ind(t):
        g.click('#ind'); g.fill('#indtekst',t); return g.inner_text('#indinfo')
    assert 'Linje 2' in ind('Bo Opdigtet (V)\n2021: tolv') and g.is_disabled('#indok'); g.click('#indluk')
    assert 'findes ikke' in ind('Bo Opdigtet (Q)\n2021: 12'); g.click('#indluk'); assert 'mangler et navn' in ind('2021: 12'); g.click('#indluk')
    ind('Anna Eksempel (S)\n2017: 812\n2021: 1.204, Valgt\n2025: 1.874, Borgmester\n\nBo Opdigtet (A)\n2021: -\n2025: 760'); g.click('#indok')
    assert g.evaluate(K)==[[None,None,812,1204,1874],[None,None,None,'-',760]] and g.evaluate("s.punkter.map(q=>q.p)")==['S','S'] and g.evaluate("s.punkter[0].t['2021'].u")=='Valgt'
    ind('Navn\tParti\t2005\t2021\t2025\nBo Opdigtet\tV\t55\t400\t760\nCarla Prøve\tSocialistisk Folkeparti\t\t590\t1.010'); g.click('#indok')
    assert g.evaluate("s.punkter.length")==3 and g.evaluate("s.punkter[1].t['2005'].k")==55 and g.evaluate("s.punkter[1].p+s.punkter[2].p")=='VSF' and g.is_visible('#msg')
    ind('Dan Demo (K): 1.122\nEva Forsøg\tDF\t655'); g.click('#indok'); assert g.evaluate("s.punkter.slice(3).map(q=>q.p+q.t['2025'].k)")==['K1122','DF655']
    # rangliste med delt plads, begrænsning og andet valg
    vis('liste'); g.evaluate("()=>{s.punkter[4].t['2025'].k=1010;færdig()}"); assert g.evaluate("rangeret().map(e=>e.nr)")==[1,2,3,3,5]
    g.check('[data-s=plads]'); g.select_option('[data-s=aendring]','antal'); assert '(+670)' in T() and 'ændring siden' not in T(); g.check('[data-s=aendtekst]'); assert 'ændring siden 2021' in T(); g.select_option('#listevalg','2021'); assert 'kommunalvalget 2021' in T() and g.evaluate("rangeret().length")==3 and 'uden tal i 2021' in g.inner_text('#status')
    # projektfil og genindlæsning
    gem('json','p.json'); f=T(); igen(); assert T()==f; g.click('#reset'); g.set_input_files('#file',O+'p.json'); g.wait_for_timeout(200); assert T()==f
    # eksemplerne og alle filer
    for v in ('soejler','kurve','liste','lodret'):
        igen(); vis('soejler' if v=='lodret' else v); v=='lodret' and g.click('[data-r=lodret]'); g.click('#eks'); kant(v); g.screenshot(path=O+v+'.png')
        for e in ('png','pdf','svg','html'): gem(e,f'{v}-ud.{e}')
    # grupperede søjler: samme farve til samme person, lodret når der ikke er plads
    g.click('#reset'); assert g.is_hidden('#fgruppe'); g.click('[data-r=vandret]'); g.click('#ny'); g.click('[data-g="1"]'); g.click('#eks'); assert g.evaluate("grup()&&!erLodret('bred')&&erLodret('smal')")
    G=lambda:g.evaluate("[...document.querySelectorAll('#paper g[data-valg]')].filter(e=>e.querySelectorAll('rect').length>1).map(e=>[+e.dataset.i,K(s.punkter[e.dataset.i],e.dataset.valg),+e.querySelectorAll('rect')[1].getAttribute(s.retning==='lodret'?'width':'height'),e.querySelectorAll('rect')[1].getAttribute('fill')])")
    for ret in ('vandret','lodret'):
        g.click(f'[data-r={ret}]'); X=[x for x in G() if x[1] is not None]; m0=max(X,key=lambda x:x[1]); assert len(X)==13 and all(abs(x[2]/m0[2]-x[1]/m0[1])<.004 for x in X) and len({(x[0],x[3]) for x in X})==3,X
        for far in ('#f58b1b','parti'): g.select_option('#farve',far); kant(('gruppe',ret,far)); g.locator('#paper svg').screenshot(path=O+f'gruppe-{ret}-{far[-5:]}.png')
        for e in ('pdf','png'): gem(e,f'gruppe-{ret}.{e}')
    g.evaluate("()=>{for(let q of s.punkter)q.p='S';show()}"); assert g.evaluate("new Set(gruppefarver(fyldt())).size")==3
    g.click('#export'); g.select_option('#format','0'); open(O+'embed-gruppe.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+g.input_value('#code')); g.click('#close'); h=c.new_page()
    for w in (320,375,700):
        h.set_viewport_size({'width':w,'height':1200}); h.goto(pathlib.Path(O,'embed-gruppe.html').as_uri()); h.wait_for_timeout(150); d=h.frames[1].evaluate('[document.documentElement.scrollHeight,innerHeight]'); assert abs(d[0]-d[1])<=2,(w,d)
        if w==375: h.screenshot(path=O+'gruppe-mobil.png')
    h.close(); igen(); g.click('[data-g="0"]'); g.click('[data-r=vandret]'); g.click('#eks')
    # stablede søjler: delene passer til tallene, totalen er summen, og den udelades, når et tal mangler
    g.click('#reset'); g.click('#ny'); g.click('[data-g="2"]'); g.click('#eks'); assert g.is_hidden('#faendring') and g.is_visible('#gnote')
    for ret in ('vandret','lodret'):
        g.click(f'[data-r={ret}]'); X=[x for x in g.evaluate("[...document.querySelectorAll('#paper g[data-valg]')].map(e=>[+K(s.punkter[e.dataset.i],e.dataset.valg),+e.querySelector('rect').getAttribute(s.retning==='lodret'?'width':'height')+1.5])")]; m0=max(X); assert len(X)==13 and all(abs(x[1]/m0[1]-x[0]/m0[0])<.004 for x in X),X
        assert all('>%s<'%t in T() for t in ('792','1.110','2.024','2.898','3.474')); kant(('stabel',ret)); g.locator('#paper svg').screenshot(path=O+f'stabel-{ret}.png'); gem('pdf',f'stabel-{ret}.pdf')
    g.fill('#punkter>li[data-n="1"] input[data-valg="2025"]',''); assert '>3.474<' not in T() and '>2.884<' not in T() and '>?<' in T() and 'mindst ét af tallene' in T(); kant('stabel mangler'); igen(); assert g.get_attribute('[data-g="2"]','aria-pressed')=='true'
    assert g.evaluate("['#000000','#ffffff','#00583C','#f58b1b'].map(påFarve)")==['#ffffff','#000000','#ffffff','#000000']
    g.click('[data-g="0"]'); g.click('[data-r=vandret]'); g.click('#eks')
    # stablede søjler i grupper: partiet afgør søjlen, og feltet Søjle slår det
    g.click('#reset'); g.click('#ny'); g.click('[data-g="3"]'); g.click('#eks')
    for ret in ('vandret','lodret'):
        g.click(f'[data-r={ret}]'); assert g.evaluate("erLodret('bred')")==(ret=='lodret')
        assert all('>%s<'%t in T() for t in ('792','2.560','2.464','1.665')) and T().count('>S<')==5 and T().count('>V<')==5,ret; kant(('hold',ret)); g.locator('#paper svg').screenshot(path=O+f'hold-{ret}.png'); gem('pdf',f'hold-{ret}.pdf')
    X=g.evaluate("[...document.querySelectorAll('#paper g[data-valg]')].map(e=>[K(s.punkter[e.dataset.i],e.dataset.valg),+e.querySelector('rect').getAttribute('width')+1.5])"); m0=max(X); assert len(X)==20 and all(abs(x[1]/m0[1]-x[0]/m0[0])<.004 for x in X)
    g.select_option('#farve','parti'); assert g.evaluate("new Set(gruppefarver(fyldt())).size")==4; kant('hold parti'); g.locator('#paper svg').screenshot(path=O+'hold-parti.png'); g.select_option('#farve','#f58b1b')
    g.fill('#punkter>li[data-n="1"] [data-p=s]','Listen'); assert g.evaluate("stakke(fyldt()).map(e=>e[0])")==['S','Listen','V'] and '>Listen<' in T() and g.get_attribute('#punkter>li[data-n="2"] [data-p=s]','placeholder')=='V'; kant('hold tre'); g.locator('#paper svg').screenshot(path=O+'hold-tre.png'); f=T(); igen(); assert T()==f
    # farveforklaringen kan skjules i alle tre slags grupper, men navnene er stadig i teksten til skærmlæsere
    for gr in '123':
        g.click(f'[data-g="{gr}"]')
        for ret in ('vandret','lodret'): g.click(f'[data-r={ret}]'); assert 'Anna Eksempel (S)</text>' in T(); g.uncheck('[data-s=visforkl]'); assert 'Anna Eksempel (S)</text>' not in T() and 'Anna Eksempel (S)' in T() and 'siden 2009' not in T(); kant(('uden forklaring',gr,ret)); g.locator('#paper svg').screenshot(path=O+f'uden-forkl-{gr}-{ret}.png'); g.check('[data-s=visforkl]')
    # søjlernes navne kan skjules, og med kun én søjle forsvinder de af sig selv
    for ret in ('vandret','lodret'): g.click(f'[data-r={ret}]'); assert '>Listen<' in T(); g.uncheck('[data-s=visstak]'); assert '>Listen<' not in T() and '>V<' not in T() and 'I alt Listen' not in T(); kant(('uden navne',ret)); g.locator('#paper svg').screenshot(path=O+f'uden-navne-{ret}.png'); g.check('[data-s=visstak]')
    g.evaluate("()=>{var gem=JSON.stringify(s);window.gem=gem;for(let q of s.punkter){q.p='';q.s=''}show()}"); assert '>Andre<' not in T() and 'Andre' not in T(); g.evaluate("()=>{s=JSON.parse(window.gem);sync()}"); assert '>Listen<' in T()
    g.evaluate("()=>{for(let i of [2,3])s.punkter[i].t['2009'].k='-';sync()}"); assert '>–<' in T() and 'ingen stillede op' in T()
    g.click('[data-g="0"]'); g.click('[data-r=vandret]'); igen()
    # en gammel fane må ikke skrive oven i en nyere
    igen(); g2=c.new_page(); g2.goto(APP); g.fill('[data-s=title]','Nyeste'); g.wait_for_timeout(600); g2.close(run_before_unload=True); g.wait_for_timeout(300); assert 'Nyeste' in g.evaluate("localStorage.getItem('stemmetals-vaerksted')")
    # rækkefølgen er orange, grå, sort
    assert g.evaluate("(()=>{let f=s.farve;s.farve='#f58b1b';let r=gruppefarver([nyt(),nyt(),nyt()]);s.farve='#231f20';r.push(...gruppefarver([nyt(),nyt(),nyt()]));s.farve=f;return r})()")==['#f58b1b','#7d7873','#231f20','#231f20','#f58b1b','#7d7873']
    # pulserende punkt: bevæger sig i browseren uden scripts, men er ikke med i PNG og PDF
    igen(); g.click('[data-g="0"]'); g.click('[data-r=vandret]'); g.click('#eks'); assert 'st-puls' not in T() and g.is_hidden('#ftempo')
    vis('soejler'); g.click('[data-mere="2025"]'); g.check('[data-c=puls]'); g.select_option('[data-s=tempo]','hurtig'); assert T().count('class="st-puls"')==1 and '1.2s' in T() and 'fill="none" stroke="#f58b1b"' in T()
    BEV="e=>new Promise(ok=>{let f=()=>getComputedStyle(e).%s,a=f();setTimeout(()=>ok(a!==f()),150)})"
    assert g.locator('#paper .st-puls').evaluate(BEV%'strokeWidth'); g.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=300})"); g.locator('#paper svg').screenshot(path=O+'puls-soejle.png')
    assert 'puls' not in g.evaluate('stille(tegnAlt().t)') and g.evaluate("tjek(JSON.parse(JSON.stringify(s))).punkter[0].t['2025'].puls") is True; kant('puls')
    f=c.new_page(); open(O+'puls.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+g.evaluate('iframe()')); f.goto(pathlib.Path(O,'puls.html').as_uri()); f.wait_for_timeout(200); B="getComputedStyle(document.querySelector('.st-bred .st-puls')).strokeWidth"; w1=f.frames[1].evaluate(B); f.wait_for_timeout(170); assert w1!=f.frames[1].evaluate(B); f.close()
    g.emulate_media(reduced_motion='reduce'); assert g.evaluate("getComputedStyle(document.querySelector('#paper .st-puls')).animationName")=='none'; g.emulate_media(reduced_motion='no-preference')
    g.click('[data-r=lodret]'); assert T().count('class="st-puls"')==1; g.click('[data-r=vandret]'); vis('liste'); assert T().count('class="st-puls"')==1; vis('kurve'); assert T().count('<circle class="st-puls"')==1 and g.locator('#paper .st-puls').evaluate(BEV%'transform'); g.evaluate("document.getAnimations().forEach(a=>{a.pause();a.currentTime=300})"); g.locator('#paper svg').screenshot(path=O+'puls-kurve.png')
    gem('pdf','puls.pdf'); gem('png','puls.png'); vis('soejler'); g.click('#ny'); g.fill('#punkter>li[data-n="1"] [data-p=n]','Bo'); g.fill('#punkter>li[data-n="1"] input[data-valg="2025"]','900')
    for gr in '123': g.click(f'[data-g="{gr}"]'); assert [T().count('class="st-puls"'),g.click('[data-r=lodret]'),T().count('class="st-puls"'),g.click('[data-r=vandret]')]==[1,None,1,None],gr
    g.click('[data-g="0"]'); g.click('#eks')
    # farve til én politiker og til én søjle
    g.click('#reset'); g.click('#eks'); C=lambda:g.evaluate("s.valg.map(v=>farve(s.punkter[0],v))"); FP='#punkter>li[data-n="0"] [data-p=f]'
    assert C()==['#f58b1b']*5 and g.input_value(FP)=='#f58b1b' and g.locator('[data-std=""]').is_hidden(); g.fill(FP,'#112233'); assert C()==['#112233']*5
    g.click('[data-mere="2025"]'); assert g.input_value('[data-c=f]')=='#112233'; g.fill('[data-c=f]','#c0ffee'); assert C()==['#112233']*4+['#c0ffee'] and '#c0ffee' in T(); g.locator('#paper svg').screenshot(path=O+'farver.png'); g.locator('#punkter>li').first.screenshot(path=O+'farvekort.png'); f=T(); igen(); assert T()==f
    g.click('[data-std=""]'); assert C()==['#f58b1b']*4+['#c0ffee']; g.click('[data-mere="2025"]'); g.click('[data-std="2025"]'); assert C()==['#f58b1b']*5
    g.click('#ny'); g.click('[data-g="2"]'); g.click('#eks'); g.fill(FP,'#112233'); assert g.evaluate("gruppefarver(fyldt())[0]")=='#112233' and T().count('fill="#112233"')==6
    assert g.evaluate("tjek({v:1,valg:['2021'],punkter:[{f:'red',t:{'2021':{k:1,f:'\"><b'}}}]}).punkter[0]")=={'n':'','p':'','f':'','s':'','stor':False,'t':{'2021':{'k':1,'p':'','u':'','f':''}}}
    g.click('[data-g="0"]'); g.click('#eks')
    # lokalliste
    g.select_option('#farve','parti')
    g.click('summary'); g.click('#nyliste'); g.fill('[data-f=fork]','L'); g.fill('[data-f=navn]','Lokallisten'); g.keyboard.press('Tab'); g.click('b >> nth=0'); g.select_option('#punkter>li[data-n="0"] [data-p=p]',label='L · Lokallisten'); assert 'Anna Eksempel (L)' in T() and '#6b7280' in T()
    g.click('.lokal button'); assert 'Anna Eksempel<' in T(); g.click('#undo'); assert '(L)' in T()
    # procent
    g.click('#reset'); vis('soejler'); g.select_option('[data-s=enhed]','procent'); g.select_option('[data-p=p]','V'); g.fill('input[data-valg="2021"]','21,4'); g.fill('input[data-valg="2025"]','18,9'); g.select_option('[data-s=aendring]','antal')
    assert '21,4' in T() and '–2,5' in T() and '–2,5 procentpoint' in T() and '>Venstre<' in T(); g.fill('input[data-valg="2025"]','101'); assert g.evaluate(K)[0][4] is None
    g.fill('input[data-valg="2025"]','18,9'); g.select_option('[data-s=enhed]','stemmer'); assert g.evaluate(K)[0][3:]==[None,None] and g.is_visible('#msg')
    # embed ved forskellige bredder
    for v in ('soejler','lodret','kurve','liste'):
        vis('soejler' if v=='lodret' else v); v!='kurve' and v!='liste' and g.click('[data-r=%s]'%('lodret' if v=='lodret' else 'vandret')); g.click('#eks'); g.click('#export'); codes=[]
        for i in '0123': g.select_option('#format',i); codes.append(g.input_value('#code'))
        g.click('#close'); assert '<script' not in ''.join(codes) and 'data-i' not in ''.join(codes)
        open(O+f'embed-{v}.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+codes[0]); h=c.new_page()
        for w in (320,375,598,599,600,700,900):
            h.set_viewport_size({'width':w,'height':1200}); h.goto(pathlib.Path(O,f'embed-{v}.html').as_uri()); h.wait_for_timeout(150)
            d=h.frames[1].evaluate('[document.documentElement.scrollHeight,innerHeight,[...document.querySelectorAll("body>div>svg")].findIndex(e=>getComputedStyle(e).display!=="none")]')
            assert abs(d[0]-d[1])<=2 and d[2]==(1 if w<600 else 0),(v,w,d)
            if w==375: h.screenshot(path=O+f'embed-{v}.png')
        h.close()
    # svære tilfælde: lange navne, store tal, mange valg, samme parti og tætte kurver
    FYLD="""([n,m,max])=>{let v=[...Array(m)].map((_,i)=>String(1981+i*4));s={...init(),title:'En overskrift, der er så lang, at den skal deles over to linjer',legend:'Opdigtet eksempel',valg:v,aendring:'antal',aendtekst:true,plads:true,kilde:'Kilde: Opdigtede tal fra en meget lang kildeangivelse til test',punkter:[...Array(n)].map((_,i)=>({n:i%3?'Kandidat Nummer '+i:'Anne-Margrethe Opdigtet Speciallægepraksis '+i,p:['S','V','SF','S'][i%4],stor:false,t:Object.fromEntries(v.map((x,j)=>[x,{k:(i+j)%7===5?'-':(i+j)%11===9?null:Math.round(max*(.5+.5*Math.sin(i+j))),p:j<2&&i%5===1?'LA':'',u:j%3?'':'Valgt til borgmester'}]))}))};sync();commit()}"""
    for n,m,mx in ((1,12,123456),(2,5,99999),(3,4,1800),(4,5,1800),(7,8,250),(12,6,30000),(40,5,1200)):
        igen(); g.evaluate(FYLD,[n,m,mx]) # Chrome bremser mange downloads fra samme side
        assert n==1 or g.evaluate("(()=>{s.visning='kurve';return new Set(fyldt().map(q=>farve(q,'1981'))).size})()")==min(n,7)
        for v in ('soejler','kurve','liste','lodret'):
            vis('soejler' if v=='lodret' else v); v=='lodret' and g.click('[data-r=lodret]'); kant((n,m,v))
        if n>1:
            for ret in ('vandret','lodret'): g.click(f'[data-r={ret}]') if g.is_visible('#fretning') else None; g.evaluate("()=>{s.gruppe=true;show()}"); kant((n,m,'gruppe',ret)); g.evaluate("()=>{s.stabel=true;show()}"); kant((n,m,'stabel',ret)); g.evaluate("()=>{s.hold=true;show()}"); kant((n,m,'hold',ret)); g.evaluate('()=>{s.stabel=s.hold=false}')
            g.evaluate('()=>{s.gruppe=false;show()}')
        for v in ('soejler','kurve','liste'):
            vis(v)
            if n in(4,12,1): g.locator('#paper svg').screenshot(path=O+f'svaer-{n}-{v}.png'); gem('pdf',f'svaer-{n}-{v}.pdf')
    g.check('#punkter>li[data-n="0"] [data-p=stor]'); assert '#cbbfb0' in T()
    # filer udefra bliver kontrolleret
    assert g.evaluate("""(()=>{let r=tjek({v:1,valg:['2021','__proto__',5,'2021'],visning:'constructor',lister:[{id:'egen-a',fork:'<b>',navn:'x',farve:'#12345"'}],punkter:[{n:'<i>',p:'egen-a',t:{'2021':{k:-4,u:7}}},{t:{'2021':{k:12.5}}},{t:{'2021':{k:7}}}]});return[r.valg,r.visning,r.lister.length,r.punkter.map(q=>q.t['2021'].k),r.punkter[0].p]})()""")==[['2021'],'soejler',0,[None,None,7],'']
    g.fill('[data-s=title]','<img src=x onerror=alert(1)> & "test"'); assert g.locator('#paper img').count()==0
    m=b.new_page(viewport={'width':375,'height':800}); m.goto(APP); m.click('#eks'); m.screenshot(path=O+'mobilapp.png',full_page=True); assert m.evaluate('document.documentElement.scrollWidth')<=375
    assert not err,err; b.close(); print('Alle test bestået. Filer:',O)
