"""Toy test, Stage A, at desktop and phone width. Meaning trio: scrolling through the trio beat lights Evoke, then Invoke, then Vogue (print order), each time showing
exactly the matching printed definition, never two at once. Expect trio: Clarity, Care, Celebration light in print order, one more each time. Beat dots: one dot lit and
it matches the active beat in every pinned section. Chapter rail (desktop; hidden on phones): clicking each dot lands on that chapter and the header name matches.
Intro: 'For' above 'sale'. --break swaps two definitions and reverses the expect words so the matches must fail."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
DEF={'Evoke.':'To evoke is to bring forth emotion','Invoke.':'To invoke is to summon power','Vogue.':'Vogue implies style'}
R=[0,0]
def chk(ok,msg):
    R[1]+=1
    if not ok: R[0]+=1
    print(('OK   ' if ok else 'FAIL ')+msg)
async def run(b,VW,VH):
    pg=await b.new_page(viewport=dict(width=VW,height=VH)); await pg.goto(URL); await pg.wait_for_timeout(1800)
    if BRK: await pg.evaluate("(()=>{const l=[...document.querySelectorAll('#meaning .trio-d li')];const t=l[0].textContent;l[0].textContent=l[2].textContent;l[2].textContent=t;const e=document.querySelector('#expect .trio');e.append(...[...e.children].reverse())})()")
    top,h,nb,tb=await pg.evaluate("(()=>{const s=document.getElementById('meaning');return [s.offsetTop,s.offsetHeight,s.querySelectorAll('.beat').length,[...s.querySelectorAll('.beat')].findIndex(b=>b.querySelector('.trio'))]})()")
    seen=[]
    for k in range(0,41):
        await pg.evaluate(f"scrollTo(0,{top}+({h}-innerHeight)*{(tb+k/40)/nb-0.0001})"); await pg.wait_for_timeout(230)
        st=await pg.evaluate("""()=>{const s=document.getElementById('meaning');return {lit:[...s.querySelectorAll('.trio span')].map(e=>e.classList.contains('is-lit')),vis:[...s.querySelectorAll('.trio-d li')].filter(l=>!l.hidden).map(l=>l.textContent.slice(0,34))}}""")
        seen.append((sum(st['lit']),tuple(st['vis'])))
    words=['Evoke.','Invoke.','Vogue.']
    for want in (1,2,3):
        hit=[v for c,v in seen if c==want]
        chk(bool(hit) and all(len(v)==1 and v[0].startswith(DEF[words[want-1]][:20]) for v in hit),f'{VW} meaning: {want} lit shows {(hit[0][0] if hit and hit[0] else None)!r}')
    chk(all(len(v)<=1 for c,v in seen),f'{VW} meaning: never two definitions at once')
    es=await pg.evaluate("(()=>{const s=document.getElementById('expect');return [s.offsetTop,s.offsetHeight,s.querySelectorAll('.beat').length,[...s.querySelectorAll('.beat')].findIndex(b=>b.querySelector('.trio'))]})()")
    uniq=[];labels=[]
    for k in range(0,31):
        await pg.evaluate(f"scrollTo(0,{es[0]}+({es[1]}-innerHeight)*{(es[3]+k/30)/es[2]-0.0001})"); await pg.wait_for_timeout(200)
        st=await pg.evaluate("[...document.querySelectorAll('#expect .trio span')].map(e=>[e.textContent,e.classList.contains('is-lit')])")
        x=tuple(v[1] for v in st); labels=[v[0] for v in st]
        if x not in uniq: uniq.append(x)
    chk(labels==['Clarity.','Care.','Celebration.'] and uniq==[(False,False,False),(True,False,False),(True,True,False),(True,True,True)],f'{VW} expect: {labels} light in order {uniq}')
    d0=R[1]
    for sid in ['meaning','welcome','different','expect']:
        nb2=await pg.evaluate(f"document.getElementById('{sid}').querySelectorAll('.beat').length")
        for k in range(nb2):
            await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*(({k}+0.5)/{nb2}))}})()"); await pg.wait_for_timeout(420)
            r=await pg.evaluate(f"(()=>{{const s=document.getElementById('{sid}');const on=[...s.querySelectorAll('.dots i')].map((d,i)=>d.classList.contains('is-on')?i:-1).filter(i=>i>=0);return [on,[...s.querySelectorAll('.beat')].findIndex(b=>b.classList.contains('is-on')),s.querySelectorAll('.dots i').length]}})()")
            R[1]+=1
            if not (r[0]==[k] and r[1]==k and r[2]==nb2): R[0]+=1; print('FAIL dots',VW,sid,k,r)
    print(f'{VW} dots follow beats in 4 sections: {R[1]-d0} checked')
    if VW>820:
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(400)
        ids=await pg.evaluate("[...document.querySelectorAll('.rail a')].map(a=>a.getAttribute('href').slice(1))")
        want=await pg.evaluate("[...document.querySelectorAll('main > section[data-name]')].map(s=>s.id)"); chk(ids==want and len(ids)==5,f'{VW} rail has one dot per chapter {ids}')
        for i,cid in enumerate(ids):
            await pg.evaluate(f"document.querySelectorAll('.rail a')[{i}].click()"); await pg.wait_for_timeout(700)
            r=await pg.evaluate(f"(()=>{{const s=document.getElementById('{cid}');return [Math.round(s.getBoundingClientRect().top),document.getElementById('chapname').textContent,s.dataset.name]}})()")
            chk(abs(r[0])<=4 and r[1]==r[2],f'{VW} rail -> {cid}: top {r[0]}, header says {r[1]}')
    else:
        chk(await pg.evaluate("getComputedStyle(document.querySelector('.rail')).display")=='none',f'{VW} rail hidden on phones')
    await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(1700)
    w=await pg.evaluate("[...document.querySelectorAll('#intro h1 .l>span')].map(e=>[e.textContent,Math.round(e.getBoundingClientRect().top)])")
    chk([x[0] for x in w]==['For','sale'] and w[0][1]<w[1][1],f'{VW} intro lines {w}')
    await pg.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for VW,VH in ((1440,900),(390,844)): await run(b,VW,VH)
        await b.close()
    print('TOY CHECKS',R[1],'ISSUES',R[0])
asyncio.run(main())
