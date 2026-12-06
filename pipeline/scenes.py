"""SOCK DROP ep1 scene drawing. frame(ctx, t) draws absolute time t (seconds)."""
import math, random, cairo
from art import *

FPS = 30
SCENES = [  # name, start, end
    ('s01_hook', 0.0, 2.2), ('s02_fall', 2.2, 7.0), ('s03_remy', 7.0, 14.4), ('s04_mission', 14.4, 22.4),
    ('s05_race', 22.4, 28.4), ('s06_beast', 28.4, 33.4), ('s07_mute', 33.4, 38.0), ('s08_door', 38.0, 41.5),
    ('s09_twist', 41.5, 45.6), ('s10_loop', 45.6, 48.0)]
TOTAL = 48.0
T_TIMER_IN, T_ZERO = 16.2, 41.2
# voice line start times (seconds) and durations, filled from durations.json
VO = {'v01': 0.25, 'v02': 5.0, 'v03': 7.5, 'v04': 13.3, 'v05': 13.45, 'v06': 14.6, 'v07': 19.2, 'v08': 27.45,
      'v09': 31.0, 'v10': 33.8, 'v11': 38.2, 'v12': 39.0, 'v13': 42.3, 'v14': 42.9, 'v15': 43.75, 'v16': 46.7}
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

# ------------------------------------------------------------ BACKGROUNDS
def sky(ctx, top='ffcfa8', bot='ffb3a7'):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc(top)[:3]); g.add_color_stop_rgb(1, *hexc(bot)[:3])
    ctx.rectangle(-2000, -2000, W + 4000, H + 4000); ctx.set_source(g); ctx.fill()

def sheet_cloud(ctx, x, y, w, h, rot, t, a=1.0):
    ctx.save(); ctx.translate(x + math.sin(t * 0.4 + x) * 12, y); ctx.rotate(rot + math.sin(t * 0.6 + y) * 0.03)
    rrect(ctx, -w / 2, -h / 2, w / 2, h / 2, 18); ctx.set_source_rgba(1, 1, 1, 0.92 * a); ctx.fill_preserve()
    ctx.set_line_width(5); ctx.set_source_rgba(*DARK, 0.5 * a); ctx.stroke()
    ctx.set_line_width(3); ctx.set_source_rgba(0.8, 0.75, 0.9, 0.8 * a)
    ctx.move_to(-w / 2 + 20, 0); ctx.curve_to(-w / 6, -h / 4, w / 6, h / 4, w / 2 - 20, 0); ctx.stroke()
    ctx.restore()

def puffy_hill(ctx, y0, color, seed, amp=60, r=90, t=0.0, x0=-300, x1=W + 300):
    rnd = random.Random(seed); paths = []
    x = x0
    while x < x1:
        rr = r * rnd.uniform(0.8, 1.3); yy = y0 + rnd.uniform(-amp, amp) * 0.5 + math.sin(x * 0.004 + seed) * amp
        paths.append(lambda x=x, yy=yy, rr=rr: ellipse(ctx, x, yy, rr, rr))
        x += r * 1.1
    paths.append(lambda: ctx.rectangle(x0 - 100, y0, x1 - x0 + 200, 4000))
    toon(ctx, paths, color, lw=5)

def sock_pile(ctx, cx, peak_y, base_y, half_w, seed=11, scale=1.0):
    rnd = random.Random(seed)
    cols = ['e0413a', '3e8ef7', '42c26a', 'f5c542', 'e86fb0', '8f6bd8', 'ff8c42', 'ffffff', '2bb5a8']
    # silhouette
    ctx.move_to(cx - half_w, base_y); ctx.curve_to(cx - half_w * 0.5, base_y - 80, cx - 80, peak_y, cx, peak_y)
    ctx.curve_to(cx + 80, peak_y, cx + half_w * 0.5, base_y - 80, cx + half_w, base_y); ctx.close_path()
    ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('7d6aa8')); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    for k in range(int(260 * scale)):
        u = rnd.random(); yy = peak_y + (base_y - peak_y) * (u ** 0.7)
        spread = half_w * ((yy - peak_y) / (base_y - peak_y)) ** 0.8 + 40
        xx = cx + rnd.uniform(-spread, spread)
        ctx.save(); ctx.translate(xx, yy); ctx.rotate(rnd.uniform(-3, 3)); sc = rnd.uniform(0.5, 0.9)
        ctx.scale(sc, sc)
        col = hexc(rnd.choice(cols))
        toon(ctx, [lambda: rrect(ctx, -14, -46, 14, 0, 12), lambda: rrect(ctx, -14, -16, 30, 0, 8)], col, lw=3)
        if rnd.random() < 0.5:
            ctx.rectangle(-14, -32, 28, 6); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.fill()
        ctx.restore()
    ctx.restore()

def coin_river(ctx, t, seed=5, pts=None, width=150):
    if pts is None:
        pts = [(1300, 1030), (700, 1090), (420, 1180), (520, 1320), (180, 1450), (-300, 1520)]
    def path():
        ctx.move_to(*pts[0])
        for i in range(1, len(pts)):
            x0, y0 = pts[i - 1]; x1, y1 = pts[i]
            ctx.curve_to(x0 + (x1 - x0) * 0.5, y0, x0 + (x1 - x0) * 0.5, y1, x1, y1)
    path(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(width + 14); setc(ctx, DARK); ctx.stroke()
    path(); ctx.set_line_width(width); setc(ctx, hexc('e8b23a')); ctx.stroke()
    # coins along the path
    rnd = random.Random(seed)
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]
        for k in range(26):
            u = (k / 26 + t * 0.12) % 1.0
            # cubic bezier eval
            c1 = (x0 + (x1 - x0) * 0.5, y0); c2 = (x0 + (x1 - x0) * 0.5, y1)
            bx = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u * u * c2[0] + u ** 3 * x1
            by = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u * u * c2[1] + u ** 3 * y1
            off = rnd.uniform(-width * 0.35, width * 0.35)
            col = hexc('ffd84a') if rnd.random() < 0.7 else hexc('dfe4ea')
            r = rnd.uniform(14, 22)
            ellipse(ctx, bx, by + off, r, r * 0.55); setc(ctx, col); ctx.fill_preserve(); ctx.set_line_width(2.5); setc(ctx, hexc('9a6a10')); ctx.stroke()
            if (k + i + int(t * 6)) % 9 == 0:
                ctx.set_source_rgba(1, 1, 1, 0.9); ellipse(ctx, bx - 5, by + off - 3, 5, 3); ctx.fill()

def portal(ctx, x, y, r, t, power=1.0):
    g = cairo.RadialGradient(x, y, r * 0.2, x, y, r * 2.2)
    g.add_color_stop_rgba(0, 0.9, 1.0, 0.6, 0.85 * power); g.add_color_stop_rgba(0.45, 0.55, 0.95, 0.45, 0.45 * power); g.add_color_stop_rgba(1, 0.55, 0.95, 0.45, 0)
    ctx.set_source(g); ctx.arc(x, y, r * 2.2, 0, 7); ctx.fill()
    # rays
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.6)
    for k in range(12):
        ctx.rotate(math.pi / 6)
        ctx.move_to(0, 0); ctx.line_to(r * 2.0 * power, -r * 0.12); ctx.line_to(r * 2.0 * power, r * 0.12); ctx.close_path()
        ctx.set_source_rgba(1, 1, 0.75, 0.18 * power); ctx.fill()
    ctx.restore()
    # chrome ring like a dryer door
    ctx.arc(x, y, r, 0, 7); ctx.set_line_width(r * 0.28 + 14); setc(ctx, DARK); ctx.stroke()
    ctx.arc(x, y, r, 0, 7); ctx.set_line_width(r * 0.28); setc(ctx, hexc('dfe6ee')); ctx.stroke()
    ctx.arc(x, y, r - r * 0.06, -2.4, -1.2); ctx.set_line_width(r * 0.06); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.stroke()
    g2 = cairo.RadialGradient(x, y, 0, x, y, r * 0.86)
    g2.add_color_stop_rgba(0, 1, 1, 0.85, 1); g2.add_color_stop_rgba(0.6, 0.7, 1, 0.5, 0.95); g2.add_color_stop_rgba(1, 0.35, 0.8, 0.45, 0.95)
    ctx.arc(x, y, r * 0.86, 0, 7); ctx.set_source(g2); ctx.fill()
    ctx.save(); ctx.arc(x, y, r * 0.86, 0, 7); ctx.clip()
    ctx.set_line_width(r * 0.05)
    for k in range(5):
        ctx.arc(x, y, (r * 0.86) * (((k / 5) + t * 0.5) % 1.0), 0, 7); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.stroke()
    ctx.restore()
    rnd = random.Random(9)
    for k in range(14):
        a = rnd.uniform(0, 6.28) + t * rnd.uniform(0.5, 1.5); d = r * rnd.uniform(1.1, 1.8)
        sx, sy = x + math.cos(a) * d, y + math.sin(a) * d
        star(ctx, sx, sy, 9 * power * (0.6 + 0.4 * math.sin(t * 6 + k)))

def star(ctx, x, y, r):
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.25, y - r * 0.25); ctx.line_to(x + r, y); ctx.line_to(x + r * 0.25, y + r * 0.25)
    ctx.line_to(x, y + r); ctx.line_to(x - r * 0.25, y + r * 0.25); ctx.line_to(x - r, y); ctx.line_to(x - r * 0.25, y - r * 0.25); ctx.close_path()
    ctx.set_source_rgba(1, 1, 0.85, 0.95); ctx.fill()

def lint_lands(ctx, t, portal_power=0.7, dusk=0.0):
    sky(ctx, 'ffcfa8' if dusk < 0.5 else 'c99bc4', 'ffb3a7' if dusk < 0.5 else 'f2a07b')
    for (x, y, w, h, r) in ((220, 190, 300, 110, -0.08), (760, 330, 260, 95, 0.1), (470, 520, 220, 80, -0.05), (900, 120, 200, 70, 0.06)):
        sheet_cloud(ctx, x, y, w, h, r, t)
    puffy_hill(ctx, 900, hexc('d8c8e6'), 1, amp=50, r=110)
    sock_pile(ctx, 330, 470, 1000, 380)
    # portal hill
    ctx.move_to(560, 1020); ctx.curve_to(640, 820, 720, 760, 820, 760); ctx.curve_to(920, 760, 1000, 840, 1200, 1000); ctx.line_to(1200, 1100); ctx.line_to(560, 1100); ctx.close_path()
    ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('c4b2dc')); ctx.fill()
    portal(ctx, 820, 660, 70, t, portal_power)
    puffy_hill(ctx, 1040, hexc('bba9d6'), 2, amp=40, r=100)
    coin_river(ctx, t)
    puffy_hill(ctx, 1560, hexc('a998c9'), 3, amp=50, r=120)
    puffy_hill(ctx, 1760, hexc('9d8bc0'), 4, amp=30, r=140)

def lint_pile(ctx, x, y, s):
    rnd = random.Random(21); paths = []
    for k in range(11):
        a = math.pi + k * math.pi / 10
        paths.append(lambda a=a, k=k: ellipse(ctx, x + math.cos(a) * 210 * s, y + math.sin(a) * 110 * s, (70 + (k % 3) * 14) * s, (70 + (k % 3) * 14) * s))
    paths.append(lambda: ellipse(ctx, x, y - 30 * s, 210 * s, 110 * s))
    toon(ctx, paths, hexc('cfc5e3'), lw=6 * s)

def fluff_burst(ctx, x, y, u, s=1.0, n=14, col=(1, 1, 1)):
    if u <= 0 or u >= 1: return
    rnd = random.Random(4)
    for k in range(n):
        a = rnd.uniform(-math.pi, 0) if True else 0
        d = (60 + 260 * ease_out(u)) * s * rnd.uniform(0.6, 1.2)
        r = (40 * (1 - u) + 6) * s * rnd.uniform(0.6, 1.3)
        ctx.set_source_rgba(col[0], col[1], col[2], 0.95 * (1 - u))
        ellipse(ctx, x + math.cos(a) * d, y + math.sin(a) * d * 0.8, r, r); ctx.fill()

def speed_lines(ctx, t, vertical=True, n=26, alpha=0.6, seed=1):
    rnd = random.Random(seed)
    for k in range(n):
        x = rnd.uniform(0, W); L = rnd.uniform(150, 500); sp = rnd.uniform(2500, 4500)
        y = (rnd.uniform(0, H + L) - t * sp) % (H + L) - L
        ctx.set_line_width(rnd.uniform(3, 9)); ctx.set_source_rgba(1, 1, 1, alpha)
        if vertical:
            ctx.move_to(x, y); ctx.line_to(x, y + L)
        else:
            ctx.move_to(y * W / H, x * H / W); ctx.line_to(y * W / H + L, x * H / W)
        ctx.stroke()

# ------------------------------------------------------------ DRYER
def dryer_front(ctx, t, spin, laundry=1.0, crack=0.0, door_open=0.0, start_glow=0.0, inner=None):
    # enamel
    ctx.rectangle(-500, -500, W + 1000, H + 1000); setc(ctx, hexc('eef1f5')); ctx.fill()
    g = cairo.LinearGradient(0, 0, W, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.08); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.1)
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    # control panel
    toon(ctx, [lambda: rrect(ctx, 40, 60, 1040, 380, 40)], hexc('d9e0e8'), lw=6)
    toon(ctx, [lambda: rrect(ctx, 330, 150, 650, 270, 20)], hexc('1c2730'), lw=5)
    ctx.select_font_face('Archivo Black'); ctx.set_font_size(64)
    ctx.set_source_rgba(0.35, 1, 0.6, 0.95); ctx.move_to(372, 238); ctx.show_text('SPIN')
    for kx in (175,):
        toon(ctx, [lambda: ellipse(ctx, kx, 215, 78, 78)], hexc('c3ccd6'), lw=6)
        ctx.save(); ctx.translate(kx, 215); ctx.rotate(t * 0.0 + 0.6); ctx.rectangle(-8, -70, 16, 50); setc(ctx, DARK); ctx.fill(); ctx.restore()
    # START button
    bx, by = 875, 215
    if start_glow > 0:
        gg = cairo.RadialGradient(bx, by, 10, bx, by, 150); gg.add_color_stop_rgba(0, 0.4, 1, 0.5, 0.8 * start_glow); gg.add_color_stop_rgba(1, 0.4, 1, 0.5, 0)
        ctx.set_source(gg); ctx.arc(bx, by, 150, 0, 7); ctx.fill()
    toon(ctx, [lambda: ellipse(ctx, bx, by, 82, 82)], hexc('42c26a') if start_glow > 0 else hexc('3a9a58'), lw=6)
    ctx.select_font_face('Archivo Black'); ctx.set_font_size(30); te = ctx.text_extents('START')
    setc(ctx, (1, 1, 1)); ctx.move_to(bx - te.x_advance / 2, by + 11); ctx.show_text('START')
    # window
    wx, wy, R = 540, 1120, 470
    toon(ctx, [lambda: ellipse(ctx, wx, wy, R + 40, R + 40)], hexc('c9d1da'), lw=7)
    # drum interior
    ctx.save(); ellipse(ctx, wx, wy, R - 30, R - 30); ctx.clip()
    gi = cairo.RadialGradient(wx, wy, 40, wx, wy, R); gi.add_color_stop_rgb(0, *hexc('5a616c')[:3]); gi.add_color_stop_rgb(1, *hexc('23272d')[:3])
    ctx.rectangle(0, 0, W, H); ctx.set_source(gi); ctx.fill()
    ctx.save(); ctx.translate(wx, wy); ctx.rotate(spin)
    for ring in (150, 260, 360):
        for k in range(int(ring / 12)):
            a = k * 2 * math.pi / int(ring / 12)
            ctx.arc(math.cos(a) * ring, math.sin(a) * ring, 7, 0, 7); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    # baffles
    for k in range(3):
        ctx.save(); ctx.rotate(k * 2 * math.pi / 3); rrect(ctx, -40, R - 110, 40, R, 20); setc(ctx, hexc('7d8591')); ctx.fill(); ctx.restore()
    ctx.restore()
    if crack > 0:
        cx, cy = wx + 150, wy - 170
        pts = [(cx - 40, cy - 150), (cx + 10, cy - 70), (cx - 25, cy - 10), (cx + 30, cy + 60), (cx - 5, cy + 150)]
        gl = cairo.RadialGradient(cx, cy, 10, cx, cy, 260 * crack); gl.add_color_stop_rgba(0, 0.8, 1, 0.5, 0.9 * min(1, crack)); gl.add_color_stop_rgba(1, 0.6, 1, 0.4, 0)
        ctx.set_source(gl); ctx.arc(cx, cy, 260 * crack, 0, 7); ctx.fill()
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]
        ctx.set_line_width(26 * min(crack, 1.5)); ctx.set_source_rgba(0.75, 1, 0.45, 1); ctx.set_line_join(cairo.LINE_JOIN_MITER); ctx.stroke_preserve()
        ctx.set_line_width(9 * min(crack, 1.5)); ctx.set_source_rgba(1, 1, 0.85, 1); ctx.stroke()
    # laundry
    if laundry:
        rnd = random.Random(2)
        cols = ['3e8ef7', 'f5c542', 'e86fb0', 'ffffff', '42c26a', '8f6bd8']
        for k in range(10):
            base_a = rnd.uniform(0, 6.28)
            if spin == 0 and inner != 'spin':
                lx = wx + rnd.uniform(-260, 260); ly = wy + 300 + rnd.uniform(-40, 70)
                rot = rnd.uniform(-1, 1)
            else:
                a = base_a + spin * rnd.uniform(0.8, 1.2)
                d = rnd.uniform(200, 330); lx = wx + math.cos(a) * d; ly = wy + math.sin(a) * d; rot = a
            ctx.save(); ctx.translate(lx, ly); ctx.rotate(rot)
            toon(ctx, [lambda: rrect(ctx, -90, -40, 90, 40, 30)], hexc(cols[k % len(cols)]), lw=5)
            ctx.set_line_width(4); ctx.set_source_rgba(0, 0, 0, 0.2); ctx.move_to(-60, 0); ctx.curve_to(-20, -20, 20, 20, 60, 0); ctx.stroke()
            ctx.restore()
    ctx.restore()
    return wx, wy, R

def dryer_glass(ctx, wx, wy, R, door=1.0):
    if door <= 0: return
    ctx.save(); ctx.translate(wx + (1 - door) * 520, wy); ctx.scale(max(door, 0.05), 1)
    ctx.arc(0, 0, R - 15, 0, 7); ctx.set_line_width(58); setc(ctx, DARK); ctx.stroke()
    ctx.arc(0, 0, R - 15, 0, 7); ctx.set_line_width(44); setc(ctx, hexc('aab4bf')); ctx.stroke()
    ctx.arc(0, 0, R - 40, 0, 7); ctx.set_source_rgba(0.75, 0.85, 1, 0.12); ctx.fill()
    ctx.arc(0, 0, R - 90, -2.6, -1.6); ctx.set_line_width(26); ctx.set_source_rgba(1, 1, 1, 0.45); ctx.stroke()
    ctx.arc(0, 0, R - 140, -2.5, -2.0); ctx.set_line_width(12); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------ OVERLAYS
def timer_overlay(ctx, t):
    if t < T_TIMER_IN or t > 41.5 + 0.0: return
    if 33.4 <= t < 33.4: return
    left = max(0, math.ceil(T_ZERO - t - 1e-6))
    u = seg(t, T_TIMER_IN, T_TIMER_IN + 0.3)
    sc = lerp(2.2, 1.0, back_out(u)) if u < 1 else 1.0
    pulse = 1.0 + (0.06 * max(0, 1 - ((t - T_ZERO + left) % 1.0) * 5) if left <= 5 else 0)
    bg = hexc('2a1b3d') if left > 5 else hexc('c4262e')
    text_pill(ctx, f'DOOR OPENS IN 0:{left:02d}', W / 2, 165, size=50, bg=bg, scale=sc * pulse, alpha=u if u < 1 else 1.0)

def overlays(ctx, t):
    if t < 2.2:
        u = seg(t, 0.05, 0.35)
        big_text(ctx, ['WHERE DO LOST', 'SOCKS GO?'], W / 2, 250, size=92, hi=[None, hexc('f5c542')], scale=lerp(0.6, 1, back_out(u)), alpha=min(1, u * 2))
    if 4.6 <= t < 6.9:
        u = seg(t, 4.6, 4.95); o = 1 - seg(t, 6.6, 6.9)
        big_text(ctx, ['THE LINT LANDS'], W / 2, 330, size=104, hi=[hexc('fff1dc')], scale=lerp(0.4, 1, back_out(u)), alpha=o, rot=-0.04)
    timer_overlay(ctx, t)
    if t >= 45.9:
        u = seg(t, 45.9, 46.2)
        big_text(ctx, ['FOLLOW FOR', 'PART 2 →'], W / 2, 1560 if False else 1660, size=88, hi=[None, hexc('f5c542')], scale=lerp(0.5, 1, back_out(u)) * (1 + 0.03 * math.sin(t * 8)), alpha=min(1, u * 2))
    if t >= 46.55:
        u = seg(t, 46.55, 46.8)
        text_pill(ctx, 'SPIN CYCLE: STARTING', W / 2, 410, size=46, bg=hexc('c4262e'), scale=lerp(1.8, 1, back_out(u)), alpha=min(1, u * 2))

# ------------------------------------------------------------ SCENES
def s01(ctx, t):
    lt = t
    z = lerp(1.0, 1.25, ease(lt / 2.2))
    ctx.save(); cam(ctx, 540, 1060, z); shake(ctx, t, 6)
    spin = t * 9.0
    crack = ease(seg(lt, 0.8, 1.1)) * (1 + 0.15 * math.sin(t * 40)) + (0.6 * seg(lt, 1.5, 1.8))
    wx, wy, R = dryer_front(ctx, t, spin, crack=crack)
    # pip pressed to glass
    ctx.save(); ellipse(ctx, wx, wy, R - 30, R - 30); ctx.clip()
    st = seg(lt, 1.35, 1.8)
    if lt < 1.8:
        px = lerp(wx, wx + 150, ease(st)); py = lerp(wy + 230, wy - 140, ease(st))
        sxv = lerp(1.18, 0.35, ease(st)); syv = lerp(0.92, 2.3, ease(st))
        rot = math.sin(t * 7) * 0.35 * (1 - st) + st * 0.4
        sock(ctx, px, py, 1.25, eyes='spiral', mouth='scream', sx=sxv, sy=syv, rot=rot, t=t,
             armL=(-110, -60 + math.sin(t * 30) * 30), armR=(110, -80 + math.cos(t * 30) * 30))
    ctx.restore()
    dryer_glass(ctx, wx, wy, R)
    if lt > 1.75 and lt < 2.05:
        fluff_burst(ctx, wx + 150, wy - 170, seg(lt, 1.75, 2.05), s=1.2, col=(0.85, 1, 0.6))
    ctx.restore()
    if 1.78 < lt < 1.95:
        ctx.set_source_rgba(1, 1, 0.85, 0.75 * (1 - seg(lt, 1.78, 1.95))); ctx.paint()

def s02(ctx, t):
    lt = t - 2.2
    if lt < 1.4:  # tunnel fall
        g = cairo.LinearGradient(0, 0, W, 0)
        g.add_color_stop_rgb(0, *hexc('6c5a99')[:3]); g.add_color_stop_rgb(0.5, *hexc('c9b8e6')[:3]); g.add_color_stop_rgb(1, *hexc('6c5a99')[:3])
        ctx.set_source(g); ctx.paint()
        # swirling fluff walls
        for k in range(16):
            yy = ((k * 160 - lt * 2600) % (H + 400)) - 200
            for side in (-1, 1):
                xx = W / 2 + side * (430 + 40 * math.sin(k))
                toon(ctx, [lambda xx=xx, yy=yy: ellipse(ctx, xx, yy, 150, 110)], hexc('b5a5d6'), lw=5)
        speed_lines(ctx, lt, vertical=True, n=30, alpha=0.55)
        py = lerp(-200, H + 250, lt / 1.4)
        sock(ctx, W / 2 + math.sin(lt * 6) * 60, py, 1.15, eyes='wide', mouth='scream', rot=lt * 9, t=t,
             armL=(-90, -110), armR=(90, -110))
        return
    lt2 = lt - 1.4  # 0..3.4 in the lands
    zt = seg(lt2, 0.75, 2.1)
    z = lerp(2.6, 1.0, ease(zt))
    cx = lerp(540, 540, zt); cy = lerp(1600, 960, ease(zt))
    ctx.save(); cam(ctx, cx, cy, z)
    if lt2 < 0.25: shake(ctx, t, 10 * (1 - lt2 / 0.25))
    lint_lands(ctx, t, portal_power=0.75)
    pop = back_out(seg(lt2, 0.15, 0.6))
    sock(ctx, 540, 1730 - 0 + (1 - pop) * 160, 0.62, eyes='wide' if lt2 < 2.6 else 'normal', mouth='o' if lt2 < 2.8 else 'open', t=t,
         look=(0, -8), armL=(-50, -40), armR=(60, -50), talk=talking(t, 'v02'))
    lint_pile(ctx, 540, 1800, 0.62)
    fluff_burst(ctx, 540, 1730, seg(lt2, 0.0, 0.7), s=1.0, n=16, col=hexc('e9e2f5'))
    ctx.restore()

def s03_bg(ctx, t):
    sky(ctx)
    sheet_cloud(ctx, 250, 250, 300, 110, -0.08, t); sheet_cloud(ctx, 820, 420, 240, 90, 0.08, t)
    puffy_hill(ctx, 800, hexc('d8c8e6'), 1, amp=40, r=110)
    sock_pile(ctx, 860, 560, 860, 300, seed=4, scale=0.6)
    puffy_hill(ctx, 1000, hexc('bba9d6'), 2, amp=40, r=110)
    puffy_hill(ctx, 1560, hexc('ab9bcb'), 6, amp=25, r=150)

def s03(ctx, t):
    lt = t - 7.0
    scream = 13.3 <= t <= 14.15
    ctx.save()
    if scream: shake(ctx, t, 14)
    s03_bg(ctx, t)
    rise = back_out(seg(lt, 0.0, 0.45), 2.4)
    jump = math.sin(seg(t, 13.3, 13.9) * math.pi) * 90 if t >= 13.3 else 0
    rx, ry, rs = 330, 1640, 1.35
    tk = talking(t, 'v03')
    gest = math.sin(lt * 3.0)
    eyes = 'blink' if lt < 0.4 or (3.0 < lt < 3.12) else ('wide' if scream else 'normal')
    pressed = '2' if 13.15 <= t < 13.5 else None
    remy(ctx, rx, ry + (1 - rise) * 520 - jump, rs, eyes=eyes, t=t, talk=tk,
         armL=(-80 + gest * 20, -30 - 60 * (0.5 + 0.5 * gest)), armR=(70, -20 + 40 * gest) if not (12.0 < t < 13.2) else (30, 110),
         glow=1.0 if lt > 0.35 else seg(lt, 0.2, 0.35), pressed=pressed)
    lint_pile(ctx, rx, 1700, 0.9) if lt < 0.5 else None
    fluff_burst(ctx, rx, 1650, seg(lt, 0.0, 0.6), s=1.2, col=hexc('e9e2f5'))
    # pip
    bx, by = remy_button_pos(rx, ry - jump, rs, '2')
    px, py, ps = 770, 1640, 1.35
    reach = ease(seg(t, 12.7, 13.15)) * (1 - ease(seg(t, 13.35, 13.6)))
    shoulder = (px - 55 * ps, py - 150 * ps)
    want = (-(bx - shoulder[0]) / ps, (by - shoulder[1]) / ps)
    armRr = (lerp(60, want[0], reach), lerp(40, want[1], reach))
    lean = -0.12 * reach
    peyes = 'wide' if scream else ('normal')
    pm = 'scream' if t >= 13.45 and t <= 14.15 else ('open' if 12.2 < t < 13.4 else 'smile')
    sock(ctx, px, py - jump * 0.9, ps, face=-1, eyes=peyes, mouth=pm, t=t, rot=lean, armR=armRr if not scream else (90, -120),
         armL=(-60, 40) if not scream else (-90, -120), look=(-6, 0), blink=(9.5 < t < 9.62))
    ctx.restore()

def s04(ctx, t):
    lt = t - 14.4
    z = lerp(1.12, 1.3, ease(lt / 8.0))
    ctx.save(); cam(ctx, 700, 820, z)
    lint_lands(ctx, t, portal_power=0.85 + 0.15 * math.sin(t * 3))
    ctx.restore()
    # foreground characters, big
    tk = talking(t, 'v06')
    point = ease(seg(lt, 0.2, 0.6))
    remy(ctx, 290, 1880, 1.55, t=t, talk=tk, armL=(-60, 50), armR=(lerp(60, 150, point), lerp(60, -160, point)),
         eyes='blink' if 17.8 < t < 17.92 else 'normal')
    pose = ease(seg(t, 19.2, 19.5)); flop = ease(seg(t, 21.55, 21.8))
    tp = talking(t, 'v07')
    arms_hip = ((-40, 55), (40, 55))
    armL = (lerp(-60, -100, pose), lerp(40, -30, pose)); armR = (lerp(60, 110, pose), lerp(40, -160, pose))
    if flop > 0:
        armL = (lerp(armL[0], -30, flop), lerp(armL[1], 90, flop)); armR = (lerp(armR[0], 30, flop), lerp(armR[1], 90, flop))
    sc = 1.55 * (1 + 0.07 * pose * (1 - flop))
    eyes = 'normal'
    mouth = 'grin' if pose > 0 and flop == 0 else ('wavy' if flop > 0 and tp == 0 else 'open')
    if tp > 0: mouth = 'open'
    sock(ctx, 770, 1880, sc, face=-1, t=t, eyes=eyes, mouth=mouth, talk=tp if tp else 0, armL=armL, armR=armR,
         look=((-12, -10) if lt < 4.6 else ((8, -4) if flop else (-4, 0))))

def s05(ctx, t):
    lt = t - 22.4
    if lt < 2.0:  # 5a slide
        u = lt / 2.0
        sky(ctx, 'ffd2a6', 'ffa98f')
        sheet_cloud(ctx, 800, 220, 260, 90, 0.1, t)
        ctx.save(); ctx.translate(-u * 120, -u * 260)
        # slope diagonal of socks
        ctx.move_to(-300, 500); ctx.line_to(1500, 2300); ctx.line_to(-300, 2600); ctx.close_path()
        ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('7d6aa8')); ctx.fill()
        rnd = random.Random(3); cols = ['e0413a', '3e8ef7', '42c26a', 'f5c542', 'e86fb0', '8f6bd8', 'ff8c42', 'ffffff']
        ctx.save(); ctx.move_to(-300, 500); ctx.line_to(1500, 2300); ctx.line_to(-300, 2600); ctx.close_path(); ctx.clip()
        for k in range(260):
            d = rnd.uniform(0, 2600); off = rnd.uniform(0, 900)
            xx = -300 + d * 0.707 - off * 0.707 + off * 0.0; yy = 500 + d * 0.707 + off * 0.707
            ctx.save(); ctx.translate(xx, yy); ctx.rotate(rnd.uniform(-3, 3)); s_ = rnd.uniform(0.7, 1.1); ctx.scale(s_, s_)
            toon(ctx, [lambda: rrect(ctx, -16, -52, 16, 0, 13), lambda: rrect(ctx, -16, -18, 34, 0, 9)], hexc(rnd.choice(cols)), lw=3)
            ctx.restore()
        ctx.restore()
        d = lerp(150, 1500, u); bx = -300 + d * 0.707 + 60; by = 500 + d * 0.707 - 40
        ctx.save(); ctx.translate(bx, by); ctx.rotate(math.pi / 4 + math.sin(t * 20) * 0.04)
        toon(ctx, [lambda: rrect(ctx, -250, -30, 250, 10, 30)], hexc('3e8ef7'))
        ctx.set_line_width(10); setc(ctx, DARK); ctx.move_to(-120, -30); ctx.curve_to(-60, -110, 60, -110, 120, -30); ctx.stroke()
        sock(ctx, 100, -25, 0.85, face=1, t=t, eyes='happy', mouth='grin', armL=(-70, -120), armR=(80, -130), rot=-0.25)
        remy(ctx, -110, -25, 0.7, t=t, eyes='squint', armL=(70, 20), armR=(80, 0), rot=-0.25)
        ctx.restore()
        ctx.restore()
        speed_lines(ctx, lt, vertical=True, n=20, alpha=0.5, seed=7)
        return
    if lt < 4.0:  # 5b coin river top-down
        u = lt - 2.0
        setc(ctx, hexc('e8b23a')); ctx.paint()
        rnd = random.Random(8)
        for k in range(420):
            x = rnd.uniform(-40, W + 40); y = (rnd.uniform(-60, H + 60) + u * 260 * rnd.uniform(0.8, 1.2)) % (H + 120) - 60
            r = rnd.uniform(26, 44); col = hexc('ffd84a') if rnd.random() < 0.7 else hexc('dfe4ea')
            ellipse(ctx, x, y, r, r); setc(ctx, col); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, hexc('9a6a10')); ctx.stroke()
            ellipse(ctx, x, y, r * 0.7, r * 0.7); ctx.set_source_rgba(0.6, 0.4, 0.05, 0.35); ctx.set_line_width(3); ctx.stroke()
        # banks
        for side in (0, 1):
            puffy_hill(ctx, 0, hexc('b5a5d6'), 9 + side, amp=0, r=80, x0=-400, x1=-100) if False else None
        hop = 0.5
        k = int(u / hop); fu = (u % hop) / hop
        y_ = lerp(1650, 450, u / 2.0)
        x_ = 540 + (1 if k % 2 else -1) * lerp(-140, 140, fu)
        hgt = math.sin(fu * math.pi)
        for (dx, who) in ((-120, 'remy'), (110, 'pip')):
            ctx.set_source_rgba(0, 0, 0, 0.25); ellipse(ctx, x_ + dx, y_ + 20, 70, 22); ctx.fill()
            sc = 0.75 * (1 + 0.25 * hgt)
            if who == 'pip':
                sock(ctx, x_ + dx, y_ - hgt * 120, sc, t=t, eyes='happy', mouth='grin', armL=(-80, -90), armR=(80, -90))
            else:
                remy(ctx, x_ + dx, y_ - hgt * 120, sc * 0.85, t=t, armL=(-70, -60), armR=(70, -60))
        return
    # 5c slingshot
    u = lt - 4.0
    sky(ctx, 'ffd2a6', 'ffb3a7')
    puffy_hill(ctx, 1000, hexc('d8c8e6'), 1, amp=30, r=110)
    puffy_hill(ctx, 1500, hexc('ab9bcb'), 6, amp=20, r=150)
    # fluff wall right
    wall = lambda: [ellipse(ctx, 1000 + (k % 2) * 40, 500 + k * 120, 140, 110) for k in range(11)]
    toon(ctx, [lambda k=k: ellipse(ctx, 980 + (k % 2) * 50, 450 + k * 115, 150, 115) for k in range(12)], hexc('cfc5e3'))
    # pencils
    for px_ in (280, 470):
        ctx.save(); ctx.translate(px_, 1560)
        toon(ctx, [lambda: ctx.rectangle(-18, -420, 36, 420)], hexc('f5c542'))
        toon(ctx, [lambda: (ctx.move_to(-18, -420), ctx.line_to(0, -470), ctx.line_to(18, -420), ctx.close_path())], hexc('f2d2a6'), lw=5)
        toon(ctx, [lambda: ctx.rectangle(-18, -10, 36, 30)], hexc('e86fb0'), lw=5)
        ctx.restore()
    pull = ease(seg(u, 0.0, 0.55)); launch = seg(u, 0.55, 0.8)
    if u < 0.55:
        pip_x = lerp(375, 170, pull)
    else:
        pip_x = lerp(170, 1010, ease_out(launch))
    pip_y = 1520 - (0 if u < 0.55 else math.sin(launch * math.pi) * 200)
    band_x = pip_x - 60 if u < 0.62 else 375 + math.sin((u - 0.62) * 60) * 30 * max(0, 1 - (u - 0.62) * 4)
    ctx.set_line_width(16); setc(ctx, DARK); ctx.move_to(280, 1160); ctx.line_to(band_x, 1380); ctx.line_to(470, 1160); ctx.stroke()
    ctx.set_line_width(10); setc(ctx, hexc('ff6fb5')); ctx.move_to(280, 1160); ctx.line_to(band_x, 1380); ctx.line_to(470, 1160); ctx.stroke()
    # remy watching bottom-left
    remy(ctx, 700, 1880, 1.0, t=t, eyes='blink' if (1.4 < u < 1.5 or 1.65 < u < 1.75) else 'squint', armL=(-40, 70), armR=(40, 70))
    if u < 0.8:
        sock(ctx, pip_x, pip_y, 0.95, face=1, t=t, eyes='happy' if u < 0.55 else 'wide', mouth='grin', rot=(-0.2 if u < 0.55 else math.pi / 2 * ease(launch)),
             sx=(1.0 if u < 0.55 else 1.0 + 0.3 * launch), sy=(1.0 if u < 0.55 else 0.8), armL=(-80, -40), armR=(80, -60))
    else:
        # stuck in wall: only foot & lower half sticking out sideways
        ctx.save(); ctx.translate(790, 1180 + math.sin((u - 0.8) * 40) * 6 * max(0, 1 - (u - 0.8) * 3)); ctx.rotate(math.pi / 2 + math.sin((u - 0.8) * 30) * 0.06)
        sock(ctx, 0, 0, 0.95, face=1, t=t, armL=(-60, 60), armR=(60, 60))
        ctx.restore()
        toon(ctx, [lambda k=k: ellipse(ctx, 1090 + (k % 2) * 30, 1000 + k * 90, 90, 80) for k in range(4)], hexc('d8cfea'))
        fluff_burst(ctx, 960, 1180, seg(u, 0.8, 1.3), s=1.0, col=hexc('f0eaf8'))
        if u > 0.82:
            big_text(ctx, ['SPLAT!'], 640, 820, size=120, hi=[hexc('f5c542')], scale=back_out(seg(u, 0.82, 1.0)), alpha=1 - seg(u, 1.5, 1.8), rot=-0.12)

def s06_bg(ctx, t, shake_amt):
    sky(ctx, '8e6fae', 'e7a08d')
    sheet_cloud(ctx, 200, 260, 260, 90, -0.1, t, a=0.6)
    puffy_hill(ctx, 1500, hexc('8f7db4'), 3, amp=30, r=130)

def s06(ctx, t):
    lt = t - 28.4
    rise = ease_out(seg(lt, 0.2, 2.2))
    shk = 16 * (1 - seg(lt, 1.8, 2.6)) if lt < 2.6 else (8 if 31.0 <= t <= 32.3 else 0)
    ctx.save(); shake(ctx, t, shk)
    s06_bg(ctx, t, shk)
    eyes = ease(seg(t, 30.2, 30.6))
    mouth = 0.0
    if 31.0 <= t <= 32.4:
        mouth = 0.35 + 0.25 * abs(math.sin((t - 31) * 6)) if t < 31.9 else 0.75 + 0.1 * math.sin(t * 30)
    lean = ease(seg(t, 30.8, 31.6))
    gy = 2050 + (1 - rise) * 1500 + lean * 120
    grizzle(ctx, 540, gy, 1.55 + 0.1 * lean, t=t, mouth=mouth, eyes=eyes, arms=0.3 * lean)
    dust(ctx, 540, 1500, 1.2, t)
    # tiny heroes at bottom
    sock(ctx, 640, 1860, 0.55, face=-1, t=t, eyes='wide', mouth='wavy', wobble=1.0, armL=(-30, -60), armR=(30, -60))
    remy(ctx, 430, 1860, 0.5, t=t, eyes='wide', armL=(-50, -80), armR=(50, -80), rot=math.sin(t * 40) * 0.03)
    ctx.restore()

def s07(ctx, t):
    lt = t - 33.4
    if t < 34.6:
        s06_bg(ctx, t, 0)
        grizzle(ctx, 960, 2300, 1.6, t=t, mouth=0.5, eyes=1.0)
        aim = ease(seg(t, 33.5, 33.8))
        remy(ctx, 380, 1900, 2.2, t=t, talk=talking(t, 'v10'), eyes='squint', armL=(-50, 70), armR=(lerp(60, 170, aim), lerp(60, -120, aim)))
        if 34.25 <= t < 34.6:
            u = seg(t, 34.25, 34.45)
            ctx.set_line_width(10); ctx.set_dash([28, 18], -t * 400); ctx.set_source_rgba(1, 0.3, 0.3, 0.9)
            ctx.move_to(380, 1900 - 395 * 2.2); ctx.line_to(lerp(380, 1000, u), lerp(1900 - 395 * 2.2, 650, u)); ctx.stroke(); ctx.set_dash([])
        return
    u = t - 34.6
    s06_bg(ctx, t, 0)
    roar = 0.45 + 0.4 * abs(math.sin(u * 7.5))
    grizzle(ctx, 540, 1640, 1.0, t=t, mouth=roar, eyes=1.0, arms=0.25 + 0.15 * math.sin(u * 7))
    # mute icon
    ix, iy = 540 + math.sin(t * 3) * 10, 390 + math.sin(t * 4) * 10
    sc = max(0.01, back_out(seg(t, 34.6, 34.85)))
    ctx.save(); ctx.translate(ix, iy); ctx.scale(sc, sc)
    toon(ctx, [lambda: ellipse(ctx, 0, 0, 120, 120)], (1, 1, 1), lw=7)
    ctx.move_to(-62, -26); ctx.line_to(-30, -26); ctx.line_to(10, -62); ctx.line_to(10, 62); ctx.line_to(-30, 26); ctx.line_to(-62, 26); ctx.close_path()
    setc(ctx, DARK); ctx.fill()
    ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(0.9, 0.2, 0.2); ctx.move_to(-80, -80); ctx.line_to(80, 80); ctx.stroke()
    ctx.restore()
    # tiptoe
    walk = seg(t, 35.0, 38.0)
    step = (t * 2.6) % 1.0; bob = abs(math.sin(step * math.pi)) * 40
    rx = lerp(120, 760, walk); px = rx + 210
    remy(ctx, rx, 1840 - bob, 0.85, t=t, eyes='squint', armL=(-40, -70), armR=(60, -40), rot=0.08)
    sock(ctx, px, 1840 - abs(math.sin(step * math.pi + 1.2)) * 40, 0.95, t=t, eyes='normal', look=(-6, -6), mouth='frown',
         armL=(-50, -90), armR=(60, -80), rot=0.08)

def s08(ctx, t):
    lt = t - 38.0
    sky(ctx, 'ffcfa8', 'ffb3a7')
    sheet_cloud(ctx, 160, 180, 220, 80, -0.1, t, a=0.8)
    power = 1.0 + 0.4 * ease(seg(t, 38.0, 41.0))
    portal(ctx, 540, 620, 250, t, power=power)
    ctx.move_to(-100, 1200); ctx.curve_to(200, 950, 880, 950, 1180, 1200); ctx.line_to(1180, 2000); ctx.line_to(-100, 2000); ctx.close_path()
    ctx.set_line_width(10); setc(ctx, DARK); ctx.stroke_preserve(); setc(ctx, hexc('c4b2dc')); ctx.fill()
    puffy_hill(ctx, 1640, hexc('a998c9'), 3, amp=30, r=120)
    sal = ease(seg(t, 40.6, 40.9))
    remy(ctx, 810, 1420, 0.95, t=t, talk=talking(t, 'v12'), eyes='droopy', battery=1,
         armL=(-60, 50), armR=(lerp(60, 30, sal), lerp(40, -150, sal)), glow=0.8 + 0.2 * math.sin(t * 9))
    leap = seg(t, 41.0, 41.42)
    if leap <= 0:
        reach = ease(seg(t, 38.2, 38.5))
        sock(ctx, 300, 1800, 1.5, face=1, t=t, talk=talking(t, 'v11'), mouth='open' if talking(t, 'v11') else 'frown',
             eyes='sad' if t > 39.0 else 'normal', look=(10, -4), armL=(-70, 40), armR=(lerp(60, 200, reach), lerp(40, -60, reach)))
    else:
        x = lerp(300, 540, ease(leap)); y = lerp(1800, 700, ease_out(leap)) - math.sin(leap * math.pi) * 200
        sock(ctx, x, y, lerp(1.5, 0.2, ease(leap)), t=t, eyes='wide', mouth='grin', rot=leap * 4, armL=(-90, -100), armR=(90, -110))
    if t > 41.3:
        ctx.set_source_rgba(1, 1, 0.9, seg(t, 41.3, 41.5)); ctx.paint()

def dusk_hill_scene(ctx, t, hold_pull=0.0):
    sky(ctx, 'b98ac0', 'f3a37a')
    sheet_cloud(ctx, 820, 240, 240, 80, 0.1, t, a=0.7)
    puffy_hill(ctx, 1100, hexc('9b86bf'), 2, amp=40, r=110)
    puffy_hill(ctx, 1600, hexc('8a76b0'), 3, amp=25, r=140)
    grizzle(ctx, 540, 1950, 0.9, t=t, mouth=0.0, eyes=1.0, hold=True, soft=True)
    # penny in grizzle's arms
    wav = math.sin(t * 16)
    py = lerp(1780, 1740, hold_pull)
    sock(ctx, 520, py, 0.75, face=-1, penny=True, t=t, mouth='open' if talking(t, 'v13') else 'smile',
         eyes='wide' if t < 43.6 else 'normal', armL=(-60 + wav * 20, -120), armR=(70 - wav * 20, -130) if t < 43.6 else (60, 40), look=(0, -8))
    hp = hold_pull
    for side in (-1, 1):
        pts = [(540 + side * (330 - 200 * u - 40 * hp * u), 1610 + 170 * u - 30 * u * u, 58 - 18 * u) for u in (0, 0.25, 0.5, 0.75, 1.0)]
        toon(ctx, [lambda p=p: ellipse(ctx, p[0], p[1], p[2], p[2]) for p in pts], LINT)

def s09(ctx, t):
    lt = t - 41.5
    if t < 43.4:
        # bottom panel
        ctx.save(); ctx.move_to(0, 1000); ctx.line_to(W, 900); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.clip()
        ctx.translate(540, 1430); ctx.scale(0.78, 0.78); ctx.translate(-540, -1380)
        dusk_hill_scene(ctx, t)
        ctx.restore()
        # top panel
        ctx.save(); ctx.move_to(0, 0); ctx.line_to(W, 0); ctx.line_to(W, 880); ctx.line_to(0, 980); ctx.close_path(); ctx.clip()
        g = cairo.RadialGradient(540, 300, 50, 540, 300, 900); g.add_color_stop_rgb(0, 0.95, 1, 0.75); g.add_color_stop_rgb(1, 0.45, 0.8, 0.45)
        ctx.set_source(g); ctx.paint()
        ctx.save(); ctx.translate(540, 450); ctx.rotate(t * 0.4)
        for k in range(16):
            ctx.rotate(math.pi / 8); ctx.move_to(0, 0); ctx.line_to(1200, -60); ctx.line_to(1200, 60); ctx.close_path(); ctx.set_source_rgba(1, 1, 1, 0.18); ctx.fill()
        ctx.restore()
        tk = talking(t, 'v14')
        sock(ctx, 540, 1250 + math.sin(t * 2) * 10, 2.6, t=t, eyes='wide', mouth='scream' if tk else 'o', look=(0, 10), rot=0.05,
             armL=(-90, -60), armR=(90, -70))
        ctx.restore()
        ctx.move_to(0, 980); ctx.line_to(W, 880); ctx.set_line_width(34); setc(ctx, DARK); ctx.stroke()
        ctx.move_to(0, 980); ctx.line_to(W, 880); ctx.set_line_width(20); setc(ctx, (1, 1, 1)); ctx.stroke()
        if lt < 0.15:
            ctx.set_source_rgba(1, 1, 1, 1 - lt / 0.15); ctx.paint()
        return
    u = seg(t, 43.4, 45.6)
    z = lerp(1.0, 1.4, ease(u))
    ctx.save(); cam(ctx, 540, lerp(1300, 1450, ease(u)), lerp(1.08, 1.45, ease(u)))
    dusk_hill_scene(ctx, t, hold_pull=ease(seg(t, 44.0, 45.0)))
    ctx.restore()
    # warm vignette
    g = cairo.RadialGradient(540, 1000, 300, 540, 1000, 1300); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.15, 0.05, 0.2, 0.55)
    ctx.set_source(g); ctx.paint()

def s10(ctx, t):
    lt = t - 45.6
    door = ease(seg(t, 45.85, 46.0))
    spin = 0.0 if t < 46.6 else ((t - 46.6) ** 2) * 2.2
    shk = 12 * (1 - seg(t, 46.0, 46.25)) if t >= 46.0 else (8 * (1 - seg(t, 45.72, 45.9)) if t >= 45.72 else 0)
    ctx.save(); cam(ctx, 540, 1060, 1.0); shake(ctx, t, shk)
    wx, wy, R = dryer_front(ctx, t, spin, start_glow=(1.0 if t >= 46.5 else 0.0), inner='spin' if spin else None)
    ctx.save(); ellipse(ctx, wx, wy, R - 30, R - 30); ctx.clip()
    drop = ease_out(seg(t, 45.6, 45.74))
    py = lerp(wy - 600, wy + 300, drop)
    squash = 1.0 - 0.25 * math.sin(seg(t, 45.72, 45.95) * math.pi)
    if spin > 0:
        a = spin * 0.6
        px_, py_ = wx + math.sin(a) * 120, wy + 300 - (1 - math.cos(a)) * 150
    else:
        px_, py_ = wx, py
    sock(ctx, px_, py_, 1.2, t=t, sx=1 / squash, sy=squash, eyes='wide', mouth='open' if talking(t, 'v16') else 'wavy', talk=talking(t, 'v16'),
         look=(10 if t < 46.4 else 18, -10 if t > 46.3 else 0), rot=spin * 0.5 if spin else 0, armL=(-80, -40), armR=(80, -40))
    ctx.restore()
    dryer_glass(ctx, wx, wy, R, door=door)
    ctx.restore()
    # hand presses start
    hu = seg(t, 46.15, 46.5); hb = seg(t, 46.65, 46.95)
    if 46.15 <= t <= 46.95:
        hx = lerp(1500, 985, ease(hu)) if t < 46.65 else lerp(985, 1500, ease(hb))
        hand(ctx, hx + 0, 215 + 10, 0.85, rot=0.0)
    if 45.95 <= t <= 46.05:
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.paint()

SCENE_FN = {'s01_hook': s01, 's02_fall': s02, 's03_remy': s03, 's04_mission': s04, 's05_race': s05,
            's06_beast': s06, 's07_mute': s07, 's08_door': s08, 's09_twist': s09, 's10_loop': s10}

def frame(ctx, t):
    for name, a, b in SCENES:
        if a <= t < b or (name == 's10_loop' and t >= a):
            ctx.save(); SCENE_FN[name](ctx, t); ctx.restore(); break
    overlays(ctx, t)
