"""Toy test, Private Treaty Stage D.
TYPES (five widths): icon strip hidden on the title and intro beats; on type k icon k is lit, k-1 done, the printed name, description and pro tip show with a 'Pro tip:' label;
 the strip is below the header, inside the pad and 8px or more above the text; tapping each icon (Enter on every second) lands on its type; the ink line reads Ink.
LOOKUP (1440): 40 terms in print order with their printed definitions, count '40 / 40'; search and letter results compared with the printed term data, singly and combined;
 a miss shows the message and hides both lists; clearing restores 40; the search box has a name.
LOOKUP LAYOUT (five widths): no sideways scroll, every visible term inside the page pad, no two cards overlap, the bar stays stuck under the header and is under 45 percent of
 the screen, letter buttons 40px or larger, the ink band is backed and the header says Jargon. --break strips the handlers."""
import asyncio,sys,json
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
D=json.load(open('qa/stageD_data.json')); TY=D['types']; ALL=[tuple(x) for x in D['gen']+D['auc']]
def K(t): return t[0].lower() if t[0].isalpha() else '#'
def expect(letter,q): return [t for t,d in ALL if (not letter or K(t)==letter) and (not q or q in (t+' '+d).lower())]
R=[0,0]
def chk(ok,msg):
    R[1]+=1
    if not ok: R[0]+=1; print('FAIL',msg)
RAIL="""()=>{const s=document.getElementById('types');const on=s.querySelector('.beat.is-on');const st=s.querySelector('.htabs');const t=[...st.querySelectorAll('li')];
 const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n,top=1e9;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1)top=Math.min(top,q.top)}
 let rb=0,rt=1e9,rr=0;t.forEach(li=>{const q=li.firstElementChild.getBoundingClientRect();rb=Math.max(rb,q.bottom);rt=Math.min(rt,q.top);rr=Math.max(rr,q.right)});
 return {beat:[...s.querySelectorAll('.beat')].indexOf(on),show:st.classList.contains('is-show'),here:t.map((l,i)=>l.classList.contains('is-here')?i:-1).filter(i=>i>=0),done:t.filter(l=>l.classList.contains('is-done')).length,
  name:(on.querySelector('.tname')||{}).textContent,desc:(on.querySelector('.tdesc')||{}).textContent,tip:(on.querySelector('.ttip')||{}).textContent,lab:(on.querySelector('.ttip b')||{}).textContent,
  top:rt,bottom:rb,right:rr,textTop:top,vw:innerWidth,pad:parseFloat(getComputedStyle(s.querySelector('.pin')).paddingLeft),word:document.getElementById('inkword').textContent,names:t.map(l=>l.firstElementChild.getAttribute('aria-label'))}}"""
ST="""()=>{const L=document.getElementById('lingo');const vis=[...L.querySelectorAll('.lt')].filter(c=>!c.hidden);return {shown:vis.map(c=>c.querySelector('dt').textContent),defs:vis.map(c=>c.querySelector('dd').textContent),count:L.querySelector('.lcount').textContent,none:!L.querySelector('.lnone').hidden,
  gen:!document.getElementById('lgen').hidden,auc:!document.getElementById('lauc').hidden,pressed:[...L.querySelectorAll('.laz button')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k)}}"""
LAY="""()=>{const L=document.getElementById('lingo');const pad=parseFloat(getComputedStyle(L).paddingLeft);const vis=[...L.querySelectorAll('.lt')].filter(c=>!c.hidden);const bar=L.querySelector('.lbar').getBoundingClientRect();
  const boxes=vis.map(c=>{const r=c.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});let out=0,ov=0;
  vis.forEach(c=>{const w=document.createTreeWalker(c,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects())if(q.width>1&&(q.left<pad-1||q.right>innerWidth-pad+1))out++}});
  for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){const a=boxes[i],b=boxes[j];if(Math.min(a[2],b[2])-Math.max(a[0],b[0])>1&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>1)ov++}
  const az=[...L.querySelectorAll('.laz button')].map(b=>b.getBoundingClientRect());
  return {sw:document.documentElement.scrollWidth,vw:innerWidth,out,ov,n:vis.length,barTop:bar.top,barH:bar.height,minBtn:Math.min(...az.map(r=>Math.min(r.width,r.height))),backed:document.getElementById('pulse').classList.contains('is-backed'),name:document.getElementById('chapname').textContent,word:document.getElementById('inkword').textContent}}"""
async def go(pg,sid,frac,wait=650):
    await pg.evaluate("([s,f])=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*f)}",[sid,frac]); await pg.wait_for_timeout(wait)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1440,900),(1280,720),(768,1024),(390,844),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); pg.set_default_timeout(4000); await pg.goto(URL); await pg.wait_for_timeout(1300)
            if BRK: await pg.evaluate("document.querySelectorAll('.htabs button,.laz button,#lq').forEach(b=>b.replaceWith(b.cloneNode(true)))")
            g=1e9
            for k in range(7):
                await go(pg,'types',(k+.5)/7); r=await pg.evaluate(RAIL); st=k-2
                if k<2: ok=r['beat']==k and not r['show']
                else:
                    gap=r['textTop']-r['bottom']; g=min(g,gap)
                    ok=r['beat']==k and r['show'] and r['here']==[st] and r['done']==st and r['name']==TY[st][0] and r['desc']==TY[st][1] and r['tip']=='Pro tip: '+TY[st][2] and r['lab']=='Pro tip:' and gap>=8 and r['top']>=60 and r['right']<=r['vw']-r['pad']+1 and r['word']=='Ink' and r['names']==[t[0] for t in TY]
                chk(ok,f'{w} types beat {k}: {r["beat"]} {r["here"]} {r["name"]!r} gap {round(r["textTop"]-r["bottom"])} top {round(r["top"])}')
            for k in range(5):
                sel=f'#types .htabs li:nth-child({k+1}) button'
                if k%2: await pg.focus(sel); await pg.keyboard.press('Enter')
                else: await pg.click(sel)
                await pg.wait_for_timeout(1400); r=await pg.evaluate(RAIL); chk(r['beat']==k+2 and r['name']==TY[k][0],f'{w} types tap {k+1} landed {r["beat"]} {r["name"]!r}')
            res=[]
            for f in (0.0,0.3,0.6,0.85,1.0):
                await go(pg,'lingo',f,350); res.append(await pg.evaluate(LAY))
            r0=res[0]
            chk(all(x['sw']<=x['vw'] and x['out']==0 and x['ov']==0 and x['n']==40 for x in res),f'{w} lookup layout: sideways {max(x["sw"]-x["vw"] for x in res)} outside pad {max(x["out"] for x in res)} overlaps {max(x["ov"] for x in res)} shown {[x["n"] for x in res]}')
            chk(all(abs(x['barTop']-50)<=1 for x in res[1:4]) and r0['barH']<=0.45*h and r0['minBtn']>=40,f'{w} bar: tops {[round(x["barTop"]) for x in res]} height {round(r0["barH"])} smallest button {round(r0["minBtn"])}')
            chk(all(x['backed'] and x['name']=='Jargon' and x['word']=='Ink' for x in res[1:4]),f'{w} ink band backed, header Jargon, word Ink {[(x["backed"],x["name"],x["word"]) for x in res[1:4]]}')
            print(f'{w}x{h}: types 7 beats and 5 taps (icons to text {round(g)}px), lookup 40 terms, bar {round(r0["barH"])}px'); await pg.close()
        pg=await b.new_page(viewport=dict(width=1440,height=900)); pg.set_default_timeout(4000); await pg.goto(URL); await pg.wait_for_timeout(1200)
        if BRK: await pg.evaluate("document.querySelectorAll('.laz button,#lq').forEach(b=>b.replaceWith(b.cloneNode(true)))")
        await go(pg,'lingo',0,500); s=await pg.evaluate(ST)
        chk(s['shown']==[t for t,_ in ALL] and s['defs']==[d for _,d in ALL] and s['count']=='40 / 40' and not s['none'] and s['pressed']==[''],f'lookup start {s["count"]} {len(s["shown"])} terms, definitions match {s["defs"]==[d for _,d in ALL]}')
        chk(bool(await pg.evaluate("document.getElementById('lq').getAttribute('aria-label')")),'search has a name')
        for q in ('gazump','deposit','reserve','COOLING','chuck norris','0.25%','zzz'):
            await pg.fill('#lq',q); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); ex=expect('',q.lower())
            chk(s['shown']==ex and s['count']==f'{len(ex)} / 40' and s['none']==(len(ex)==0) and (len(ex)>0 or (not s['gen'] and not s['auc'])),f'search {q!r}: got {len(s["shown"])} want {len(ex)} count {s["count"]}')
        await pg.fill('#lq',''); await pg.wait_for_timeout(150)
        for k in D['letters']:
            await pg.click(f'#lingo .laz button[data-k="{k}"]'); await pg.wait_for_timeout(120); s=await pg.evaluate(ST); ex=expect(k,'')
            chk(s['shown']==ex and len(ex)>0 and s['count']==f'{len(ex)} / 40' and s['pressed']==[k],f'letter {k}: got {s["shown"]} want {ex}')
        await pg.click('#lingo .laz button[data-k="s"]'); await pg.fill('#lq','period'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST)
        chk(s['shown']==expect('s','period')==['Settlement period'],f'letter + search {s["shown"]}')
        await pg.fill('#lq',''); await pg.click('#lingo .laz button[data-k="s"]'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); chk(len(s['shown'])==40 and s['pressed']==[''],f'tap again clears the letter {len(s["shown"])}')
        await pg.click('#lingo .laz button[data-k="p"]'); await pg.click('#lingo .laz button[data-k=""]'); await pg.wait_for_timeout(150); s=await pg.evaluate(ST); chk(len(s['shown'])==40 and s['pressed']==[''],'All restores 40')
        await pg.close(); await b.close()
    print('TOY CHECKS',R[1],'ISSUES',R[0])
try: asyncio.run(main())
except Exception as e: print('FAIL stopped: an action could not be performed:',str(e).split('\n')[0][:140]); print('TOY CHECKS',R[1]+1,'ISSUES',R[0]+1,'(stopped early)')
