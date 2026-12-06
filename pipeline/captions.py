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
caps = [
 (S['v01'][0][0], S['v01'][0][1]+0.2, 'NOT THE ' + Y + 'SPIN CYCLE!'),
 (S['v02'][0][0], S['v02'][1][1]+0.2, 'Whoa... is this ' + Y + 'sock heaven?'),
 (S['v03'][0][0], S['v03'][1][1]+0.1, 'Nope. Lost and found.'),
 (S['v03'][2][0]-0.05, S['v03'][2][1]+0.2, 'Mostly ' + Y + 'LOST.'),
 (S['v03'][3][0]-0.05, S['v03'][3][1]+0.15, 'Press 1 for help.'),
 (S['v03'][4][0]-0.05, S['v03'][4][1]+0.1, 'Press 2 to ' + Y + 'PANIC.'),
 (13.3, 14.25, Y + 'AAAAAH!'),
 (S['v06'][0][0], S['v06'][0][1]+0.15, 'Only way home: the ' + Y + 'DOOR.'),
 (S['v06'][1][0]-0.05, S['v06'][1][1]+0.1, 'It opens when a human' + '\\N' + 'opens the dryer.'),
 (S['v07'][0][0], S['v07'][1][1]+0.1, 'Easy. Don\'t worry.'),
 (S['v07'][2][0]-0.05, S['v07'][3][1]+0.3, 'I\'ve got a ' + Y + 'plan' + Wt + '... -ish.'),
 (S['v08'][0][0], S['v08'][0][1]+0.25, 'Part of the plan!'),
 (S['v09'][0][0], S['v09'][1][1]+0.35, Y + 'FINDERS... KEEPERS!'),
 (S['v10'][0][0], 34.4, 'Mute.'),
 (S['v11'][0][0], S['v11'][0][1]+0.12, 'Come with me!'),
 (S['v12'][0][0], S['v12'][2][1]+0.2, 'Can\'t. Low battery. ' + Y + 'GO!'),
 (S['v13'][0][0], S['v13'][0][1]+0.3, Y + 'PIP?!'),
 (S['v14'][0][0], S['v14'][0][1]+0.45, Y + 'PENNY?!'),
 (S['v15'][0][0], S['v15'][1][1]+0.4, 'finders... keepers.'),
 (S['v16'][0][0], 48.0, 'Oh no... not the\u2014'),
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
