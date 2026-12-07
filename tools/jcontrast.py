"""Journey contrast. For every pinned section and EVERY beat (each beat has its own ground colour and may show the photo backdrop), scroll to the middle of the beat,
read each visible text run's computed colour, hide ALL text (color transparent), screenshot, and sample the real pixels under each run's glyph rectangles
(Range.getClientRects). The worst 10 percent of pixels sets the ratio. Large text (>=24px, or >=18.66px bold) needs 3:1, everything else 4.5:1. The pulse line and
decorations are aria-hidden and excluded; text in aria-hidden furniture is skipped. Prints runs MEASURED per width and per section: zero is a FAIL.
Usage: jcontrast.py <url> [--widths 1440,390] [--sabotage]"""
import asyncio,sys,io,re,collections
from PIL import Image
from playwright.async_api import async_playwright
URL=sys.argv[1]; SAB='--sabotage' in sys.argv
WS=[1440,390]
if '--widths' in sys.argv: WS=[int(x) for x in sys.argv[sys.argv.index('--widths')+1].split(',')]
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
def lum(c):
    f=lambda v:(v/255)/12.92 if v/255<=0.03928 else (((v/255)+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
def cr(a,b):
    la,lb=lum(a),lum(b); return (max(la,lb)+0.05)/(min(la,lb)+0.05)
def rgb(s): return tuple(int(float(x)) for x in re.findall(r'[\d.]+',s)[:3])
RUNS="""(sid)=>{const root=document.getElementById(sid);const on=root.querySelector('.beat.is-on')||root;const out=[];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const t=n.textContent;if(!t.trim())continue;const el=n.parentElement;if(el.closest('[aria-hidden=true],[hidden]'))continue;const cs=getComputedStyle(el);
  const op=parseFloat(cs.opacity);let o=1,e=el;while(e&&e!==root){o*=parseFloat(getComputedStyle(e).opacity);e=e.parentElement}
  const rg=document.createRange();rg.selectNodeContents(n);const rects=[...rg.getClientRects()].filter(r=>r.width>1&&r.height>1).map(r=>[r.left,r.top,r.right,r.bottom]);
  if(rects.length&&o>0.5)out.push({t:t.trim().slice(0,30),color:cs.color,size:parseFloat(cs.fontSize),weight:parseInt(cs.fontWeight)||400,op:o,rects})}
 return out}"""
async def main():
    total_fail=0; measured_all=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in WS:
            h=HS[w]; pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1600)
            secs=await pg.evaluate("[...document.querySelectorAll('main > section')].filter(s=>s.querySelector('.pin .beat')).map(s=>[s.id,s.querySelectorAll('.beat').length])")
            if '--only' in sys.argv: secs=[x for x in secs if x[0] in sys.argv[sys.argv.index('--only')+1].split(',')]
            per=collections.Counter(); fails=[]; worst=99
            for sid,nb in secs:
                for k in range(nb):
                    await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*(({k}+0.5)/{nb}))}})()")
                    await pg.wait_for_timeout(1500)
                    runs=await pg.evaluate(RUNS,sid)
                    await pg.add_style_tag(content='.beat *,.mfoot *,.pin::after{color:transparent!important;text-shadow:none!important;transition:none!important;border-color:transparent!important}.beat *::after,.beat *::before{color:transparent!important;border-color:transparent!important;background:transparent!important}.pin::after{opacity:0!important}.pulse{opacity:0!important}.top{opacity:0!important}.rail{opacity:0!important}')
                    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
                    await pg.evaluate("[...document.querySelectorAll('style')].filter(s=>s.textContent.includes('color:transparent!important')).forEach(s=>s.remove())")
                    for r in runs:
                        xs=[q for q in r['rects'] if q[0]>=0 and q[2]<=w and q[1]>=0 and q[3]<=h]
                        if not xs: continue
                        px=[]
                        for q in xs: px+=list(im.crop((int(q[0]),int(q[1]),int(q[2]),int(q[3]))).getdata())
                        if not px: continue
                        tc=rgb(r['color']); crs=sorted(cr(tc,q) for q in px); bad=crs[int(len(crs)*0.10)]
                        if SAB and sid=='expect' and k==2: bad=1.2
                        per[sid]+=1; worst=min(worst,bad)
                        big=r['size']>=24 or (r['size']>=18.66 and r['weight']>=700); need=3.0 if big else 4.5
                        if bad<need: fails.append((sid,k,r['t'],round(bad,2),need,round(r['size'],1)))
            n=sum(per.values()); measured_all+=n; total_fail+=len(fails)+(1 if n==0 else 0)
            print(f'{w}x{h}: measured {n} text runs across {len(per)} sections, per section {dict(per)}, failing {len(fails)}, worst {worst:.2f}')
            for f in fails[:14]: print('  FAIL',f)
            await pg.close()
        await b.close()
    print('MEASURED',measured_all,'FAILING',total_fail)
asyncio.run(main())
