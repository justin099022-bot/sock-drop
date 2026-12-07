"""SOCK DROP ep2 'The Earring Queen'. frame(ctx, t) draws absolute time t (seconds).
Cold open on the PAUSE gag (guards mid-charge), ~28.5 s, loops: last shot is the start of the same charge."""
import math, random, cairo
from art import *

FPS = 30
SCENES = [  # name, start, end
    ('s01_pause', 0.0, 3.0), ('s02_boop', 3.0, 6.4), ('s03_queen', 6.4, 9.6), ('s04_ask', 9.6, 14.3),
    ('s05_price', 14.3, 18.7), ('s06_thread', 18.7, 23.9), ('s07_guards', 23.9, 26.75), ('s08_loop', 26.75, 28.5)]
TOTAL = 28.5
T_FREEZE = 1.55
VO = {'v01': 0.12, 'v02': 3.1, 'v03': 4.1, 'v04': 5.75, 'v05': 7.6, 'v06': 9.7, 'v07': 11.5, 'v08': 13.75,
      'v09': 14.4, 'v10': 16.6, 'v11': 18.8, 'v12': 24.0, 'v13': 26.95}
try:
    import json, os
    DUR = json.load(open(os.path.join(os.path.dirname(__file__), 'vo/durations.json')))
except Exception:
    DUR = {k: 1.0 for k in VO}

def talking(t, key):
    a = VO[key]; d = DUR.get(key, 1.0)
    if a <= t <= a + d:
        return 0.5 + 0.5 * abs(math.sin((t - a) * 17))
    return 0.0

def shake(ctx, t, amt):
    if amt > 0:
        ctx.translate(math.sin(t * 91) * amt, math.cos(t * 77) * amt)

def cam(ctx, cx, cy, z):
    ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)

def punch(t, hits, amt=0.08, d=0.15):
    """quick 1.0 -> 1+amt punch-in at each hit time, holds, eases back over 0.6 s"""
    z = 1.0
    for h in hits:
        if t >= h:
            u = seg(t, h, h + d); back = seg(t, h + 0.9, h + 1.5)
            z = max(z, 1 + amt * ease(u) * (1 - ease(back)))
    return z

def star(ctx, x, y, r, a=0.95):
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.25, y - r * 0.25); ctx.line_to(x + r, y); ctx.line_to(x + r * 0.25, y + r * 0.25)
    ctx.line_to(x, y + r); ctx.line_to(x - r * 0.25, y + r * 0.25); ctx.line_to(x - r, y); ctx.line_to(x - r * 0.25, y - r * 0.25); ctx.close_path()
    ctx.set_source_rgba(1, 1, 0.9, a); ctx.fill()

def sparkles(ctx, t, n=30, seed=3, y0=0, y1=H, size=14):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(0, W); y = rnd.uniform(y0, y1); ph = rnd.uniform(0, 6.28); sp = rnd.uniform(2, 5)
        a = max(0, math.sin(t * sp + ph))
        if a > 0.05: star(ctx, x, y, size * a * rnd.uniform(0.6, 1.3), 0.9 * a)

# ------------------------------------------------------------ PALACE BACKGROUND
def treasure_pile(ctx, cx, peak_y, base_y, half_w, seed=1):
    rnd = random.Random(seed)
    ctx.move_to(cx - half_w, base_y); ctx.curve_to(cx - half_w * 0.5, base_y - 60, cx - 90, peak_y, cx, peak_y)
    ctx.curve_to(cx + 90, peak_y, cx + half_w * 0.5, base_y - 60, cx + half_w, base_y); ctx.close_path()
    ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('d99a2b')); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for k in range(170):
        u = rnd.random(); yy = peak_y + (base_y - peak_y) * (u ** 0.7)
        spread = half_w * ((yy - peak_y) / (base_y - peak_y)) ** 0.8 + 40
        xx = cx + rnd.uniform(-spread, spread); kind = rnd.random()
        if kind < 0.6:
            r = rnd.uniform(16, 26); col = hexc('ffd84a') if rnd.random() < 0.75 else hexc('dfe4ea')
            ellipse(ctx, xx, yy, r, r * 0.7); setc(ctx, col); ctx.fill_preserve(); ctx.set_line_width(3); setc(ctx, hexc('9a6a10')); ctx.stroke()
        elif kind < 0.78:
            ctx.arc(xx, yy, rnd.uniform(12, 18), 0, 7); ctx.set_line_width(7); setc(ctx, hexc('f2c14e')); ctx.stroke()
            ctx.arc(xx, yy - 16, 6, 0, 7); setc(ctx, hexc(rnd.choice(['e8489a', '3e8ef7', '42c26a']))); ctx.fill()
        elif kind < 0.9:
            r = rnd.uniform(12, 18); col = hexc(rnd.choice(['e8489a', '3e8ef7', '42c26a', '8f6bd8']))
            ctx.move_to(xx, yy - r); ctx.line_to(xx + r, yy); ctx.line_to(xx, yy + r); ctx.line_to(xx - r, yy); ctx.close_path()
            setc(ctx, col); ctx.fill_preserve(); ctx.set_line_width(3); setc(ctx, DARK); ctx.stroke()
        else:  # key
            ctx.save(); ctx.translate(xx, yy); ctx.rotate(rnd.uniform(-3, 3))
            ctx.arc(-18, 0, 10, 0, 7); ctx.set_line_width(6); setc(ctx, hexc('c8ccd4')); ctx.stroke()
            ctx.rectangle(-8, -3, 34, 6); ctx.fill(); ctx.rectangle(18, 0, 5, 9); ctx.fill(); ctx.restore()
    ctx.restore()

def curtain(ctx, x0, side, t):
    w = 260
    ctx.move_to(x0, -50)
    ctx.curve_to(x0 + side * w * 0.2, 500, x0 + side * w * 1.1, 700 + math.sin(t * 1.3) * 10, x0 + side * w * 0.4, 1300)
    ctx.line_to(x0 - side * 300, 1300); ctx.line_to(x0 - side * 300, -50); ctx.close_path()
    ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('b0306e')); ctx.fill()
    ctx.set_line_width(5); ctx.set_source_rgba(1, 0.6, 0.8, 0.35)
    for k in range(3):
        xx = x0 - side * (60 + k * 70)
        ctx.move_to(xx, 0); ctx.curve_to(xx + side * 20, 400, xx + side * 40, 800, xx + side * 10, 1250); ctx.stroke()
    toon(ctx, [lambda: ellipse(ctx, x0 + side * w * 0.55, 720, 30, 30)], hexc('f2c14e'), lw=5)

def jewelry_box(ctx, cx, base_y, s=1.0):
    ctx.save(); ctx.translate(cx, base_y); ctx.scale(s, s)
    # lid with mirror
    toon(ctx, [lambda: rrect(ctx, -230, -560, 230, -250, 40)], hexc('6b2e86'))
    toon(ctx, [lambda: ellipse(ctx, 0, -405, 150, 115)], hexc('f2c14e'), lw=5)
    ellipse(ctx, 0, -405, 128, 95); setc(ctx, hexc('cfe9f7')); ctx.fill()
    ctx.set_line_width(14); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.move_to(-70, -450); ctx.line_to(-20, -360); ctx.stroke()
    # box
    toon(ctx, [lambda: rrect(ctx, -270, -260, 270, 0, 30)], hexc('7d3a9c'))
    toon(ctx, [lambda: rrect(ctx, -270, -260, 270, -215, 20)], hexc('f2c14e'), lw=5)
    toon(ctx, [lambda: ellipse(ctx, 0, -120, 34, 34)], hexc('f2c14e'), lw=5)
    ellipse(ctx, 0, -120, 10, 10); setc(ctx, DARK); ctx.fill()
    ctx.restore()

def palace(ctx, t, box=True):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc('2c1648')[:3]); g.add_color_stop_rgb(0.6, *hexc('6a2f80')[:3]); g.add_color_stop_rgb(1, *hexc('4a2163')[:3])
    ctx.rectangle(-2000, -2000, W + 4000, H + 4000); ctx.set_source(g); ctx.fill()
    # light rays from above
    ctx.save(); ctx.translate(540, -200); ctx.rotate(math.sin(t * 0.3) * 0.05)
    for k in range(7):
        a = -0.55 + k * 0.18
        ctx.move_to(0, 0); ctx.line_to(math.sin(a - 0.05) * 2600, math.cos(a - 0.05) * 2600); ctx.line_to(math.sin(a + 0.05) * 2600, math.cos(a + 0.05) * 2600); ctx.close_path()
        ctx.set_source_rgba(1, 0.9, 0.7, 0.07); ctx.fill()
    ctx.restore()
    sparkles(ctx, t, n=26, seed=5, y0=80, y1=900, size=12)
    treasure_pile(ctx, 140, 820, 1250, 380, seed=2)
    treasure_pile(ctx, 950, 760, 1250, 400, seed=3)
    if box: jewelry_box(ctx, 540, 1230, 0.9)
    # floor
    ctx.rectangle(-500, 1220, W + 1000, 1500); setc(ctx, hexc('3a1a52')); ctx.fill()
    ctx.move_to(-500, 1220); ctx.line_to(W + 500, 1220); ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke()
    rnd = random.Random(8)
    for k in range(5):  # coin tiles perspective
        yy = 1290 + k * k * 34 + k * 40
        ctx.move_to(-500, yy); ctx.line_to(W + 500, yy); ctx.set_line_width(4); ctx.set_source_rgba(1, 0.8, 0.4, 0.18); ctx.stroke()
    for k in range(-6, 8):
        ctx.move_to(540 + k * 120, 1220); ctx.line_to(540 + k * 420, 2000); ctx.set_line_width(4); ctx.set_source_rgba(1, 0.8, 0.4, 0.14); ctx.stroke()
    for k in range(14):
        x = rnd.uniform(0, W); y = rnd.uniform(1300, 1900); r = rnd.uniform(14, 24)
        ellipse(ctx, x, y, r, r * 0.55); setc(ctx, hexc('ffd84a')); ctx.fill_preserve(); ctx.set_line_width(3); setc(ctx, hexc('9a6a10')); ctx.stroke()
    curtain(ctx, -40, 1, t); curtain(ctx, W + 40, -1, t)

def tint_pause(ctx, t, a=1.0):
    ctx.set_source_rgba(0.35, 0.5, 0.9, 0.28 * a); ctx.paint()
    ctx.set_source_rgba(0, 0, 0, 0.10 * a)
    off = int(t * 60) % 8
    for y in range(-8 + off, H, 8):
        ctx.rectangle(0, y, W, 3)
    ctx.fill()
    # VHS jitter band
    yy = (t * 700) % (H + 200) - 100
    ctx.set_source_rgba(1, 1, 1, 0.08 * a); ctx.rectangle(0, yy, W, 26); ctx.fill()

# ------------------------------------------------------------ CHARGE SHOT (s01 + s08 loop seam)
GUARDS = [(380, 150, 0.0), (700, 420, 0.7), (460, 680, 1.4), (620, 930, 2.1)]  # x start, x end, hop phase
def guard_xy(i, u):
    xs, xe, ph = GUARDS[i]
    x = lerp(xs, xe, u); y = lerp(1180, 1560, u); s = lerp(0.45, 1.15, u)
    hop = abs(math.sin(u * math.pi * 3.2 + ph)) * 170 * s
    return x, y - hop, s, hop

def charge_shot(ctx, t, u, frozen, talk_key=None):
    z = 1.1 + 0.05 * u
    if frozen: z *= punch(t, [T_FREEZE], 0.08)
    ctx.save(); cam(ctx, 540, 1200, z)
    if not frozen: shake(ctx, t, 4)
    palace(ctx, t if not frozen else T_FREEZE)
    order = sorted(range(4), key=lambda i: guard_xy(i, u)[1])
    for i in order:
        x, y, s, hop = guard_xy(i, u)
        guard(ctx, x, y, s, t=t, face=1 if x < 540 else -1, legs=min(1, hop / (60 * s + 1)), rot=(0.12 if x < 540 else -0.12))
    if frozen: tint_pause(ctx, t)
    # heroes
    tk = talking(t, talk_key) if talk_key else 0.0
    if frozen:
        rel = ease(seg(t, T_FREEZE + 0.15, T_FREEZE + 0.5))
        sock(ctx, 300, 1890, 1.3, face=1, t=t, eyes='wide' if rel < 0.5 else 'happy', mouth='o' if rel < 0.5 else 'grin',
             armL=(lerp(-100, -60, rel), lerp(-150, 40, rel)), armR=(lerp(110, 60, rel), lerp(-150, 40, rel)), look=(0, -6))
    else:
        sock(ctx, 300, 1890, 1.3, face=1, t=t, eyes='wide', mouth='scream' if (tk or talk_key == 'v01') else 'wavy', talk=tk,
             armL=(-100, -150 + math.sin(t * 30) * 25), armR=(110, -150 + math.cos(t * 30) * 25), look=(6, -10), wobble=0.6)
    press = seg(t, 1.2, 1.5) if talk_key == 'v01' else 0.0
    pr = ease(press)
    remy(ctx, 800, 1890, 1.3, t=t, eyes='wide' if not frozen else 'squint', armL=(-60, -90 + math.sin(t * 25) * 15 if not frozen else 60),
         armR=(lerp(60, -72, pr), lerp(-80, 42, pr)) if not frozen else (-72, 42),
         pressed='5' if (1.4 <= t < 1.7 and talk_key == 'v01') else None, screen_icon='pause' if frozen else None)
    ctx.restore()

def s01(ctx, t):
    frozen = t >= T_FREEZE
    u = 0.35 + 0.55 * min(t, T_FREEZE) / T_FREEZE
    charge_shot(ctx, t, u, frozen, talk_key='v01')
    if T_FREEZE <= t < T_FREEZE + 0.08:
        ctx.set_source_rgba(1, 1, 1, 0.6); ctx.paint()

def s08(ctx, t):
    u = 0.35 * seg(t, 26.75, 28.5)
    charge_shot(ctx, t, u, False, talk_key='v13')

# ------------------------------------------------------------ SCENES
def s02(ctx, t):
    z = punch(t, [3.5, 5.75], 0.08)
    unp = seg(t, 6.15, 6.3)  # unpause
    ctx.save(); cam(ctx, 540, 1150, z)
    palace(ctx, T_FREEZE if unp == 0 else t)
    twitch = 5.9 <= t < 6.15
    gx = 560 + (math.sin(t * 80) * 6 if twitch else 0) + unp * 0
    guard(ctx, gx, 1560, 1.45, t=t, face=1, legs=0.8, rot=0.12, look=((14, 0) if t > 5.85 else (0, 0)))
    if unp < 1: tint_pause(ctx, t, 1 - unp)
    if 3.5 <= t < 3.75:
        big_text(ctx, ['BOOP'], 700, 1200, size=70, hi=[hexc('ff9ad0')], scale=back_out(seg(t, 3.5, 3.62)), alpha=1 - seg(t, 3.65, 3.75), rot=0.15)
    # pip boops
    reach = ease(seg(t, 3.3, 3.5)) * (1 - ease(seg(t, 3.75, 3.95)))
    want = (122, -250)
    tk2 = talking(t, 'v02'); tk4 = talking(t, 'v04')
    scared = t >= 5.75
    sock(ctx, 860, 1900, 1.25, face=-1, t=t, eyes='wide' if scared else 'happy', mouth=('open' if (tk2 or tk4) else ('grin' if not scared else 'o')),
         talk=tk2 or tk4, armR=(lerp(60, want[0], reach), lerp(40, want[1], reach)) if not scared else (90, -130),
         armL=(-60, 40) if not scared else (-90, -130), look=(-8, -6), rot=-0.06 * reach)
    # remy deadpan, pause icon on screen
    remy(ctx, 170, 1900, 0.95, t=t, talk=talking(t, 'v03'), eyes='squint', armL=(-50, 60), armR=(50, 60),
         screen_icon='pause' if not talking(t, 'v03') else None)
    ctx.restore()
    if t >= 4.1 and t < 5.75:  # 3-2-1 pause timer bubble
        left = 3 - int((t - 4.1) / 0.55)
        text_pill(ctx, f'PAUSE  0:0{max(left, 1)}', W / 2, 200, size=54, bg=hexc('2a4aa8'), scale=back_out(seg(t, 4.1, 4.3)))
    if 6.15 <= t < 6.3:
        ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - unp)); ctx.paint()

def s03(ctx, t):
    lt = t - 6.4
    drop = back_out(seg(t, 6.4, 7.15), 1.6)
    qy = lerp(-300, 980, drop); sway = math.sin(t * 2.2) * 0.06 * (1 - seg(t, 6.4, 7.2) * 0.5)
    z = punch(t, [7.15, 8.55], 0.07)
    ctx.save(); cam(ctx, 540, 1000, z)
    if 7.1 < t < 7.4: shake(ctx, t, 8)
    palace(ctx, t)
    # chain
    hx, hy = 540 + math.sin(sway) * 0, qy - 1.45 * 300
    ctx.set_line_width(4)
    yy = hy
    while yy > -60:
        ellipse(ctx, hx, yy, 9, 15); ctx.set_line_width(7); setc(ctx, DARK); ctx.stroke_preserve(); ctx.set_line_width(4); setc(ctx, hexc('f2c14e')); ctx.stroke()
        yy -= 26
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(sway); ctx.translate(-hx, -hy)
    tk = talking(t, 'v05')
    queen(ctx, 540, qy, 1.45, t=t, eyes='smug' if not (8.5 < t < 9.0) else 'wide', talk=tk, mouth='smile',
          armL=(-70, -60 + math.sin(t * 3) * 10), armR=(80, -90), gleam=back_out(seg(t, 7.15, 7.35)) * (1 - seg(t, 7.6, 7.9)))
    ctx.restore()
    for i, x in enumerate((180, 900)):
        guard(ctx, x, 1330, 0.75, t=t, face=1 if x < 540 else -1, eyes='angry')
    if 7.1 < t < 7.9:
        u = seg(t, 7.1, 7.9)
        for k in range(14):
            a = k * 2 * math.pi / 14; d = 120 + 420 * ease_out(u)
            star(ctx, 540 + math.cos(a) * d, 760 + math.sin(a) * d, 26 * (1 - u) + 4)
    # heroes looking up, small, foreground
    sock(ctx, 230, 1880, 0.85, face=1, t=t, eyes='wide', mouth='o', look=(6, -16), armL=(-60, 40), armR=(60, 40))
    remy(ctx, 860, 1880, 0.85, t=t, eyes='wide', armL=(-50, 60), armR=(50, 60))
    ctx.restore()
    if t >= 6.75 and t < 9.6:
        u = seg(t, 6.75, 7.05)
        big_text(ctx, ['QUEEN', 'GLIMMER'], W / 2, 250, size=110, hi=[hexc('ff9ad0'), hexc('f2c14e')], scale=lerp(0.4, 1, back_out(u)) * (1 + 0.02 * math.sin(t * 6)), alpha=min(1, u * 2) * (1 - seg(t, 9.3, 9.6)), rot=-0.04)
        sparkles(ctx, t, n=8, seed=11, y0=120, y1=400, size=22)

def s04(ctx, t):
    z = punch(t, [11.75, 13.75], 0.08)
    ctx.save(); cam(ctx, 540, 960, z * lerp(1.0, 1.04, seg(t, 9.6, 14.3)))
    palace(ctx, t, box=True)
    lean = ease(seg(t, 11.4, 11.9))
    gl = back_out(seg(t, 12.25, 12.45)) * (1 - seg(t, 12.8, 13.1))
    queen(ctx, 730, 1130, 1.6, t=t, eyes='smug', talk=talking(t, 'v07'), mouth='smirk', rot=-0.12 * lean,
          armL=(-40, -90 * lean), armR=(70, -30), gleam=gl, look=(-10, 6))
    # pip
    tk6 = talking(t, 'v06'); tk8 = talking(t, 'v08')
    where = ease(seg(t, 13.7, 13.85))
    bow = ease(seg(t, 10.5, 10.8)) * (1 - ease(seg(t, 11.3, 11.6)))
    sock(ctx, 300 + 30 * where, 1910, 1.5 * (1 + 0.06 * where), face=1, t=t, eyes='wide' if where else 'normal',
         mouth='open' if (tk6 or tk8) else ('o' if t > 13.6 else 'smile'), talk=tk6 or tk8, look=(10, -12),
         armL=(lerp(-60, -40, bow), lerp(40, -170, bow)), armR=(lerp(60, 40, bow), lerp(40, -170, bow)) if not where else (110, -120),
         rot=0.05 * where)
    ctx.restore()
    # Penny thought bubble
    pb = back_out(seg(t, 10.4, 10.65)) * (1 - seg(t, 11.5, 11.7))
    if pb > 0.01:
        ctx.save(); ctx.translate(250, 720); ctx.scale(pb, pb)
        for (bx, by, r) in ((60, 300, 18), (30, 250, 26)):
            toon(ctx, [lambda bx=bx, by=by, r=r: ellipse(ctx, bx, by, r, r)], (1, 1, 1), lw=5)
        toon(ctx, [lambda: ellipse(ctx, 0, 60, 170, 150)], (1, 1, 1), lw=6)
        sock(ctx, -40, 160, 0.62, face=1, penny=True, t=t, eyes='normal', mouth='smile', armL=(-50, 40), armR=(50, 40))
        ctx.restore()

def s05(ctx, t):
    if t < 16.5:  # queen close-up
        u = seg(t, 14.3, 16.5)
        g = cairo.RadialGradient(540, 1100, 100, 540, 1100, 1300); g.add_color_stop_rgb(0, *hexc('7a2f86')[:3]); g.add_color_stop_rgb(1, *hexc('1e0d33')[:3])
        ctx.set_source(g); ctx.paint()
        sparkles(ctx, t, n=40, seed=21, size=16)
        z = lerp(1.0, 1.12, ease(u)) * punch(t, [15.55], 0.06)
        ctx.save(); cam(ctx, 540, 1200, z)
        queen(ctx, 540, 1750, 2.6, t=t, eyes='narrow', talk=talking(t, 'v09'), mouth='smirk', armL=(-50, -110), armR=(60, -100),
              gleam=back_out(seg(t, 15.5, 15.7)) * (1 - seg(t, 16.0, 16.4)))
        ctx.restore()
        ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - seg(t, 14.3, 14.4))); ctx.paint()
        return
    # pip close-up, confused
    palace(ctx, t)
    ctx.set_source_rgba(0.1, 0.0, 0.2, 0.35); ctx.paint()
    z = punch(t, [17.75], 0.07)
    ctx.save(); cam(ctx, 540, 1300, z)
    tk = talking(t, 'v10')
    tilt = math.sin(seg(t, 16.5, 18.7) * math.pi) * 0.08
    sock(ctx, 500, 2120, 2.4, face=1, t=t, eyes='normal', mouth='open' if tk else 'wavy', talk=tk, look=(-4, -16), rot=tilt,
         armL=(-40, -170), armR=(60, 40), blink=(17.2 < t < 17.32))
    ctx.restore()
    for k, (qx, qy, ph) in enumerate(((240, 760, 0.0), (800, 640, 0.5), (860, 900, 1.0))):
        a = back_out(seg(t, 16.7 + k * 0.25, 16.95 + k * 0.25))
        if a > 0.01:
            big_text(ctx, ['?'], qx, qy + math.sin(t * 4 + ph) * 15, size=150, hi=[hexc('f2c14e')], scale=a, rot=math.sin(t * 3 + ph) * 0.15)

def s06(ctx, t):
    zoom = ease(seg(t, 20.95, 21.45)) * (1 - 0.5 * ease(seg(t, 22.85, 23.3)))
    cx = lerp(540, 600, zoom); cy = lerp(1100, 1650, zoom); z = lerp(1.0, 1.7, zoom) * punch(t, [19.6], 0.06)
    ctx.save(); cam(ctx, cx, cy, z)
    if 22.85 < t < 23.2: shake(ctx, t, 8)
    palace(ctx, t)
    tk = talking(t, 'v11')
    remy(ctx, 300, 1890, 1.35, t=t, talk=tk, eyes='squint' if t < 20.9 else 'wide', armL=(-60, 60), armR=(70, -20 + 15 * math.sin(t * 3)))
    shrug = ease(seg(t, 19.1, 19.35)) * (1 - ease(seg(t, 20.4, 20.7)))
    down = ease(seg(t, 20.9, 21.2))
    tug = ease(seg(t, 22.85, 23.0)); px_ = 770 - 45 * tug
    sock(ctx, px_, 1890, 1.35, face=-1, t=t, eyes='wide' if down else 'normal', mouth='o' if down else ('wavy' if shrug else 'smile'),
         armL=(lerp(-60, -100, shrug), lerp(40, -60, shrug)), armR=(lerp(60, 100, shrug), lerp(40, -60, shrug)),
         look=((-4, 18) if down else (-10, 0)))
    # glowing loose thread from the toe hole
    th = seg(t, 21.1, 22.3)
    if th > 0:
        hx, hy = px_ - 92 * 1.35, 1890 - 28 * 1.35
        L = 420 * ease_out(th)
        pts = []
        for k in range(30):
            v = k / 29 * L
            pts.append((hx - v * 0.3 + math.sin(v * 0.04 - t * 8) * 22 * (v / 420), hy - v * 0.95))
        g = cairo.RadialGradient(pts[-1][0], pts[-1][1], 5, pts[-1][0], pts[-1][1], 120)
        g.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.8); g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
        ctx.set_source(g); ctx.arc(pts[-1][0], pts[-1][1], 120, 0, 7); ctx.fill()
        for col, w in (((1, 0.9, 0.5, 0.35), 26), (DARK, 13), (RED, 7)):
            ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]
            ctx.set_line_width(w); setc(ctx, col); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        star(ctx, pts[-1][0], pts[-1][1], 22 + 6 * math.sin(t * 12))
    ctx.restore()
    if t >= 21.35:
        big_text(ctx, ['?!'], 760, 560, size=200, hi=[hexc('f2c14e')], scale=back_out(seg(t, 21.35, 21.55)), rot=0.08)
    if t >= 22.85:
        big_text(ctx, ['TUG!'], 300, 760, size=130, hi=[hexc('ff9ad0')], scale=back_out(seg(t, 22.85, 23.0)), rot=-0.12)
    if t >= 21.6:
        u = seg(t, 21.6, 21.85)
        big_text(ctx, ['THE FIRST', 'THING PIP LOST?'], W / 2, 260, size=78, hi=[None, hexc('ff9ad0')], scale=lerp(0.5, 1, back_out(u)), alpha=min(1, u * 2))

def s07(ctx, t):
    z = lerp(1.0, 1.06, seg(t, 23.9, 26.75)) * punch(t, [24.0, 25.85], 0.08)
    ctx.save(); cam(ctx, 540, 1050, z)
    if t > 25.85: shake(ctx, t, 7 * (1 - seg(t, 25.85, 26.3)))
    palace(ctx, t)
    tk = talking(t, 'v12')
    point = ease(seg(t, 25.7, 25.9))
    queen(ctx, 540, 1020, 1.5, t=t, eyes='smug' if t < 25.8 else 'wide', talk=tk, mouth='smirk',
          armL=(lerp(-60, -120, point), lerp(-40, -150, point)), armR=(lerp(60, 70, point), lerp(-40, 20, point)),
          rot=math.sin(t * 2.5) * 0.05)
    # tick-tock sway pendulum sparkle
    for i, x in enumerate((170, 400, 680, 910)):
        pop = back_out(seg(t, 25.85 + i * 0.07, 26.15 + i * 0.07), 2.2)
        if pop > 0.01:
            guard(ctx, x, 1780 - 0 + (1 - pop) * 500, 1.05, t=t, face=1 if x < 540 else -1, legs=0.4)
    ctx.restore()
    if t >= 25.85:
        big_text(ctx, ['GUARDS!'], W / 2, 330, size=140, hi=[hexc('f2c14e')], scale=back_out(seg(t, 25.85, 26.05)), rot=-0.06)

def overlays(ctx, t):
    if t < T_FREEZE:
        u = seg(t, 0.0, 0.18)
        big_text(ctx, ['PALACE', 'GUARDS!'], W / 2, 290, size=120, hi=[None, hexc('f2c14e')], scale=lerp(0.85, 1, back_out(u)) * (1 + 0.03 * math.sin(t * 14)), rot=-0.05)
    elif t < 3.0:
        u = seg(t, T_FREEZE, T_FREEZE + 0.18)
        pause_bars(ctx, W / 2, 230, lerp(1.8, 1.0, back_out(u)) * 0.9)
        big_text(ctx, ['PAUSED!'], W / 2, 430, size=120, hi=[hexc('7fd8ff')], scale=lerp(1.8, 1.0, back_out(u)))
    if t >= 26.75:
        u = seg(t, 26.75, 26.95)
        big_text(ctx, ['FOLLOW FOR', 'PART 3 →'], W / 2, 330, size=92, hi=[None, hexc('f5c542')], scale=lerp(0.5, 1, back_out(u)) * (1 + 0.03 * math.sin(t * 8)), alpha=min(1, u * 2))

SCENE_FN = {'s01_pause': s01, 's02_boop': s02, 's03_queen': s03, 's04_ask': s04, 's05_price': s05,
            's06_thread': s06, 's07_guards': s07, 's08_loop': s08}

def frame(ctx, t):
    for name, a, b in SCENES:
        if a <= t < b or (name == 's08_loop' and t >= a):
            ctx.save(); SCENE_FN[name](ctx, t); ctx.restore(); break
    overlays(ctx, t)
