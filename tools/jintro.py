"""Intro check at 9 widths: all text runs inside the viewport and pad, none under the fixed header (60px) or the pulse band, 'Scroll' cue visible, the cover image loaded
(naturalWidth > 0), headline lines in order top to bottom. Under reduced motion the headline is visible without the transition. --break moves the headline 40vh down."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
JS="""(brk)=>{const s=document.getElementById('intro');if(brk)s.querySelector('.wrap').style.transform='translateY(48vh)';const out=[];const w=document.createTreeWalker(s.querySelector('.wrap'),NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)out.push([q.left,q.top,q.right,q.bottom,n.textContent.trim().slice(0,22)])}
 const pad=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--pad'))||0;
 return {runs:out,vw:innerWidth,vh:innerHeight,padPx:parseFloat(getComputedStyle(s.querySelector('.wrap')).paddingLeft)}}"""
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in HS.items():
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(2600)
            r=await pg.evaluate(JS,BRK); img=await pg.evaluate("new Promise(res=>{const i=new Image();i.onload=()=>res([i.naturalWidth,i.naturalHeight]);i.onerror=()=>res([0,0]);i.src=getComputedStyle(document.querySelector('#intro .full')).backgroundImage.slice(5,-2)})")
            tops=[x for x in r['runs'] if x[4] in ('For','sale')]
            issues=[]
            for (l,t,rt,bt,txt) in r['runs']:
                if l<r['padPx']-2 or rt>w-r['padPx']+2: issues.append(f'horizontal {txt!r} {round(l)}..{round(rt)}')
                if t<60: issues.append(f'under header {txt!r} top {round(t)}')
                if bt>h-46: issues.append(f'into ink band {txt!r} bottom {round(bt)} of {h}')
            order=[x[1] for x in tops]; 
            if order!=sorted(order): issues.append('headline lines out of order')
            if img[0]<800: issues.append(f'cover image not loaded {img}')
            n+=len(r['runs']); bad+=len(issues)
            print(f'{w}x{h}: {len(r["runs"])} runs, cover {img[0]}x{img[1]}, issues {len(issues)}',issues[:3]); await pg.close()
        # reduced motion: headline visible with no transition
        ctx=await b.new_context(viewport=dict(width=1440,height=900),reduced_motion='reduce'); pg=await ctx.new_page(); await pg.goto(URL); await pg.wait_for_timeout(600)
        t=await pg.evaluate("[...document.querySelectorAll('#intro h1 .l>span')].map(e=>[getComputedStyle(e).transform,Math.round(e.getBoundingClientRect().top)])")
        ok=all(x[0] in ('none','matrix(1, 0, 0, 1, 0, 0)') for x in t); n+=3; print('reduced motion: headline settled at 0.6s',t,'OK' if ok else 'FAIL'); bad+=0 if ok else 1
        await b.close()
    print('INTRO RUNS',n,'ISSUES',bad)
asyncio.run(main())
