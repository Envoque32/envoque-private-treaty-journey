"""Ink line test (the Private Treaty journey's recurring device, decoration only).
MATHS (window.__ink, no screenshot): inkAt at each chapter's middle equals that chapter's data-ink; ink never falls as you go down the page (sampled every 2 percent);
 styleFor(0) is dashed with a gap, styleFor(1) is solid, gap 0, word 'Ink'; dash and weight never shrink as ink rises; colour runs from fairy to butter.
PAGE: the band is hidden at the very top and shown after 40px; at ten scroll positions the written line ends at the page progress (path end x and nib left agree
 within 0.5 percent) and the computed stroke colour, weight and dash on screen match styleFor(shown). STAGE RULE: until a chapter carries data-ink 1 (Exchange, Stage B)
 the word must read 'Pencil' everywhere and the line must never be solid. The band is aria-hidden, takes no pointer events, and its top is below every chapter's foot row
 at nine widths (gap printed). REDUCED MOTION: same values, and no running animation on the band.
--break serves the page with every data-ink set to 1, so the pencil rule must fail."""
import asyncio,sys,re
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
HS={1920:1080,1440:900,1280:720,1024:768,768:1024,414:896,390:844,360:740,320:640}
async def newpage(b,w,h,**kw):
    ctx=await b.new_context(viewport=dict(width=w,height=h),**kw); pg=await ctx.new_page()
    if BRK:
        async def h_(route):
            r=await route.fetch(); body=await r.text(); await route.fulfill(response=r,body=re.sub(r'data-ink="[0-9.]+"','data-ink="1"',body))
        await pg.route(lambda u: u.rstrip('/')==URL.rstrip('/') or u.endswith('index.html'),h_)
    await pg.goto(URL); await pg.wait_for_timeout(1200); return ctx,pg
async def main():
    bad=0;n=0
    def chk(ok,msg):
        nonlocal bad,n; n+=1
        if not ok: bad+=1; print('FAIL',msg)
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx,pg=await newpage(b,1440,900)
        m=await pg.evaluate("""()=>{const I=window.__ink;const secs=[...document.querySelectorAll('main > section[data-name]')];
          const mids=secs.map(s=>[s.id,+s.dataset.ink,I.inkAt(s.offsetTop+s.offsetHeight/2)]);const H=document.documentElement.scrollHeight;const samp=[];for(let k=0;k<=50;k++)samp.push(I.inkAt(H*k/50));
          const st=[0,.1,.25,.5,.75,.99,1].map(k=>I.styleFor(k));return {mids,samp,st,maxInk:Math.max(...secs.map(s=>+s.dataset.ink))}}""")
        chk(len(m['mids'])>=5 and all(abs(a-c)<1e-6 for _,a,c in m['mids']),f"inkAt at chapter middles {m['mids']}")
        chk(all(m['samp'][i]<=m['samp'][i+1]+1e-9 for i in range(50)),'ink never falls down the page')
        s=m['st']; chk((not s[0]['solid']) and s[0]['gap']>0 and s[0]['word']=='Pencil' and s[-1]['solid'] and s[-1]['gap']==0 and s[-1]['word']=='Ink' and not s[-2]['solid'],f'pencil at 0, ink at 1: {s[0]} {s[-1]}')
        chk(all(s[i]['dash']<=s[i+1]['dash'] and s[i]['width']<=s[i+1]['width'] for i in range(6)),'dash and weight never shrink as ink rises')
        chk(s[0]['rgb']==[239,213,226] and s[-1]['rgb']==[248,223,124],f"colour ends {s[0]['rgb']} {s[-1]['rgb']}")
        print('chapters',[(a,b_) for a,b_,_ in m['mids']],'highest ink in this build',m['maxInk'])
        t0=await pg.evaluate("(()=>{scrollTo(0,0);return new Promise(r=>setTimeout(()=>r([document.getElementById('pulse').classList.contains('is-on'),document.getElementById('pulse').getAttribute('aria-hidden'),getComputedStyle(document.getElementById('pulse')).pointerEvents]),300))})()")
        chk(t0==[False,'true','none'],f'band hidden at the top, aria-hidden, no pointer events {t0}')
        ST="""()=>{const B=document.getElementById('pulse'),I=window.__ink;const p=document.getElementById('pl2');const cs=getComputedStyle(p);const d=p.getAttribute('d');const line=B.querySelector('.inkline').getBoundingClientRect(),nib=document.getElementById('nib').getBoundingClientRect();
          const H=document.documentElement.scrollHeight-innerHeight;return {on:B.classList.contains('is-on'),sp:scrollY/H,x:I.x,endx:parseFloat(d.split('L')[1])/600,nib:(nib.left+nib.width/2-line.left)/line.width,shown:I.shown,want:I.styleFor(I.shown),
           stroke:cs.stroke,sw:parseFloat(cs.strokeWidth),da:cs.strokeDasharray,word:document.getElementById('inkword').textContent,state:B.dataset.state,anims:B.getAnimations({subtree:true}).filter(a=>a.playState==='running'&&!(a.transitionProperty==='opacity')).length}}"""
        words=set();solid=0
        for k in range(1,11):
            await pg.evaluate(f"scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*{k/10})"); await pg.wait_for_timeout(450); r=await pg.evaluate(ST); w=r['want']; words.add(r['word']); solid+=1 if r['da'] in ('none','') else 0
            rgb=[int(v) for v in re.findall(r'\d+',r['stroke'])[:3]]; da=[float(v) for v in re.findall(r'[\d.]+',r['da'])]
            ok=r['on'] and abs(r['x']-r['sp'])<0.005 and abs(r['endx']-r['sp'])<0.005 and abs(r['nib']-r['sp'])<0.01 and rgb==w['rgb'] and abs(r['sw']-w['width'])<0.02 and r['word']==w['word'] and r['state']==w['word'].lower()
            ok=ok and ((w['solid'] and r['da'] in ('none','')) or (not w['solid'] and len(da)==2 and abs(da[0]-w['dash'])<0.1 and abs(da[1]-w['gap'])<0.1))
            chk(ok,f"scroll {k*10}%: progress {r['sp']:.3f} line end {r['endx']:.3f} nib {r['nib']:.3f} stroke {r['stroke']} width {r['sw']} dash {r['da']} want {w}")
        if m['maxInk']<0.995: chk(words=={'Pencil'} and solid==0,f'pencil everywhere until Exchange is built: words {words}, solid positions {solid}')
        else: chk('Ink' in words and 'Pencil' in words,f'both pencil and ink appear {words}')
        print('1440: ten positions, words seen',sorted(words),'solid positions',solid); await ctx.close()
        for w,h in HS.items():
            ctx,pg=await newpage(b,w,h); gaps=[]
            ids=await pg.evaluate("[...document.querySelectorAll('main > section')].filter(s=>s.querySelector('.mfoot')).map(s=>s.id)")
            for sid in ids:
                await pg.evaluate("(s)=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*.5)}",sid); await pg.wait_for_timeout(350)
                g=await pg.evaluate("(s)=>{const f=document.getElementById(s).querySelector('.mfoot');let fb=f.getBoundingClientRect().bottom;[...f.children].forEach(c=>fb=Math.max(fb,c.getBoundingClientRect().bottom));const B=document.getElementById('pulse').getBoundingClientRect();const L=document.getElementById('inkword').parentElement.getBoundingClientRect();return [B.top-fb,L.right<=innerWidth,B.bottom<=innerHeight+0.5]}",sid)
                gaps.append(round(g[0])); chk(g[0]>=6 and g[1] and g[2],f'{w} {sid}: foot row to ink band gap {round(g[0])}px, label on screen {g[1]}, band on screen {g[2]}')
            print(f'{w}x{h}: foot row to ink band gaps {gaps}'); await ctx.close()
        ctx,pg=await newpage(b,1440,900,reduced_motion='reduce'); vals=[]
        for k in (2,5,8):
            await pg.evaluate(f"scrollTo(0,(document.documentElement.scrollHeight-innerHeight)*{k/10})"); await pg.wait_for_timeout(400); r=await pg.evaluate(ST); vals.append((round(r['endx'],3),r['word'],r['anims']))
            chk(abs(r['endx']-r['sp'])<0.005 and r['anims']==0 and r['word']==r['want']['word'],f'reduced motion at {k*10}%: {r["endx"]:.3f} vs {r["sp"]:.3f}, running animations {r["anims"]}')
        print('reduced motion:',vals); await ctx.close(); await b.close()
    print('INK CHECKS',n,'ISSUES',bad)
asyncio.run(main())
