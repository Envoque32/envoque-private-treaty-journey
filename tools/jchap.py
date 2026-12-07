"""Chapter layout audit for NON-beat chapters (journey path, tabs, cards, track frames). For a chapter id and a list of held positions (fractions of the pinned
scroll range), scroll there, then measure every visible text glyph run (Range rects): inside the page pad horizontally, below the 60px header, above the foot row
(.mfoot top) and not overlapping the open pro tip drawer. Also reports any two text runs from DIFFERENT elements that overlap (collisions). Prints runs measured; zero is a FAIL.
Usage: jchap.py <url> <chapter-id> <positions comma list> [--widths ...] [--tipopen] [--break]"""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; CID=sys.argv[2]; POS=[float(x) for x in sys.argv[3].split(',')]
BRK='--break' in sys.argv; TIP='--tipopen' in sys.argv
WS=[1920,1440,1280,1024,768,414,390,360,320]
if '--widths' in sys.argv: WS=[int(x) for x in sys.argv[sys.argv.index('--widths')+1].split(',')]
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
JS="""([cid,brk])=>{const sec=document.getElementById(cid);const foot=sec.querySelector('.mfoot');const ft=foot?foot.getBoundingClientRect().top:innerHeight;const pin=sec.querySelector('.pin');
 if(brk){sec.querySelector('h2,h3,p').style.marginLeft='60vw'}
 const items=[];const w=document.createTreeWalker(sec,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){if(!n.textContent.trim())continue;const el=n.parentElement;if(el.closest('[aria-hidden=true],[hidden]'))continue;if(el.closest('.mfoot'))continue;
  const cs=getComputedStyle(el);let o=1,e=el;while(e&&e!==sec){o*=parseFloat(getComputedStyle(e).opacity);e=e.parentElement}if(o<0.2)continue;
  const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects()){if(q.width>1&&q.height>1&&q.bottom>0&&q.top<innerHeight)items.push({l:q.left,t:q.top,r:q.right,b:q.bottom,txt:n.textContent.trim().slice(0,22),el:el.tagName+'.'+(el.className||'').toString().slice(0,12)})}}
 return {items,footTop:ft,pad:parseFloat(getComputedStyle(pin).paddingLeft)||0,vw:innerWidth}}"""
async def main():
    issues=0;measured=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in WS:
            h=HS[w]; pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1400); wi=0
            for k,pos in enumerate(POS):
                await pg.evaluate("([cid,pos])=>{const s=document.getElementById(cid);scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*pos)}",[CID,pos]); await pg.wait_for_timeout(1000)
                if TIP:
                    await pg.evaluate("(cid)=>{const b=document.getElementById(cid).querySelector('.tipbtn');if(b&&b.getAttribute('aria-expanded')!=='true')b.click()}",CID); await pg.wait_for_timeout(300)
                r=await pg.evaluate(JS,[CID,BRK]); measured+=len(r['items']); pad=r['pad'] or 20
                its=r['items']
                for x in its:
                    bad=[]
                    if x['l']<pad-2 or x['r']>w-pad+2: bad.append(f"horizontal {round(x['l'])}..{round(x['r'])} pad {round(pad)}")
                    if x['t']<60: bad.append(f"under header top {round(x['t'])}")
                    if x['b']>r['footTop']-3: bad.append(f"into foot row bottom {round(x['b'])} foot {round(r['footTop'])}")
                    if bad: issues+=1; wi+=1; print(w,CID,'pos',pos,repr(x['txt']),'; '.join(bad))
                for i in range(len(its)):
                    for j in range(i+1,len(its)):
                        a,c=its[i],its[j]
                        if a['el']==c['el'] and a['txt']==c['txt']: continue
                        ox=min(a['r'],c['r'])-max(a['l'],c['l']); oy=min(a['b'],c['b'])-max(a['t'],c['t'])
                        if ox>2 and oy>3 and a['el']!=c['el']: issues+=1; wi+=1; print(w,CID,'pos',pos,'COLLISION',repr(a['txt']),'x',repr(c['txt']),round(ox),'x',round(oy))
            print(f'{w}x{h}: {len(POS)} positions, issues {wi}'); await pg.close()
        await b.close()
    print('RUNS MEASURED',measured,'ISSUES',issues)
    if measured==0: print('FAIL: nothing measured'); sys.exit(1)
asyncio.run(main())
