"""Chapter contrast for NON-beat chapters (path, tabs, cards, track frames). For a chapter id and held positions, scroll there (optionally open the pro tip drawer),
read each visible text run's computed colour (times effective opacity), hide ALL text, screenshot, sample the real pixels under each run's glyph rects, worst 10 percent.
Large text (>=24px, or >=18.66px bold) needs 3:1, else 4.5:1. Excludes aria-hidden and hidden text, and any run that another element covers at its centre (a term scrolled under the sticky search bar is not on show). Prints runs MEASURED; zero is a FAIL. --sabotage overwrites one ratio.
Usage: jccontrast.py <url> <chapter-id> <positions> [--widths 1440,390] [--tipopen] [--sabotage]"""
import asyncio,sys,io,re,collections
from PIL import Image
from playwright.async_api import async_playwright
URL=sys.argv[1]; CID=sys.argv[2]; POS=[float(x) for x in sys.argv[3].split(',')]; SAB='--sabotage' in sys.argv; TIP='--tipopen' in sys.argv
WS=[1440,390]
if '--widths' in sys.argv: WS=[int(x) for x in sys.argv[sys.argv.index('--widths')+1].split(',')]
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
def lum(c):
    f=lambda v:(v/255)/12.92 if v/255<=0.03928 else (((v/255)+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
def cr(a,b):
    la,lb=lum(a),lum(b); return (max(la,lb)+0.05)/(min(la,lb)+0.05)
def rgba(s):
    v=[float(x) for x in re.findall(r'[\d.]+',s)]; return v[:3],(v[3] if len(v)>3 else 1.0)
RUNS="""(cid)=>{const root=document.getElementById(cid);const out=[];const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const t=n.textContent;if(!t.trim())continue;const el=n.parentElement;if(el.closest('[aria-hidden=true],[hidden]'))continue;const cs=getComputedStyle(el);
  let o=1,e=el;while(e&&e!==root){o*=parseFloat(getComputedStyle(e).opacity);e=e.parentElement}
  const rg=document.createRange();rg.selectNodeContents(n);const rects=[...rg.getClientRects()].filter(r=>r.width>1&&r.height>1).filter(r=>{const cx=Math.min(innerWidth-1,Math.max(0,(r.left+r.right)/2)),cy=(r.top+r.bottom)/2;if(cy<0||cy>=innerHeight)return true;for(const y of [r.top+1,cy,r.bottom-1]){if(y<0||y>=innerHeight)continue;const h=document.elementFromPoint(cx,y);if(h&&!(el.contains(h)||h.contains(el)))return false}return true}).map(r=>[r.left,r.top,r.right,r.bottom]);
  if(rects.length&&o>0.2)out.push({t:t.trim().slice(0,30),color:cs.color,size:parseFloat(cs.fontSize),weight:parseInt(cs.fontWeight)||400,op:o,rects,bd:cs.backgroundColor})}
 return out}"""
# --nocover: measure every run even where a neighbouring line box overlaps it (tight display headlines), for sections with no sticky bar
if '--nocover' in sys.argv: RUNS=RUNS.replace('.filter(r=>{const cx=Math.min(innerWidth-1,Math.max(0,(r.left+r.right)/2)),cy=(r.top+r.bottom)/2;if(cy<0||cy>=innerHeight)return true;for(const y of [r.top+1,cy,r.bottom-1]){if(y<0||y>=innerHeight)continue;const h=document.elementFromPoint(cx,y);if(h&&!(el.contains(h)||h.contains(el)))return false}return true})','')
async def main():
    fail_total=0;measured=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in WS:
            h=HS[w]; pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1500)
            n=0;fails=[];worst=99;wtxt=None
            for k,pos in enumerate(POS):
                await pg.evaluate("([cid,pos])=>{const s=document.getElementById(cid);scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*pos)}",[CID,pos]); await pg.wait_for_timeout(1500)
                if TIP:
                    await pg.evaluate("(cid)=>{const b=document.getElementById(cid).querySelector('.tipbtn');if(b&&b.getAttribute('aria-expanded')!=='true')b.click()}",CID); await pg.wait_for_timeout(400)
                if '--click' in sys.argv:
                    await pg.evaluate("(sel)=>{const b=document.querySelector(sel);if(b&&b.getAttribute('aria-pressed')!=='true')b.click()}",sys.argv[sys.argv.index('--click')+1]); await pg.wait_for_timeout(300)
                runs=await pg.evaluate(RUNS,CID)
                await pg.add_style_tag(content='#'+CID+' *{color:transparent!important;text-shadow:none!important;border-color:transparent!important;transition:none!important}#'+CID+' .pin::after{opacity:0!important}.pulse,.top,.rail{opacity:0!important;transition:none!important}')
                await pg.wait_for_timeout(150)
                im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
                await pg.evaluate("[...document.querySelectorAll('style')].filter(s=>s.textContent.includes('color:transparent!important')).forEach(s=>s.remove())")
                for r in runs:
                    xs=[q for q in r['rects'] if q[0]>=0 and q[2]<=w and q[1]>=0 and q[3]<=h]
                    if not xs: continue
                    px=[]
                    for q in xs: px+=list(im.crop((int(q[0]),int(q[1]),int(q[2]),int(q[3]))).getdata())
                    if not px: continue
                    tc,a=rgba(r['color']); a*=r['op']; crs=[]
                    for q in px:
                        eff=tuple(a*tc[i]+(1-a)*q[i] for i in range(3)); crs.append(cr(eff,q))
                    crs.sort(); bad=crs[int(len(crs)*0.10)]
                    if SAB and k==len(POS)//2: bad=1.2
                    n+=1
                    if bad<worst: worst=bad; wtxt=(pos,r['t'],round(r['size'],1))
                    big=r['size']>=24 or (r['size']>=18.66 and r['weight']>=700); need=3.0 if big else 4.5
                    if bad<need: fails.append((pos,r['t'],round(bad,2),need,round(r['size'],1)))
            measured+=n; fail_total+=len(fails)+(1 if n==0 else 0)
            print(f'{w}x{h}: measured {n} text runs, failing {len(fails)}, worst {worst:.2f} at {wtxt}')
            for f in fails[:12]: print('  FAIL',f)
            await pg.close()
        await b.close()
    print('MEASURED',measured,'FAILING',fail_total)
asyncio.run(main())
