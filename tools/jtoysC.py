"""Toy test, Private Treaty Stage C, at five widths.
MYTHS: each of eight cards shows the printed myth with the answer hidden before the middle of its beat and that card's printed answer (one only) after it; click and Enter toggle;
 the closed front sits inside the page pad, below the header, above the foot row. POWER: ten squares follow the ten printed move headings (square k lit, k-1 filled), squares
 below the header and 8px or more above the text; pro tip beat ten filled. CHECKLIST: ten boxes whose labels are exactly the ten printed move headings, title 'Buyer's checklist';
 ticking each raises the ring to k of 10, full only at 10, unticking drops it, Space works, rows 40px or taller, squares hidden, a reload leaves nothing ticked and nothing stored.
 The ink line reads Ink in all three chapters. --break strips the handlers and swaps two myth answers."""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
D=json.load(open('qa/stageC_data.json')); M=D['myths']; P=D['power']
R=[0,0]
def chk(ok,msg):
    R[1]+=1
    if not ok: R[0]+=1; print('FAIL',msg)
MY="""()=>{const s=document.getElementById('myths');const on=s.querySelector('.beat.is-on');const b=on.querySelector('.mbtn');if(!b)return {beat:[...s.querySelectorAll('.beat')].indexOf(on)};
 const open=[...on.querySelectorAll('.mans')].filter(a=>!a.hidden).map(a=>a.textContent);const r=document.createRange();r.selectNodeContents(b);const q=[...r.getClientRects()].filter(x=>x.width>1);
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),exp:b.getAttribute('aria-expanded'),q:b.textContent,open,l:Math.min(...q.map(x=>x.left)),r:Math.max(...q.map(x=>x.right)),t:Math.min(...q.map(x=>x.top)),b:Math.max(...q.map(x=>x.bottom)),
  foot:s.querySelector('.mfoot').getBoundingClientRect().top,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft),vw:innerWidth,word:document.getElementById('inkword').textContent}}"""
RAIL="""()=>{const s=document.getElementById('power');const on=s.querySelector('.beat.is-on');const st=s.querySelector('.fbar');const t=[...st.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 let rb=0,rt=1e9,rr=0;t.forEach(li=>{const q=li.getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top);rr=Math.max(rr,q.right)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:st.classList.contains('is-show'),op:getComputedStyle(st).opacity,here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  eb:(on.querySelector('.eyebrow')||{}).textContent,top:rt,bottom:rb,right:rr,textTop:top,vw:innerWidth,word:document.getElementById('inkword').textContent}}"""
CL="""()=>{const c=document.querySelector('#power .beat.cl');const bx=[...c.querySelectorAll('input')];return {title:c.querySelector('h3').innerText.replace(/\\s+/g,' ').trim().toLowerCase(),labels:bx.map(b=>b.nextElementSibling.textContent),checked:bx.filter(b=>b.checked).length,num:c.querySelector('.ring b').textContent,k:parseFloat(c.querySelector('.ring').style.getPropertyValue('--k')),full:c.classList.contains('is-full'),done:+c.dataset.done,minH:Math.min(...bx.map(b=>b.parentElement.getBoundingClientRect().height)),on:c.classList.contains('is-on'),sq:getComputedStyle(document.querySelector('#power .fbar')).opacity}}"""
async def go(pg,sid,frac,wait=650):
    await pg.evaluate("([sid,f])=>{const s=document.getElementById(sid);scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*f)}",[sid,frac]); await pg.wait_for_timeout(wait)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1440,900),(1280,720),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); pg.set_default_timeout(4000); await pg.goto(URL); await pg.wait_for_timeout(1300)
            if BRK: await pg.evaluate("(()=>{document.querySelectorAll('.mbtn,.ticks input').forEach(b=>b.replaceWith(b.cloneNode(true)));const a=document.querySelectorAll('.mans');const t=a[0].textContent;a[0].textContent=a[7].textContent;a[7].textContent=t})()")
            await go(pg,'tools',.5); chk(await pg.evaluate("document.getElementById('inkword').textContent")=='Ink',f'{w} ink in tools')
            for k in range(8):
                await go(pg,'myths',(2+k+.2)/10); r=await pg.evaluate(MY)
                chk(r.get('beat')==2+k and r['exp']=='false' and r['open']==[] and r['q']==M[k][0] and r['l']>=r['pad']-2 and r['r']<=r['vw']-r['pad']+2 and r['t']>=60 and r['b']<=r['foot']-4 and r['word']=='Ink',f'{w} myth {k+1} front {r}')
                await go(pg,'myths',(2+k+.7)/10); r=await pg.evaluate(MY)
                chk(r.get('beat')==2+k and r['exp']=='true' and r['open']==[M[k][1]] and r['q']==M[k][0],f'{w} myth {k+1} back {str(r)[:220]}')
                if k in (0,3,7):
                    await pg.click('#myths .beat.is-on .mbtn'); await pg.wait_for_timeout(200); r1=await pg.evaluate(MY)
                    await pg.focus('#myths .beat.is-on .mbtn'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200); r2=await pg.evaluate(MY)
                    chk(r1['exp']=='false' and r1['open']==[] and r2['exp']=='true' and len(r2['open'])==1,f'{w} myth {k+1} click/Enter toggle {r1["exp"]} {r2["exp"]}')
            g=1e9
            for k in range(12):
                await go(pg,'power',(k+.5)/13); r=await pg.evaluate(RAIL); st=k-1
                if k==0: ok=r['beat']==0 and not r['show']
                elif k<=10: ok=r['beat']==k and r['show'] and r['op']=='1' and r['here']==[st] and r['done']==st and r['eb']==P[st]
                else: ok=r['beat']==11 and r['here']==[] and r['done']==10 and r['eb']=='Pro tip:'
                if k>=1: gap=r['textTop']-r['bottom']; g=min(g,gap); ok=ok and gap>=8 and r['top']>=60 and r['word']=='Ink'
                chk(ok,f'{w} power beat {k} {r}')
            await go(pg,'power',12.5/13,900); c0=await pg.evaluate(CL)
            chk(c0['on'] and c0['title']=='buyer’s checklist' and c0['labels']==P and c0['checked']==0 and c0['num']=='0' and not c0['full'] and c0['minH']>=40 and c0['sq']=='0',f'{w} checklist start {c0}')
            for k in range(10):
                if k==3: await pg.focus(f'#power .ticks li:nth-child({k+1}) input'); await pg.keyboard.press('Space')
                else: await pg.click(f'#power .ticks li:nth-child({k+1}) label')
                await pg.wait_for_timeout(120); c=await pg.evaluate(CL)
                chk(c['checked']==k+1 and c['num']==str(k+1) and abs(c['k']-(k+1)/10)<0.001 and c['done']==k+1 and c['full']==(k==9),f'{w} checklist tick {k+1} {c["checked"]} {c["num"]} {c["full"]}')
            await pg.click('#power .ticks li:nth-child(2) label'); await pg.wait_for_timeout(120); c=await pg.evaluate(CL); chk(c['checked']==9 and c['num']=='9' and not c['full'],f'{w} checklist untick {c["num"]}')
            await pg.reload(); await pg.wait_for_timeout(1200); c=await pg.evaluate(CL); ls=await pg.evaluate("localStorage.length+sessionStorage.length+document.cookie.length")
            chk(c['checked']==0 and c['num']=='0' and ls==0,f'{w} after reload {c["checked"]} storage {ls}')
            print(f'{w}x{h}: 8 myth cards, power 12 beats (squares to text {round(g)}px), checklist 10 rows (smallest {round(c0["minH"])}px)'); await pg.close()
        await b.close()
    print('TOY CHECKS',R[1],'ISSUES',R[0])
try: asyncio.run(main())
except Exception as e: print('FAIL stopped: an action could not be performed:',str(e).split('\n')[0][:140]); print('TOY CHECKS',R[1]+1,'ISSUES',R[0]+1,'(stopped early)')
