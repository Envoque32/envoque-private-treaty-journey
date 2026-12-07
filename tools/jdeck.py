"""Deck layout: with each of the three cards open in turn, at nine widths, every text run of the deck sits inside the page pad, below the 60px header and above the foot row."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; bad=0;n=0
JS="""()=>{const s=document.getElementById('dealing');const d=s.querySelector('.deck');const pad=parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft);const foot=s.querySelector('.mfoot').getBoundingClientRect().top;let l=1e9,t=1e9,r=0,b=0;
 const w=document.createTreeWalker(d,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('[hidden]'))continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects())if(q.width>1){l=Math.min(l,q.left);t=Math.min(t,q.top);r=Math.max(r,q.right);b=Math.max(b,q.bottom)}}
 return {l,t,r,b,pad,foot,vw:innerWidth,on:d.closest('.beat').classList.contains('is-on')}}"""
async def main():
    global bad,n
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(414,896),(390,844),(360,740),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1000)
            await pg.evaluate("(()=>{const e=document.getElementById('dealing');scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*.5)})()"); await pg.wait_for_timeout(900); gaps=[]
            for k in range(3):
                await pg.click(f'#dealing .deck li:nth-child({k+1}) .dbtn'); await pg.wait_for_timeout(300); r=await pg.evaluate(JS); n+=1
                ok=r['on'] and r['l']>=r['pad']-1 and r['r']<=r['vw']-r['pad']+1 and r['t']>=60 and r['b']<=r['foot']-4; gaps.append(round(r['foot']-r['b']))
                if not ok: bad+=1; print('FAIL',w,'card',k+1,{x:round(v) if isinstance(v,float) else v for x,v in r.items()})
            print(f'{w}x{h}: three cards, gap to foot row {gaps}'); await pg.close()
        await b.close()
    print('DECK CHECKS',n,'ISSUES',bad)
asyncio.run(main())
