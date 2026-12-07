"""Measure Panchang Bold 700 text widths in em, including the CSS letter-spacing (-0.035em), so heading font-size divisors are real.
Usage: measure.py "ONE" "TWO WORDS" ...   (prints widest unbreakable word and the full-line width in em)"""
import sys
from fontTools.ttLib import TTFont
f=TTFont('/app/conversations/6b117b2049fefa5e10cb20e8/ajr/qa/pan700.ttf')
cmap=f.getBestCmap(); hm=f['hmtx']; upm=f['head'].unitsPerEm
LS=-0.035
def w(s):
    tot=0
    for ch in s:
        g=cmap.get(ord(ch))
        tot+= (hm[g][0] if g else upm*0.6)/upm
    return tot+LS*len(s)
for s in sys.argv[1:]:
    words=s.split(); print(f'{s!r}: line {w(s):.2f}em, widest word {max(words,key=w)!r} {max(w(x) for x in words):.2f}em')
