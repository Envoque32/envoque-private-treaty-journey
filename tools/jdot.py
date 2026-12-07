"""Journey chapter marker test. Desktop widths: for each of the five steps the point of light is visible, its box plus the 6px ring touches NO text glyph in the chapter
(heading, numerals, step text), it sits right of the heading's ink and left of the step column, and its centre is within the active numeral's height. No rail line:
.jpath::before has no content. Phone: light hidden, no rail. --break restores the old left-pad position."""
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1]; BRK='--break' in sys.argv
JS="""()=>{const s=document.getElementById('journey');const d=document.getElementById('jlight').getBoundingClientRect();const runs=[];const w=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('[hidden]'))continue;const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())if(q.width>1&&q.height>1)runs.push([q.left,q.top,q.right,q.bottom,n.textContent.trim().slice(0,18)])}
 const h=s.querySelector('h2');let hr=0;const hw=document.createTreeWalker(h,NodeFilter.SHOW_TEXT);while(n=hw.nextNode()){const r=document.createRange();r.selectNodeContents(n);for(const q of r.getClientRects())hr=Math.max(hr,q.right)}
 const on=s.querySelector('#jpath li.is-on');const nr=on.querySelector('.jn').getBoundingClientRect();
 return {d:[d.left,d.top,d.right,d.bottom],shown:getComputedStyle(document.getElementById('jlight')).display!=='none',runs,headRight:hr,pathLeft:s.querySelector('#jpath').getBoundingClientRect().left,num:[nr.top,nr.bottom],
  rail:getComputedStyle(s.querySelector('#jpath'),'::before').content,step:[...s.querySelectorAll('#jpath li')].indexOf(on)}}"""
async def main():
    bad=0;n=0
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h in ((1920,1080),(1440,900),(1280,720),(1024,768),(900,700),(390,844)):
            pg=await b.new_page(viewport=dict(width=w,height=h)); await pg.goto(URL); await pg.wait_for_timeout(1300)
            if BRK: await pg.add_style_tag(content='.jlight{left:calc(var(--pad) + clamp(16px,2vw,32px) - 7px)!important}')
            gaps=[]
            for k in range(5):
                await pg.evaluate("(k)=>{const s=document.getElementById('journey');scrollTo(0,s.offsetTop+(s.offsetHeight-innerHeight)*((k+.5)/5))}",k); await pg.wait_for_timeout(1000)
                r=await pg.evaluate(JS); n+=1; issues=[]
                if r['rail'] not in ('none','normal'): issues.append('rail line present '+r['rail'])
                if w<=820:
                    if r['shown']: issues.append('light shown on phone')
                else:
                    l,t,rt,bt=[r['d'][0]-6,r['d'][1]-6,r['d'][2]+6,r['d'][3]+6]
                    for x in r['runs']:
                        if min(rt,x[2])-max(l,x[0])>0 and min(bt,x[3])-max(t,x[1])>0: issues.append('touches text '+repr(x[4]))
                    cy=(r['d'][1]+r['d'][3])/2
                    if not r['shown']: issues.append('light hidden')
                    if l<r['headRight']: issues.append(f'left of heading ink {round(l)} < {round(r["headRight"])}')
                    if rt>r['pathLeft']: issues.append('inside step column')
                    if not (r['num'][0]<=cy<=r['num'][1]): issues.append(f'not level with numeral {round(cy)} vs {[round(v) for v in r["num"]]}')
                    if r['step']!=k: issues.append('wrong step')
                    gaps.append(round(l-r['headRight']))
                if issues: bad+=1; print('FAIL',w,'step',k+1,issues[:3])
            print(f'{w}x{h}: 5 steps checked, gap heading to light {gaps}'); await pg.close()
        await b.close()
    print('DOT CHECKS',n,'ISSUES',bad)
asyncio.run(main())
