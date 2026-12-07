"""Copy check for the journey. For the printed pages a stage covers, take the PDF text layer (reading-order independent, word COUNTS), apply the
declared web-only fixes (declared_fixes_all.json), then compare with the words rendered in the journey's sections (textContent of every text node,
including hidden beats, tabs and drawers, since they are in the DOM). Prints words MISSING from the site and words EXTRA on the site.
EXTRA words are only allowed if they appear in qa/added_copy.json (the journey's own lines, declared, never passed off as the book's).
Usage: copycheck.py <url> --pages 1,3,4 --sections intro,meaning,welcome,different,expect [--sabotage]"""
import asyncio,sys,json,re,collections
import pymupdf
from playwright.async_api import async_playwright
URL=sys.argv[1]; SAB='--sabotage' in sys.argv
pages=[int(x) for x in sys.argv[sys.argv.index('--pages')+1].split(',')]
secs=sys.argv[sys.argv.index('--sections')+1].split(',')
FX=json.load(open('../declared_fixes_all.json'))['pt']
import os
if os.path.exists('qa/journey_fixes.json'): FX=FX+json.load(open('qa/journey_fixes.json'))   # journey-only label corrections (the Contents menu), logged in docs/added-lines.md
ADDED_ALL=json.load(open('qa/added_copy.json')) if __import__('os').path.exists('qa/added_copy.json') else {}
# only the declared lines that live in the sections being checked count (a declared word elsewhere must not hide or invent a difference here)
ADDED={k:v['text'] for k,v in ADDED_ALL.items() if set(v['sections'])&set(secs)}
def norm(t):
    t=t.replace('\u059a','\u2022').replace('’',"'").replace('‘',"'").replace('\u00a0',' ').replace('·',' ')
    return [w.strip('.,;:!?()“”"').lower() for w in re.findall(r"\S+",t) if re.sub(r'[\W_]','',w)]
d=pymupdf.open('../ptF/src/pt.pdf')
pc=collections.Counter()
for pg in pages:
    pc.update(norm(re.sub(r'-[ \t]*\n','-',d[pg-1].get_text())))   # a word hyphenated across a printed line break (last-/minute) is one word
    for r in FX:
        if r['pdf']==pg:
            for w in norm(r['old']): pc[w]-=1
            for w in norm(r['new']): pc[w]+=1
    # a logged fix that ends its line with a hyphen (10- / storey) makes one word with the start of the next fixed line
    rows=[r for r in FX if r['pdf']==pg]
    for i,r in enumerate(rows[:-1]):
        if r['new'].rstrip().endswith('-') and not r['old'].rstrip().endswith('-'):   # only where the fix itself introduced the hyphen
            x=norm(r['new'])[-1]; y=norm(rows[i+1]['new'])[0]; pc[x]-=1; pc[y]-=1; pc[x+y]+=1
# printed page folios and the contents list words are not part of a chapter section: remove folio numbers (digits only) and the cover/contents furniture handled by the caller
for k in list(pc):
    if k.isdigit(): del pc[k]
pc=+pc
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport=dict(width=1440,height=900))
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        txt=await pg.evaluate("""(ids)=>ids.map(id=>{const s=document.getElementById(id);if(!s)return '';const w=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let n,o=[];while(n=w.nextNode()){if(n.parentElement.closest('[aria-hidden=true]'))continue;o.push(n.textContent)}return o.join(' ')}).join(' ')""",secs)
        if SAB: txt=txt.replace('hammer','',1)
        wc=collections.Counter(w for w in norm(txt) if not w.isdigit())
        await b.close()
    added=collections.Counter(w for line in ADDED.values() for w in norm(line))
    # strict: the declared added words are taken OUT of the journey first, so a declared word can never mask a missing printed word of the same spelling
    wc_print=wc-added                       # what is left must cover every printed word
    miss=pc-wc_print                         # printed words the journey does not carry (after removing the declared lines)
    extra=(wc-pc)-added                      # anything beyond print plus declared lines
    print('printed words',sum(pc.values()),'| journey words',sum(wc.values()),'| declared added words',sum(added.values()))
    print('MISSING from the journey:',dict(miss) if miss else 'none')
    print('EXTRA on the journey (not declared):',dict(extra) if extra else 'none')
    sys.exit(1 if (miss or extra) else 0)
asyncio.run(main())
