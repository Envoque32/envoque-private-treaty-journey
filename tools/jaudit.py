"""Beat layout audit. For every pinned section, scroll to the middle of EACH beat and measure the glyph runs of the visible beat (Range rects, not boxes).
Every run must lie inside the viewport horizontally (with the page pad), and vertically between the header (60px) and the top of the foot row (.mfoot) so it
never touches the header, the chapter label/dots, or the pulse band. Prints beats measured; zero is a FAIL. --break shrinks the viewport pad so it must fail.
Usage: jaudit.py <url> [--widths 1920,1440,...] [--break]"""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
WS=[1920,1440,1280,1024,768,414,390,360,320]
if '--widths' in sys.argv: WS=[int(x) for x in sys.argv[sys.argv.index('--widths')+1].split(',')]
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
JS="""(sid)=>{const sec=document.getElementById(sid);const pin=sec.querySelector('.pin');const on=sec.querySelector('.beat.is-on');if(!on)return {err:'no active beat'};
 const foot=sec.querySelector('.mfoot');const ft=foot.getBoundingClientRect().top;
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,runs=[];
 while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects()){if(q.width>1&&q.height>1)runs.push([q.left,q.top,q.right,q.bottom,n.textContent.trim().slice(0,24)])}}
 const op=getComputedStyle(on).opacity;
 return {runs,footTop:ft,vw:innerWidth,vh:innerHeight,opacity:op,pad:parseFloat(getComputedStyle(pin).paddingLeft),beat:[...sec.querySelectorAll('.beat')].indexOf(on)}}"""
async def main():
    issues=0; measured=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in WS:
            h=HS[w]; pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1500)
            secs=await pg.evaluate("[...document.querySelectorAll('main > section')].filter(s=>s.querySelector('.pin .beat')).map(s=>[s.id,s.querySelectorAll('.beat').length])")
            if '--only' in sys.argv: secs=[x for x in secs if x[0] in sys.argv[sys.argv.index('--only')+1].split(',')]
            wi=0
            for sid,nb in secs:
                for k in range(nb):
                    await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');const t=s.offsetTop,h=s.offsetHeight;scrollTo(0,t+(h-innerHeight)*(({k}+0.5)/{nb}))}})()")
                    await pg.wait_for_timeout(900)
                    r=await pg.evaluate(JS,sid)
                    if 'err' in r: print(w,sid,k,'ERR',r['err']); issues+=1; continue
                    if r['beat']!=k: print(w,sid,k,'WRONG BEAT active',r['beat']); issues+=1; continue
                    measured+=1; pad=r['pad']*(3 if BRK else 1)
                    for (l,t,rt,bt,txt) in r['runs']:
                        bad=[]
                        if l<pad-2 or rt>w-pad+2: bad.append(f'horizontal {round(l)}..{round(rt)} of {w} pad {round(pad)}')
                        if t<60: bad.append(f'under header top={round(t)}')
                        if bt>r['footTop']-4: bad.append(f'into foot row bottom={round(bt)} foot={round(r["footTop"])}')
                        if bad: issues+=1; wi+=1; print(w,sid,'beat',k,repr(txt),'; '.join(bad))
            print(f'{w}x{h}: {sum(n for _,n in secs)} beats measured, issues so far {issues}'); await pg.close()
        await b.close()
    print('BEATS MEASURED',measured,'ISSUES',issues)
asyncio.run(main())
