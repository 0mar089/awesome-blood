"""Writes glyphs.txt: the letter outlines of three Inter styles, as plain numbers.

Usage: python3 make_glyphs.py FOLDER_WITH_INTER_OTF_FILES   (needs: pip install fonttools)
Each line: font, character code, advance width, number of outlines, then each outline's point count and points.
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
D=sys.argv[1].rstrip('/')+'/'
out=[]
for fi,f in enumerate(['InterDisplay-Black.otf','InterDisplay-SemiBold.otf','Inter-Medium.otf']):
    t=TTFont(D+f); gs=t.getGlyphSet(); cm=t.getBestCmap(); u=t['head'].unitsPerEm
    for c in range(32,127):
        g=cm[c]; p=DecomposingRecordingPen(gs); gs[g].draw(p); cs=[]; cur=[]
        for op,a in p.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op=='curveTo':
                p0=cur[-1]; n=10
                for i in range(1,n+1):
                    s=i/n; cur.append(tuple((1-s)**3*p0[k]+3*(1-s)**2*s*a[0][k]+3*(1-s)*s*s*a[1][k]+s**3*a[2][k] for k in (0,1)))
            elif op in('closePath','endPath'): cs.append(cur)
        out.append(' '.join(map(str,[fi,c,round(gs[g].width*10000/u),len(cs)]+[v for q in cs for v in [len(q)]+[round(z*10000/u) for pt in q for z in pt]])))
open('glyphs.txt','w').write('\n'.join(out)+'\n')
