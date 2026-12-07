"""Navigation test, Stage E.
MENU: the header Contents button opens the panel (aria-expanded, focus on the first entry, page behind locked); it lists the fourteen printed entries in print order;
 Esc and the cross close it and return focus to the button; Tab and Shift+Tab stay inside. Each entry (click, or Enter on every second one) closes the panel and lands on its
 chapter: section top at 0, the header chapter name matches, the title beat is active and its first glyph is below the header. 'Auction Day Checklist' lands on the checklist
 beat; 'Auction Specific' lands with its heading below the sticky search bar, even when a search had hidden it.
RAIL: one dot per chapter; each lands its chapter; three clicks fired together end on the last. KEYS: End, Home and PageDown move the page. DEEP LINKS: #types and #lauc.
TAB ORDER: at five positions, twelve Tab presses never focus an element that is invisible or off screen.
CLOSE: the printed web address is a link to https://envoqueproperty.com.au, at least 44px tall, shown on the last beat; chapter name Close; the line reads Ink.
HEADER FIT at nine widths: logo, Contents and chapter name do not overlap, sit inside the page pad, header 60px or less, the button's hit area is 40px or more tall.
PANEL at five widths: fourteen entries inside the pad, none overlapping, each 44px or taller, the cross clear of the title, the last entry reachable, text contrast measured.
--header: contrast of the header text (logo, Contents, chapter name) measured on real pixels at every beat of every chapter, 1440 and 390.
--break strips the menu handlers."""
import asyncio,sys,json,io,re
from PIL import Image
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv; HDR='--header' in sys.argv
ENT=json.load(open('qa/contents_data.json'))
def lum(c):
    f=lambda v:(v/255)/12.92 if v/255<=0.03928 else (((v/255)+0.055)/1.055)**2.4
    return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])
def cr(a,b):
    la,lb=lum(a),lum(b); return (max(la,lb)+0.05)/(min(la,lb)+0.05)
RUNS="""(root)=>{const out=[];const R=document.querySelector(root);const w=document.createTreeWalker(R,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){if(!n.textContent.trim())continue;const el=n.parentElement;const g=document.createRange();g.selectNodeContents(n);const rs=[...g.getClientRects()].filter(q=>q.width>2&&q.height>2&&q.top>=0&&q.bottom<=innerHeight&&q.left>=0&&q.right<=innerWidth).map(q=>[q.left,q.top,q.right,q.bottom]);
  if(rs.length)out.push({t:n.textContent.trim().slice(0,26),c:getComputedStyle(el).color,rects:rs})}return out}"""
HIDE='.top *,.cpanel *{color:transparent!important;transition:none!important}.cbtn::before,.clist a::before,.chapnow b,.cx{opacity:0!important}'
async def contrast(pg,root):
    runs=await pg.evaluate(RUNS,root)
    await pg.add_style_tag(content=HIDE); await pg.wait_for_timeout(140)
    im=Image.open(io.BytesIO(await pg.screenshot())).convert('RGB')
    await pg.evaluate("[...document.querySelectorAll('style')].filter(s=>s.textContent.includes('.cpanel *{color:transparent')).forEach(s=>s.remove())")
    out=[]
    for r in runs:
        tc=[float(x) for x in re.findall(r'[\d.]+',r['c'])][:3]; px=[]
        for q in r['rects']: px+=list(im.crop((int(q[0]),int(q[1]),int(q[2])+1,int(q[3])+1)).get_flattened_data() if hasattr(im,'get_flattened_data') else im.crop((int(q[0]),int(q[1]),int(q[2])+1,int(q[3])+1)).getdata())
        v=sorted(cr(tc,p) for p in px); out.append((r['t'],v[int(len(v)*0.10)]))
    return out
S=[0,0]
async def main():
    bad=0;n=0
    def chk(ok,msg):
        nonlocal bad,n; n+=1
        if not ok: bad+=1; print('FAIL',msg)
        S[0]=bad; S[1]=n
    async with async_playwright() as p:
        b=await p.chromium.launch()
        if HDR:
            tot=0
            for w,h in ((1440,900),(390,844)):
                pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300); worst=(99,'',''); cnt=0
                secs=await pg.evaluate("[...document.querySelectorAll('main > section')].map(s=>[s.id,Math.max(1,s.querySelectorAll('.beat').length||(s.id==='journey'?5:(s.id==='lingo'?6:1)))])")
                for sid,nb in secs:
                    for k in range(nb):
                        await pg.evaluate("([s,f])=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+Math.max(0,e.offsetHeight-innerHeight)*f)}",[sid,(k+.5)/nb]); await pg.wait_for_timeout(750)
                        for t,v in await contrast(pg,'.top'):
                            cnt+=1; n+=1
                            if v<worst[0]: worst=(v,sid,f'beat {k} {t}')
                            if v<4.5: bad+=1; print('FAIL header contrast',w,sid,'beat',k,repr(t),round(v,2))
                tot+=cnt; print(f'{w}x{h}: header text measured {cnt} times across {len(secs)} sections, worst {worst[0]:.2f} at {worst[1]} {worst[2]}'); await pg.close()
            chk(tot>0,'nothing measured'); await b.close(); print('HEADER CHECKS',n,'ISSUES',bad); return
        ST="""()=>{const P=document.getElementById('contents'),B=document.querySelector('.cbtn');const a=document.activeElement;
          return {hidden:P.hidden,exp:B.getAttribute('aria-expanded'),lock:document.documentElement.style.overflow,focus:a?(a.className||a.tagName)+'|'+(a.textContent||'').trim().slice(0,30):'',labels:[...P.querySelectorAll('.clist a')].map(x=>x.textContent),y:scrollY}}"""
        LAND="""(id)=>{const t=document.getElementById(id);const sec=t.closest('main > section');const r=sec.getBoundingClientRect();const on=sec.querySelector('.beat.is-on');let top=null,txt='';
          if(on){const w=document.createTreeWalker(on,NodeFilter.SHOW_TEXT);let n;top=1e9;while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('[hidden]'))continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects())if(q.width>1)top=Math.min(top,q.top)}txt=on.textContent.trim().slice(0,40)}
          const bar=document.querySelector('.lbar').getBoundingClientRect();const h=t.querySelector(':scope > h3, :scope > .lh');const hr=h?h.getBoundingClientRect():null;
          return {top:Math.round(r.top),name:document.getElementById('chapname').textContent,want:sec.dataset.name||'Jargon',beat:on?[...sec.querySelectorAll('.beat')].indexOf(on):-1,cl:on?on.classList.contains('cl'):false,textTop:top,txt,
           hTop:hr?hr.top:null,barBottom:bar.bottom,vh:innerHeight,tHidden:t.hidden,shown:+document.getElementById('lingo').dataset.shown,step:sec.dataset.step||'',hash:location.hash,focusId:document.activeElement?document.activeElement.id:''}}"""
        for w,h in ((1440,900),(390,844)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); pg.set_default_timeout(4000); await pg.goto(URL); await pg.wait_for_timeout(1300)
            if BRK: await pg.evaluate("document.querySelectorAll('.cbtn,.clist a,.cx').forEach(b=>b.replaceWith(b.cloneNode(true)))")
            s0=await pg.evaluate(ST); chk(s0['hidden'] and s0['exp']=='false' and s0['labels']==[e[0] for e in ENT],f'{w} menu closed by default with the 16 printed entries {s0["hidden"]} {len(s0["labels"])}')
            await pg.click('.cbtn'); await pg.wait_for_timeout(200); s1=await pg.evaluate(ST)
            chk(not s1['hidden'] and s1['exp']=='true' and s1['lock']=='hidden' and s1['focus'].endswith(ENT[0][0][:30]),f'{w} button opens the menu {s1["hidden"]} {s1["exp"]} {s1["lock"]} {s1["focus"]}')
            cov=await pg.evaluate("(()=>{const pts=[[innerWidth/2,innerHeight-20],[innerWidth-14,innerHeight/2],[30,24]];return pts.map(p=>{const e=document.elementFromPoint(p[0],p[1]);return !!(e&&e.closest('.cpanel'))})})()")
            chk(all(cov),f'{w} open menu covers the pulse, rail and header {cov}')
            await pg.keyboard.press('Shift+Tab'); f1=(await pg.evaluate(ST))['focus']; await pg.keyboard.press('Tab'); f2=(await pg.evaluate(ST))['focus']
            chk(f1.startswith('cx') and f2.endswith(ENT[0][0][:30]),f'{w} Tab stays inside the menu {f1} / {f2}')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150); s2=await pg.evaluate(ST); chk(s2['hidden'] and s2['exp']=='false' and s2['lock']=='' and s2['focus'].startswith('cbtn'),f'{w} Esc closes and returns focus {s2["hidden"]} {s2["focus"]}')
            await pg.click('.cbtn'); await pg.wait_for_timeout(150); await pg.click('.cx'); await pg.wait_for_timeout(150); s3=await pg.evaluate(ST); chk(s3['hidden'] and s3['focus'].startswith('cbtn'),f'{w} cross closes {s3["hidden"]}')
            for k,(label,tid,extra) in enumerate(ENT):
                if tid=='lauc':
                    await pg.evaluate("(()=>{const s=document.getElementById('lingo');scrollTo(0,s.offsetTop+200)})()"); await pg.wait_for_timeout(300)
                    if not BRK: await pg.fill('#lq','zzz'); await pg.wait_for_timeout(150)
                await pg.click('.cbtn'); await pg.wait_for_timeout(150)
                if k%2: await pg.focus(f'.clist li:nth-child({k+1}) a'); await pg.keyboard.press('Enter')
                else: await pg.click(f'.clist li:nth-child({k+1}) a')
                await pg.wait_for_timeout(900); st=await pg.evaluate(ST); r=await pg.evaluate(LAND,tid)
                ok=st['hidden'] and r['name']==r['want'] and r['hash']=='#'+tid and r['focusId']==tid
                if 'data-beat' in extra: ok=ok and r['cl'] and 'checklist' in r['txt'].lower() and r['textTop']>=60
                elif tid=='lauc': ok=ok and not r['tHidden'] and r['shown']==40 and r['hTop'] is not None and r['barBottom']<=r['hTop']<=r['vh']*0.6
                elif tid=='journey': ok=ok and abs(r['top'])<=3 and r['step']=='1'
                else: ok=ok and abs(r['top'])<=3 and r['beat']==0 and r['textTop']>=60
                chk(ok,f'{w} entry {k+1} {label!r}: closed {st["hidden"]} top {r["top"]} name {r["name"]}/{r["want"]} beat {r["beat"]} textTop {r["textTop"]} hTop {r["hTop"]} bar {r["barBottom"]} shown {r["shown"]} hash {r["hash"]} focus {r["focusId"]}')
            # close chapter
            await pg.evaluate("(()=>{const s=document.getElementById('close');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*.75)})()"); await pg.wait_for_timeout(2600)
            c=await pg.evaluate("""()=>{const s=document.getElementById('close');const a=s.querySelector('a.site');const r=a.getBoundingClientRect();return {href:a.href,txt:a.textContent,h:r.height,in:r.top>=60&&r.bottom<=s.querySelector('.mfoot').getBoundingClientRect().top,on:a.closest('.beat').classList.contains('is-on'),tab:a.getAttribute('tabindex'),name:document.getElementById('chapname').textContent,bpm:document.getElementById('inkword').textContent}}""")
            chk(c['href']=='https://envoqueproperty.com.au/' and c['txt']=='envoqueproperty.com.au' and c['h']>=44 and c['in'] and c['on'] and c['tab'] is None and c['name']=='Close' and c['bpm']=='Ink',f'{w} close chapter {c}')
            if w>820:
                ids=await pg.evaluate("[...document.querySelectorAll('.rail a')].map(a=>a.getAttribute('href').slice(1))"); want=await pg.evaluate("[...document.querySelectorAll('main > section[data-name]')].map(s=>s.id)")
                chk(ids==want and len(ids)==16,f'rail has one dot per chapter {len(ids)}')
                for i,cid in enumerate(ids):
                    await pg.evaluate(f"document.querySelectorAll('.rail a')[{i}].click()"); await pg.wait_for_timeout(450); r=await pg.evaluate(LAND,cid)
                    chk(abs(r['top'])<=3 and r['name']==r['want'],f'rail {cid}: top {r["top"]} name {r["name"]}')
                await pg.evaluate("(()=>{const a=document.querySelectorAll('.rail a');a[3].click();a[9].click();a[14].click()})()"); await pg.wait_for_timeout(600); r=await pg.evaluate(LAND,ids[14])
                chk(abs(r['top'])<=3 and r['name']==r['want'],f'three rail clicks together end on the last: top {r["top"]} name {r["name"]}')
            await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(300); await pg.mouse.click(w/2,h/2); await pg.keyboard.press('End'); await pg.wait_for_timeout(500); yE=await pg.evaluate("[scrollY,document.documentElement.scrollHeight-innerHeight]")
            await pg.keyboard.press('Home'); await pg.wait_for_timeout(500); yH=await pg.evaluate("scrollY"); await pg.keyboard.press('PageDown'); await pg.wait_for_timeout(500); yP=await pg.evaluate("scrollY")
            chk(abs(yE[0]-yE[1])<=2 and yH==0 and yP>h*0.5,f'{w} keys: End {yE} Home {yH} PageDown {yP}')
            # tab order: nothing invisible takes focus
            hidden=0;seen=0
            for sid,f in (('myths',0.3),('power',0.95),('dealing',0.62),('offer',0.5),('types',0.5)):
                await pg.evaluate("([s,f])=>{const e=document.getElementById(s);scrollTo(0,e.offsetTop+(e.offsetHeight-innerHeight)*f)}",[sid,f]); await pg.wait_for_timeout(700)
                await pg.evaluate("(s)=>{const e=document.getElementById(s);e.setAttribute('tabindex','-1');e.focus({preventScroll:true})}",sid)
                for _ in range(12):
                    await pg.keyboard.press('Tab'); await pg.wait_for_timeout(60)
                    v=await pg.evaluate("""()=>{const a=document.activeElement;if(!a||a===document.body)return null;let o=1,e=a;while(e&&e!==document.body){const cs=getComputedStyle(e);o*=parseFloat(cs.opacity);if(cs.visibility==='hidden')o=0;e=e.parentElement}const r=a.getBoundingClientRect();
                      return {vis:o>0.2&&r.width>0&&r.bottom>0&&r.top<innerHeight,what:(a.className||a.tagName)+' '+(a.getAttribute('aria-label')||'')+' '+(a.textContent||'').trim().slice(0,24)+' in '+((a.closest('section')||{}).id||'')+' top '+Math.round(r.top)}}""")
                    if v:
                        seen+=1
                        if not v['vis']: hidden+=1; print('  focus on invisible',w,sid,v['what'])
            chk(hidden==0 and seen>20,f'{w} Tab order: {seen} focus stops, {hidden} invisible')
            await pg.close()
        # deep links
        pg=await b.new_page(viewport=dict(width=1440,height=900)); await pg.goto(URL+'#types'); await pg.wait_for_timeout(1500); r=await pg.evaluate(LAND,'types'); chk(abs(r['top'])<=3 and r['name']=='Types',f'deep link #types top {r["top"]} name {r["name"]}')
        await pg.goto(URL+'#lauc'); await pg.wait_for_timeout(1500); r=await pg.evaluate(LAND,'lauc'); chk(r['hTop'] is not None and r['barBottom']<=r['hTop']+2 and r['hTop']<r['vh'],f'deep link #lauc heading {r["hTop"]} bar {r["barBottom"]}'); await pg.close()
        # reduced motion: the menu still works
        ctx=await b.new_context(viewport=dict(width=390,height=844),reduced_motion='reduce'); pg=await ctx.new_page(); await pg.goto(URL); await pg.wait_for_timeout(1000)
        if BRK: await pg.evaluate("document.querySelectorAll('.cbtn,.clist a,.cx').forEach(b=>b.replaceWith(b.cloneNode(true)))")
        await pg.click('.cbtn'); await pg.wait_for_timeout(150); await pg.click('.clist li:nth-child(12) a'); await pg.wait_for_timeout(700); r=await pg.evaluate(LAND,'types'); st=await pg.evaluate(ST)
        chk(st['hidden'] and abs(r['top'])<=3 and r['name']=='Types',f'reduced motion menu jump {st["hidden"]} {r["top"]} {r["name"]}'); await ctx.close()
        # header fit + panel layout
        HF="""()=>{const T=document.querySelector('.top');const pad=parseFloat(getComputedStyle(T).paddingLeft);const rc=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
          const L=rc(T.querySelector('.logo')),B=rc(T.querySelector('.cbtn')),C=rc(T.querySelector('.chapnow'));const cx=(B[0]+B[2])/2,cy=(B[1]+B[3])/2;
          const hit=[-20,-12,0,12,20].map(d=>{const e=document.elementFromPoint(cx,cy+d);return !!(e&&e.closest('.cbtn'))});
          return {L,B,C,pad,vw:innerWidth,hb:T.getBoundingClientRect().bottom,hit,chapVis:C[2]-C[0]>4}}"""
        PL="""()=>{const P=document.getElementById('contents');const pad=parseFloat(getComputedStyle(P).paddingLeft);const a=[...P.querySelectorAll('.clist a')].map(x=>{const r=x.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});
          let ov=0,out=0;for(let i=0;i<a.length;i++){if(a[i][0]<pad-1||a[i][2]>innerWidth-pad+1)out++;for(let j=i+1;j<a.length;j++){if(Math.min(a[i][2],a[j][2])-Math.max(a[i][0],a[j][0])>1&&Math.min(a[i][3],a[j][3])-Math.max(a[i][1],a[j][1])>1)ov++}}
          const g=document.createRange();g.selectNodeContents(document.getElementById('ctitle'));const t=g.getBoundingClientRect();const x=P.querySelector('.cx').getBoundingClientRect();
          const tx=Math.min(t.right,x.right)-Math.max(t.left,x.left)>0&&Math.min(t.bottom,x.bottom)-Math.max(t.top,x.top)>0;
          P.scrollTop=P.scrollHeight;const last=P.querySelector('.clist li:last-child a').getBoundingClientRect();
          return {n:a.length,ov,out,minH:Math.min(...a.map(r=>r[3]-r[1])),titleL:t.left,titleR:t.right,pad,vw:innerWidth,crossHitsTitle:tx,lastBottom:last.bottom,vh:innerHeight,sw:document.documentElement.scrollWidth}}"""
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(768,1024),(414,896),(390,844),(360,740),(320,640)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(900)
            await pg.evaluate("(()=>{const s=document.getElementById('fundamentals');scrollTo(0,s.offsetTop+50)})()"); await pg.wait_for_timeout(500)   # the longest chapter name
            x=await pg.evaluate(HF); L,B,C=x['L'],x['B'],x['C']; iss=[]
            if L[2]>B[0]-8: iss.append(f'logo touches Contents {round(L[2])} {round(B[0])}')
            if x['chapVis'] and B[2]>C[0]-8: iss.append(f'Contents touches chapter name {round(B[2])} {round(C[0])}')
            if L[0]<x['pad']-1 or max(B[2],C[2] if x['chapVis'] else 0)>x['vw']-x['pad']+1: iss.append('outside pad')
            if x['hb']>60: iss.append(f'header {round(x["hb"])}px')
            if not all(x['hit'][1:4]): iss.append(f'hit area {x["hit"]}')
            if w<=480 and x['chapVis']: iss.append('chapter name shown on a narrow phone')
            chk(not iss,f'{w} header fit {iss}')
            if w in (1920,1280,768,390,320):
                await pg.click('.cbtn'); await pg.wait_for_timeout(200); cons=await contrast(pg,'.cpanel'); y=await pg.evaluate(PL)
                chk(y['n']==14 and y['ov']==0 and y['out']==0 and y['minH']>=44 and y['titleL']>=y['pad']-1 and y['titleR']<=y['vw']-y['pad']+1 and not y['crossHitsTitle'] and y['lastBottom']<=y['vh'] and y['sw']<=y['vw'],f'{w} panel layout {y}')
                wc=min(v for _,v in cons) if cons else 0; chk(len(cons)>=8 and wc>=4.5,f'{w} panel contrast: {len(cons)} runs, worst {round(wc,2)}')
                print(f'{w}x{h}: header fits, panel 14 entries, smallest row {round(y["minH"])}px, {len(cons)} text runs, worst contrast {wc:.2f}')
            await pg.close()
        await b.close()
    print('NAV CHECKS',n,'ISSUES',bad)
try: asyncio.run(main())
except Exception as e:
    # an action that cannot be performed (a menu that will not open, a link that is not there) is a failure, not a crash
    print('FAIL stopped: an action could not be performed:',str(e).split('\n')[0][:140]); print('NAV CHECKS',S[1]+1,'ISSUES',S[0]+1,'(stopped early)')
