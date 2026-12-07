"""Toy test, Private Treaty Stage B.
JOURNEY (1440, 390): each of five steps lights alone with its printed heading and line, the dot matches; tip drawer closed by default, click opens with the printed tip, Enter closes.
PROCESS (six widths): title beat rail hidden; stops 1..10 tick k lit, k-1 done, printed heading and line shown, rail below the header and 8px or more above the text; tip beat ten done.
 INK: the word reads Pencil and the line is dashed on the title and stops 1 and 2; from stop 3 (Exchange) it reads Ink and is solid, and stays so at the middle of every later chapter;
 it is Pencil in the journey chapter. FUNDAMENTALS: five-part bar follows the five printed headings. OFFER: the letter is hidden on the title; at point k exactly k lines are written
 and the printed heading shows; at the pro tip all five plus the signature; the letter is below the header, inside the pad and touches no text. DECK (1440, 390): first card open;
 click, Enter, click each open one card alone showing its printed paragraphs.
--break strips the click handlers, removes the Exchange ink step and reads the lit tick one place out."""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
D=json.load(open('qa/stageB_data.json')); TIP='Clarity upfront = fewer regrets later.'
R=[0,0]
def chk(ok,msg):
    R[1]+=1
    if not ok: R[0]+=1; print('FAIL',msg)
RAIL="""(sid)=>{const s=document.getElementById(sid);const on=s.querySelector('.beat.is-on');const st=s.querySelector('.prail,.fbar,.oletter');const t=[...st.querySelectorAll('li')];
 const runs=[];const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1){top=Math.min(top,q.top);runs.push([q.left,q.top,q.right,q.bottom])}}
 const B=st.getBoundingClientRect();let rb=B.bottom,rt=B.top;t.forEach(li=>{const q=(li.firstElementChild||li).getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top)});
 const hit=runs.filter(x=>Math.min(B.right+6,x[2])-Math.max(B.left-6,x[0])>0&&Math.min(rb+6,x[3])-Math.max(rt-6,x[1])>0).length;
 const P=document.getElementById('pulse');
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:st.classList.contains('is-show'),here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  written:t.filter(l=>{const m=getComputedStyle(l,'::after').transform;return m&&m!=='none'&&parseFloat(m.split('(')[1])>0.99}).length,
  h:(on.querySelector('.b-step')||{}).textContent,l:(on.querySelector('.pline')||{textContent:''}).textContent,eb:(on.querySelector('.eyebrow')||{}).textContent,top:rt,bottom:rb,left:B.left,right:B.right,textTop:top,hit,
  vw:innerWidth,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft),word:document.getElementById('inkword').textContent,dash:getComputedStyle(document.getElementById('pl2')).strokeDasharray,state:P.dataset.state}}"""
async def go(pg,sid,frac,wait=1000):
    await pg.evaluate("([s,f])=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*f)}",[sid,frac]); await pg.wait_for_timeout(wait)
async def page(b,w,h):
    pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300)
    if BRK: await pg.evaluate("(()=>{document.querySelectorAll('.tipbtn,.dbtn').forEach(b=>b.replaceWith(b.cloneNode(true)));document.getElementById('process').removeAttribute('data-inkstep')})()")
    return pg
def here(r): return [r['here'][0]+1] if (BRK and r['here']) else r['here']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1440,900),(390,844)):
            pg=await page(b,w,h)
            for k in range(5):
                await go(pg,'journey',(k+.5)/5,700)
                r=await pg.evaluate("""()=>{const s=document.getElementById('journey');const li=[...s.querySelectorAll('#jpath li')];const on=li.map((l,i)=>l.classList.contains('is-on')?i:-1).filter(i=>i>=0);
                  return {step:s.dataset.step,on,h:li.map(l=>l.querySelector('h3').textContent),p:li.map(l=>l.querySelector('p').textContent),dots:[...s.querySelectorAll('.dots i')].map((d,i)=>d.classList.contains('is-on')?i:-1).filter(i=>i>=0),word:document.getElementById('inkword').textContent}}""")
                chk(r['step']==str(k+1) and r['on']==[k] and r['dots']==[k] and r['h']==[x[0] for x in D['journey']] and r['p']==[x[1] for x in D['journey']] and r['word']=='Pencil',f'{w} journey step {k+1}: {r["step"]} {r["on"]} {r["dots"]} {r["word"]}')
            T="(()=>{const b=document.querySelector('#journey .tipbtn'),t=document.getElementById('tip1');return [b.getAttribute('aria-expanded'),t.hidden,t.textContent,t.getBoundingClientRect().height>0]})()"
            t0=await pg.evaluate(T); await pg.click('#journey .tipbtn',timeout=4000); await pg.wait_for_timeout(250); t1=await pg.evaluate(T)
            await pg.focus('#journey .tipbtn'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(250); t2=await pg.evaluate(T)
            chk(t0[:3]==['false',True,TIP] and t1==['true',False,TIP,True] and t2[:2]==['false',True],f'{w} tip drawer {t0[:2]} {t1[:2]} {t2[:2]}')
            # deck
            await go(pg,'dealing',1.5/3,900)
            S="[...document.querySelectorAll('#dealing .dbtn')].map(b=>{const p=document.getElementById(b.getAttribute('aria-controls'));return [b.getAttribute('aria-expanded'),p.hidden,b.textContent,[...p.querySelectorAll('p')].map(x=>x.textContent),p.getBoundingClientRect().height>0]})"
            s0=await pg.evaluate(S); chk([x[0] for x in s0]==['true','false','false'] and s0[0][4] and [x[2] for x in s0]==[d[0] for d in D['deal']],f'{w} deck default {[x[0] for x in s0]}')
            for k in (1,2,0):
                sel=f'#dealing .deck li:nth-child({k+1}) .dbtn'
                if k==2: await pg.focus(sel); await pg.keyboard.press('Enter')
                else: await pg.click(sel,timeout=4000)
                await pg.wait_for_timeout(300); s=await pg.evaluate(S)
                chk([x[0] for x in s]==['true' if i==k else 'false' for i in range(3)] and [x[1] for x in s]==[i!=k for i in range(3)] and s[k][4] and s[k][3]==D['deal'][k][1],f'{w} deck card {k+1} {[(x[0],x[1]) for x in s]}')
            await pg.close(); print(f'{w}x{h}: journey 5 steps, tip drawer, deck 4 states')
        for w,h in ((1920,1080),(1440,900),(1280,720),(768,1024),(390,844),(320,640)):
            pg=await page(b,w,h); g1=g2=1e9
            for k in range(12):
                await go(pg,'process',(k+.5)/12); r=await pg.evaluate(RAIL,'process'); st=k-1
                if k==0: ok=r['beat']==0 and not r['show']
                elif k<=10: ok=r['beat']==k and r['show'] and here(r)==[st] and r['done']==st and r['h']==D['process'][st][0] and r['l']==D['process'][st][1]
                else: ok=r['beat']==11 and r['here']==[] and r['done']==10
                if k>=1: g=r['textTop']-r['bottom']; g1=min(g1,g); ok=ok and g>=8 and r['top']>=60
                chk(ok,f'{w} process beat {k}: {r["beat"]} {r["here"]} {r["done"]} {r["h"]!r} {r["l"]!r} gap {round(r["textTop"]-r["bottom"])}')
                ink=k>=3
                chk(r['word']==('Ink' if ink else 'Pencil') and (r['dash'] in ('none','')) == ink and r['state']==('ink' if ink else 'pencil'),f'{w} ink at process beat {k}: word {r["word"]} dash {r["dash"]}')
            for sid in ('fundamentals','offer','dealing'):
                await go(pg,sid,.5,600); r=await pg.evaluate("[document.getElementById('inkword').textContent,getComputedStyle(document.getElementById('pl2')).strokeDasharray]"); chk(r[0]=='Ink' and r[1] in ('none',''),f'{w} ink stays in {sid}: {r}')
            for k in range(7):
                await go(pg,'fundamentals',(k+.5)/7); r=await pg.evaluate(RAIL,'fundamentals'); st=k-1
                if k==0: ok=r['beat']==0 and not r['show']
                elif k<=5: ok=r['beat']==k and r['show'] and here(r)==[st] and r['done']==st and r['eb']==D['fund'][st]
                else: ok=r['beat']==6 and r['here']==[] and r['done']==5 and r['eb']=='Pro tip:'
                if k>=1: g=r['textTop']-r['bottom']; g2=min(g2,g); ok=ok and g>=8 and r['top']>=60
                chk(ok,f'{w} fundamentals beat {k}: {r["beat"]} {r["here"]} {r["done"]} {r["eb"]!r}')
            lw=0
            for k in range(7):
                await go(pg,'offer',(k+.5)/7,1300); r=await pg.evaluate(RAIL,'offer'); st=k-1
                if k==0: ok=r['beat']==0 and not r['show']
                elif k<=5: ok=r['beat']==k and r['show'] and here(r)==[st] and r['done']==st and r['written']==k and r['eb']==D['offer'][st]
                else: ok=r['beat']==6 and here(r)==[5] and r['written']==6 and r['eb']=='Pro tip:'
                if k>=1: lw=r['right']-r['left']; ok=ok and r['hit']==0 and r['top']>=60 and r['right']<=r['vw']-r['pad']+1 and 50<=lw<=100 and 1.2<=(r['bottom']-r['top'])/lw<=1.36
                chk(ok,f'{w} offer beat {k}: {r["beat"]} here {r["here"]} written {r["written"]} {r["eb"]!r} touches text {r["hit"]} top {round(r["top"])}')
            print(f'{w}x{h}: process 12 beats (rail to text {round(g1)}px), ink turns at stop 3, fundamentals 7 beats (bar to text {round(g2)}px), offer letter {round(lw)}px wide'); await pg.close()
        await b.close()
    print('TOY CHECKS',R[1],'ISSUES',R[0])
try: asyncio.run(main())
except Exception as e: print('FAIL stopped: an action could not be performed:',str(e).split('\n')[0][:140]); print('TOY CHECKS',R[1]+1,'ISSUES',R[0]+1,'(stopped early)')
