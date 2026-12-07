import soundfile as sf, json
from scenes import VO
import importlib.util
spec = importlib.util.spec_from_file_location('v', 'voices.py')
# segment timing from processed segment files + gaps declared in voices.py
src = open('voices.py').read()
LINES = eval(src[src.index('LINES = [')+8:src.index(']\n', src.index('LINES = ['))+1])
seg = {}
for name, who, segs, gaps in LINES:
    t = VO[name]; out = []
    for i, s in enumerate(segs):
        x, sr = sf.read(f'vo/{name}_{i}_p.wav'); d = len(x)/sr
        out.append((round(t,2), round(t+d,2), s)); t += d + (gaps[i] if i < len(gaps) else 0)
    seg[name] = out
Y = '{\\c&H34B1F2&}'; Wt = '{\\c&HFFFFFF&}'
def hl(s, words):
    for w in words: s = s.replace(w, Y + w + Wt)
    return s
S = seg
TOP = '{\\pos(540,700)}'; MID = '{\\pos(540,900)}'; HI = '{\\pos(540,560)}'
caps = [
 (S['v01'][0][0], S['v01'][1][1]+0.12, TOP + 'Remy! Hit ' + Y + 'PAUSE!'),
 (S['v02'][0][0], S['v03'][0][0]-0.02, TOP + 'Ha! ' + Y + 'Boop.'),
 (S['v03'][0][0], S['v03'][0][1]+0.05, TOP + 'Pause lasts' + '\\N' + Y + 'three seconds.'),
 (S['v04'][0][0], S['v04'][0][1]+0.25, TOP + Y + 'THREE?!'),
 (S['v05'][0][0], S['v05'][1][1]+0.15, 'Who dares run' + '\\N' + 'in ' + Y + 'MY' + Wt + ' palace?'),
 (S['v06'][0][0], S['v06'][0][1]+0.05, 'I\'m looking for ' + Y + 'Penny!'),
 (S['v06'][1][0], S['v06'][1][1]+0.15, 'Teal bow?'),
 (S['v07'][0][0], S['v07'][1][1]+0.1, 'Ooh. I know ' + Y + 'exactly' + Wt + '\\N' + 'where she is.'),
 (S['v08'][0][0], S['v08'][0][1]+0.12, Y + 'WHERE?!'),
 (S['v09'][0][0], S['v09'][1][1]+0.15, HI + 'Bring me the thing' + '\\N' + 'you ' + Y + 'lost first.'),
 (S['v10'][0][0], S['v10'][1][1]+0.2, HI + 'The thing I lost...' + '\\N' + Y + 'first?'),
 (S['v11'][0][0], S['v11'][0][1]+0.1, MID + 'Press 1 if you' + '\\N' + 'have ' + Y + 'no idea.'),
 (S['v12'][0][0], S['v12'][0][1]+0.05, 'Tick tock, ' + Y + 'little sock.'),
 (S['v12'][1][0], S['v12'][1][1]+0.25, Y + 'GUARDS!'),
 (S['v13'][0][0], 28.5, TOP + 'Uh oh.'),
]
def ts(t):
    h = int(t//3600); m = int(t%3600//60); s = t%60
    return f'{h}:{m:02d}:{s:05.2f}'
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins,96,&H00FFFFFF,&H00FFFFFF,&H00220F14,&H64000000,-1,0,0,0,100,100,0,0,1,9,4,2,50,50,440,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open('captions.ass','w') as f:
    f.write(hdr)
    for a,b,txt in caps:
        f.write(f'Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(40,60)\\fscx70\\fscy70\\t(0,110,\\fscx108\\fscy108)\\t(110,190,\\fscx100\\fscy100)}}{txt}\n')
with open('captions.srt','w') as f:
    import re
    for i,(a,b,txt) in enumerate(caps,1):
        clean = re.sub(r'\{[^}]*\}','',txt).replace('\\N','\n')
        fs = lambda t: f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round((t%1)*1000)):03d}'
        f.write(f'{i}\n{fs(a)} --> {fs(b)}\n{clean}\n\n')
json.dump([(a,b,__import__('re').sub(r'\{[^}]*\}','',t).replace('\\N',' ')) for a,b,t in caps], open('captions.json','w'), indent=0)
for a,b,t in caps: print(f'{a:6.2f} {b:6.2f}', __import__('re').sub(r'\{[^}]*\}','',t))
