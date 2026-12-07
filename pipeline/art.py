"""Character and prop drawing for SOCK DROP (pycairo)."""
import math, random, cairo

W, H = 1080, 1920
DARK = (0.12, 0.08, 0.13)
LW = 7.0

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

RED = hexc('e0413a'); CREAM = hexc('fff1dc'); MUSTARD = hexc('f2b134'); TEAL = hexc('2bb5a8')
CUFF_RIB = hexc('e8d3b5')

def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def ease_out(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def back_out(x, k=1.9):
    x = max(0.0, min(1.0, x)); x -= 1; return x * x * ((k + 1) * x + k) + 1

def lerp(a, b, x): return a + (b - a) * x

def seg(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)

def rrect(ctx, x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    ctx.new_sub_path()
    ctx.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    ctx.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def ellipse(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def setc(ctx, c):
    if len(c) == 4: ctx.set_source_rgba(*c)
    else: ctx.set_source_rgb(*c)

def toon(ctx, paths, fill, lw=LW):
    """stroke-under then fill: union outline of several sub-shapes"""
    for p in paths:
        p();
    ctx.set_line_width(lw * 2); setc(ctx, DARK); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    for p in paths:
        p()
    setc(ctx, fill); ctx.fill()

def noodle(ctx, x0, y0, x1, y1, sag, color, w=9, hand=None, hand_r=0):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / L, dx / L
    c1 = (x0 + dx * 0.3 + nx * sag, y0 + dy * 0.3 + ny * sag)
    c2 = (x0 + dx * 0.7 + nx * sag * 0.6, y0 + dy * 0.7 + ny * sag * 0.6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, ww in ((DARK, w + 2 * LW * 0.85), (color, w)):
        ctx.move_to(x0, y0); ctx.curve_to(*c1, *c2, x1, y1)
        ctx.set_line_width(ww); setc(ctx, col); ctx.stroke()
    if hand is not None:
        toon(ctx, [lambda: ellipse(ctx, x1, y1, hand_r, hand_r)], hand, lw=LW * 0.8)

# ---------------------------------------------------------------- PIP / PENNY
def sock(ctx, x, y, s, face=1, eyes='normal', mouth='smile', armL=(-70, 40), armR=(70, 40),
         sx=1.0, sy=1.0, rot=0.0, wobble=0.0, penny=False, t=0.0, look=(0, 0), blink=False,
         arm_sag=(25, -25), talk=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * sx * face, s * sy)
    if wobble:
        ctx.transform(cairo.Matrix(1, 0, wobble * math.sin(t * 45) * 0.12, 1, 0, 0))
    leg = lambda: rrect(ctx, -55, -270, 55, -40, 42)
    foot = lambda: rrect(ctx, -55, -98, 122, 0, 47)
    # arms behind? draw arms after body (front)
    toon(ctx, [leg, foot], CREAM)
    ctx.save()
    leg(); foot(); ctx.clip()
    # stripes
    top = -232; bot = -55; n = 10; hh = (bot - top) / n
    for i in range(n):
        if i % 2 == 0:
            yy = top + i * hh
            if wobble:
                ctx.save(); ctx.translate(math.sin(t * 50 + i) * 4 * wobble, 0)
            ctx.rectangle(-80, yy, 160, hh); setc(ctx, RED); ctx.fill()
            if wobble: ctx.restore()
    # foot stripe continuation
    ctx.rectangle(-60, -55, 200, 18); setc(ctx, RED); ctx.fill()
    # heel / toe
    ellipse(ctx, -58, 2, 55, 52); setc(ctx, MUSTARD); ctx.fill()
    ellipse(ctx, 128, -48, 64, 75); setc(ctx, MUSTARD); ctx.fill()
    # cuff ribs
    ctx.rectangle(-60, -275, 120, 43); setc(ctx, CREAM); ctx.fill()
    ctx.set_line_width(3); setc(ctx, CUFF_RIB)
    for xx in range(-48, 56, 13):
        ctx.move_to(xx, -266); ctx.line_to(xx, -236); ctx.stroke()
    ctx.move_to(-60, -232); ctx.line_to(60, -232); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
    # soft shade on back edge
    lg = cairo.LinearGradient(-55, 0, 10, 0); lg.add_color_stop_rgba(0, 0.3, 0.1, 0.2, 0.22); lg.add_color_stop_rgba(1, 0.3, 0.1, 0.2, 0)
    ctx.rectangle(-60, -280, 80, 290); ctx.set_source(lg); ctx.fill()
    ctx.restore()
    # hole near toe
    if not penny:
        ellipse(ctx, 92, -28, 10, 7); setc(ctx, DARK); ctx.fill()
        ctx.set_line_width(2.5)
        for a in (0.3, 1.6, 2.9, 4.3):
            ctx.move_to(92 + 10 * math.cos(a), -28 + 7 * math.sin(a)); ctx.line_to(92 + 16 * math.cos(a), -28 + 12 * math.sin(a)); ctx.stroke()
    # eyes
    ex1, ex2, ey = -16 + look[0], 26 + look[0], -192 + look[1]
    for i, ex in enumerate((ex1, ex2)):
        if blink:
            ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(ex - 16, ey); ctx.curve_to(ex - 6, ey + 8, ex + 6, ey + 8, ex + 16, ey); ctx.stroke(); continue
        if eyes == 'spiral':
            ellipse(ctx, ex, ey, 22, 26); setc(ctx, (1, 1, 1)); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
            ctx.set_line_width(3.5)
            for k in range(60):
                a = k * 0.33 + t * 14 * (1 if i == 0 else -1); r = k * 0.32
                (ctx.move_to if k == 0 else ctx.line_to)(ex + r * math.cos(a), ey + r * math.sin(a) * 1.15)
            ctx.stroke(); continue
        rx, ry = (19, 24) if eyes in ('normal', 'happy') else (25, 31) if eyes == 'wide' else (16, 18)
        if eyes == 'wide':
            ellipse(ctx, ex, ey, rx + 7, ry + 7); setc(ctx, (1, 1, 1)); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
            ellipse(ctx, ex + 2, ey + 2, 12, 15); setc(ctx, DARK); ctx.fill()
            ellipse(ctx, ex - 1, ey - 4, 4, 4); setc(ctx, (1, 1, 1)); ctx.fill()
        else:
            ellipse(ctx, ex, ey, rx, ry); setc(ctx, DARK); ctx.fill()
            ellipse(ctx, ex - 6, ey - 9, 7, 7); setc(ctx, (1, 1, 1)); ctx.fill()
            ellipse(ctx, ex + 6, ey + 9, 3, 3); setc(ctx, (1, 1, 1)); ctx.fill()
        if eyes == 'sad':
            ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(ex - 18, ey - 30 - (7 if i else -7)); ctx.line_to(ex + 18, ey - 30 + (7 if i else -7)); ctx.stroke()
        if penny:
            ctx.set_line_width(4); setc(ctx, DARK)
            for k in (-1, 0, 1):
                ctx.move_to(ex + k * 9, ey - ry + 2); ctx.line_to(ex + k * 14, ey - ry - 10); ctx.stroke()
    # mouth
    mx, my = 18, -146
    setc(ctx, DARK)
    if mouth == 'smile':
        ctx.set_line_width(5); ctx.move_to(mx - 22, my - 4); ctx.curve_to(mx - 10, my + 12, mx + 10, my + 12, mx + 22, my - 4); ctx.stroke()
        ctx.set_line_width(3)
        for k in (-14, 0, 14):
            ctx.move_to(mx + k, my + 1); ctx.line_to(mx + k, my + 12); ctx.stroke()
    elif mouth == 'frown' or mouth == 'wavy':
        ctx.set_line_width(5)
        if mouth == 'frown':
            ctx.move_to(mx - 18, my + 8); ctx.curve_to(mx - 8, my - 4, mx + 8, my - 4, mx + 18, my + 8)
        else:
            ctx.move_to(mx - 22, my);
            for k in range(1, 9): ctx.line_to(mx - 22 + k * 5.5, my + (5 if k % 2 else -5))
        ctx.stroke()
    else:
        o = {'open': (14, 16), 'o': (10, 12), 'scream': (24, 34), 'grin': (22, 12)}.get(mouth, (14, 16))
        rx, ry = o
        if talk: ry = ry * (0.35 + 0.65 * talk)
        ellipse(ctx, mx, my + 6, rx, ry); setc(ctx, hexc('5a1a2a')); ctx.fill_preserve(); ctx.set_line_width(4.5); setc(ctx, DARK); ctx.stroke()
        if ry > 10:
            ctx.save(); ellipse(ctx, mx, my + 6, rx, ry); ctx.clip()
            ellipse(ctx, mx, my + 6 + ry * 0.75, rx * 0.8, ry * 0.5); setc(ctx, hexc('ff6f7d')); ctx.fill(); ctx.restore()
    if penny:  # teal bow on cuff
        bx, by = 22, -262
        toon(ctx, [lambda: (ctx.move_to(bx, by), ctx.line_to(bx - 30, by - 18), ctx.line_to(bx - 30, by + 16), ctx.close_path()),
                   lambda: (ctx.move_to(bx, by), ctx.line_to(bx + 30, by - 18), ctx.line_to(bx + 30, by + 16), ctx.close_path())], TEAL, lw=4)
        toon(ctx, [lambda: ellipse(ctx, bx, by, 9, 9)], hexc('1d8f85'), lw=4)
    # arms
    for side, (ax, ay), sg in ((-1, armL, arm_sag[0]), (1, armR, arm_sag[1])):
        sx0, sy0 = 55 * side * 0.98, -150
        noodle(ctx, sx0, sy0, sx0 + ax, sy0 + ay, sg, RED, w=9)
        ctx.arc(sx0 + ax, sy0 + ay, 7, 0, 2 * math.pi); setc(ctx, DARK); ctx.fill()
        ctx.arc(sx0 + ax, sy0 + ay, 4.5, 0, 2 * math.pi); setc(ctx, RED); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- REMY
REMY_BODY = hexc('3b3f47'); REMY_LIGHT = hexc('555a64'); GREYP = hexc('8a8f99')
def remy(ctx, x, y, s, face=1, eyes='normal', armL=(-60, 60), armR=(60, 60), battery=None, t=0.0,
         talk=0.0, rot=0.0, sy=1.0, glow=1.0, pressed=None, screen_icon=None):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * face, s * sy)
    # legs
    for lx in (-42, 18):
        toon(ctx, [lambda lx=lx: rrect(ctx, lx, -60, lx + 26, 0, 10)], hexc('6b6f78'))
        toon(ctx, [lambda lx=lx: ellipse(ctx, lx + 13 + 6, -2, 22, 11)], hexc('2a2d33'))
    # arms (behind body edges)
    for side, (ax, ay) in ((-1, armL), (1, armR)):
        x0 = 80 * side; y0 = -215
        noodle(ctx, x0, y0, x0 + ax, y0 + ay, 15 * side, GREYP, w=12, hand=GREYP, hand_r=15)
    # body
    toon(ctx, [lambda: rrect(ctx, -82, -390, 82, -45, 48)], REMY_BODY)
    ctx.save(); rrect(ctx, -82, -390, 82, -45, 48); ctx.clip()
    ctx.rectangle(-82, -390, 34, 345); setc(ctx, REMY_LIGHT); ctx.fill()
    ctx.restore()
    # power button cap
    toon(ctx, [lambda: (ctx.new_sub_path(), ctx.arc(0, -392, 34, math.pi, 2 * math.pi), ctx.close_path())], hexc('e8443a'))
    ellipse(ctx, -12, -408, 9, 6); setc(ctx, (1, 1, 1, 0.6)); ctx.fill()
    ctx.set_line_width(4); setc(ctx, (1, 1, 1, 0.9)); ctx.arc(0, -400, 11, -math.pi * 0.3, math.pi * 1.3 - math.pi * 0.0 - 0.0); ctx.stroke()
    # screen
    toon(ctx, [lambda: rrect(ctx, -60, -350, 60, -252, 20)], hexc('0f1418'), lw=5)
    ctx.save(); rrect(ctx, -60, -350, 60, -252, 20); ctx.clip()
    cyan = (0.25, 0.94, 1.0)
    if screen_icon == 'pause':
        ctx.set_source_rgba(*cyan, glow)
        rrect(ctx, -30, -330, -8, -272, 6); ctx.fill(); rrect(ctx, 8, -330, 30, -272, 6); ctx.fill()
    if screen_icon is None:
        for ex in (-25, 25):
            ey = -306 + (math.sin(t * 9) * 2 if talk else 0)
            g = cairo.RadialGradient(ex, ey, 2, ex, ey, 36); g.add_color_stop_rgba(0, *cyan, 0.55 * glow); g.add_color_stop_rgba(1, *cyan, 0)
            ctx.set_source(g); ctx.arc(ex, ey, 36, 0, 7); ctx.fill()
            if eyes == 'blink' or glow < 0.2:
                ctx.set_line_width(5); ctx.set_source_rgba(*cyan, max(glow, 0.15)); ctx.move_to(ex - 12, ey); ctx.line_to(ex + 12, ey); ctx.stroke()
            elif eyes == 'squint':
                ctx.set_source_rgba(*cyan, glow); ellipse(ctx, ex, ey + 4, 13, 8); ctx.fill()
                setc(ctx, hexc('0f1418')); ctx.rectangle(ex - 16, ey - 14, 32, 14); ctx.fill()
            elif eyes == 'droopy':
                ctx.set_source_rgba(*cyan, glow); ellipse(ctx, ex, ey + 6, 12, 11); ctx.fill()
                setc(ctx, hexc('0f1418')); ctx.rectangle(ex - 16, ey - 14, 32, 16); ctx.fill()
            else:
                rx, ry = (13, 20) if eyes != 'wide' else (17, 25)
                ctx.set_source_rgba(*cyan, glow); ellipse(ctx, ex, ey, rx, ry); ctx.fill()
                ctx.set_source_rgba(1, 1, 1, 0.8 * glow); ellipse(ctx, ex - 4, ey - 7, 4, 5); ctx.fill()
        if talk:
            ctx.set_line_width(3); ctx.set_source_rgba(*cyan, 0.9)
            for k in range(25):
                xx = -40 + k * 3.4; yy = -268 + math.sin(k * 1.3 + t * 30) * 6 * talk
                (ctx.move_to if k == 0 else ctx.line_to)(xx, yy)
            ctx.stroke()
    if battery is not None:
        bx, by = 22, -345
        ctx.set_line_width(2.5); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.rectangle(bx, by, 30, 14); ctx.stroke(); ctx.rectangle(bx + 30, by + 4, 3, 6); ctx.fill()
        ctx.set_source_rgb(0.95, 0.2, 0.2) if battery <= 1 else ctx.set_source_rgb(0.3, 0.9, 0.4)
        for k in range(battery): ctx.rectangle(bx + 2.5 + k * 7, by + 2.5, 5.5, 9); ctx.fill()
    ctx.restore()
    # buttons
    cols = [hexc('3e8ef7'), hexc('42c26a'), hexc('f5c542')]
    labels = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(22)
    for i in range(12):
        r, c = divmod(i, 3)
        bx, by = -46 + c * 46, -212 + r * 42
        dep = 4 if pressed == labels[i] else 0
        toon(ctx, [lambda bx=bx, by=by, dep=dep: rrect(ctx, bx - 17, by - 14 + dep, bx + 17, by + 14 + dep, 9)], cols[c], lw=3.5)
        te = ctx.text_extents(labels[i]); setc(ctx, DARK)
        ctx.move_to(bx - te.width / 2 - te.x_bearing, by + 8 + dep); ctx.show_text(labels[i])
    ctx.restore()

def remy_button_pos(x, y, s, label='2', face=1):
    labels = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
    r, c = divmod(labels.index(label), 3)
    return x + (-46 + c * 46) * s * face, y + (-212 + r * 42) * s

# ---------------------------------------------------------------- GRIZZLE
LINT = hexc('b8afd0'); LINT_L = hexc('d3cce6'); LINT_D = hexc('9a91b6')
def grizzle(ctx, x, y, s, t=0.0, mouth=0.0, eyes=1.0, arms=0.0, lean=0.0, soft=False, hold=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.translate(0, 0); ctx.rotate(lean * 0.0)
    cy = -560 + lean * 40
    # arms (behind)
    for side in (-1, 1):
        pts = []
        for k in range(9):
            u = k / 8
            ax = side * (300 + 120 * u - arms * 220 * u * u)
            ay = cy - 80 + 520 * u - arms * 520 * u * u + math.sin(t * 2 + k + side) * 6
            if hold:
                ax = side * (300 - 230 * u * u); ay = cy - 40 + 520 * u - 60 * u * u
            pts.append((ax, ay, 70 - 25 * u))
        toon(ctx, [lambda p=p: ellipse(ctx, p[0], p[1], p[2], p[2]) for p in pts], LINT_D)
    # body puffs
    N = 30; paths = []
    for k in range(N):
        a = 2 * math.pi * k / N
        rp = 92 + 18 * math.sin(a * 3 + t * 2.2)
        px = 360 * math.cos(a); py = cy + 500 * math.sin(a)
        paths.append(lambda px=px, py=py, rp=rp: ellipse(ctx, px, py, rp, rp))
    paths.append(lambda: ellipse(ctx, 0, cy, 370, 510))
    toon(ctx, paths, LINT)
    # inner shading
    ctx.save(); ellipse(ctx, 0, cy, 440, 590); ctx.clip()
    rnd = random.Random(7)
    for k in range(26):
        px = rnd.uniform(-330, 330); py = cy + rnd.uniform(-470, 470)
        if (px / 360) ** 2 + ((py - cy) / 500) ** 2 > 0.9: continue
        r = rnd.uniform(45, 85)
        col = LINT_L if py < cy - 80 and px < 120 else LINT_D
        ctx.set_source_rgba(col[0], col[1], col[2], 0.32); ellipse(ctx, px, py + math.sin(t * 2 + k) * 3, r, r); ctx.fill()
    # threads
    ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, col in enumerate(['e0413a', '3e8ef7', '42c26a', 'f5c542', 'e86fb0']):
        rr = random.Random(k * 13)
        x0 = rr.uniform(-260, 220); y0 = cy + rr.uniform(-300, 380)
        setc(ctx, hexc(col)); ctx.move_to(x0, y0)
        ctx.curve_to(x0 + 60, y0 - 50, x0 + 30, y0 + 70, x0 + 110, y0 + 30 + math.sin(t * 3 + k) * 8); ctx.stroke()
    ctx.restore()
    # buttons + bottle cap
    for (bx, by, col) in ((-210, cy + 160, 'e86fb0'), (230, cy + 260, '3e8ef7')):
        toon(ctx, [lambda bx=bx, by=by: ellipse(ctx, bx, by, 30, 30)], hexc(col), lw=4)
        setc(ctx, DARK)
        for dx, dy in ((-8, -8), (8, -8), (-8, 8), (8, 8)): ctx.arc(bx + dx, by + dy, 4, 0, 7); ctx.fill()
    cx_, cy_ = 150, cy - 330
    toon(ctx, [lambda: ellipse(ctx, cx_, cy_, 40, 40)], hexc('d64545'), lw=4)
    ctx.set_line_width(3); setc(ctx, hexc('ffffff', 0.7)); ctx.arc(cx_, cy_, 28, 0, 7); ctx.stroke()
    # eyes
    for ex in (-95, 95):
        ey = cy - 250
        if eyes > 0:
            g = cairo.RadialGradient(ex, ey, 4, ex, ey, 90); g.add_color_stop_rgba(0, 1, 0.72, 0.2, 0.7 * eyes); g.add_color_stop_rgba(1, 1, 0.72, 0.2, 0)
            ctx.set_source(g); ctx.arc(ex, ey, 90, 0, 7); ctx.fill()
            hgt = 44 * eyes
            ellipse(ctx, ex, ey, 44, max(hgt, 2)); setc(ctx, DARK); ctx.fill()
            ellipse(ctx, ex, ey, 37, max(hgt - 7, 1)); setc(ctx, hexc('ffb52e')); ctx.fill()
            ellipse(ctx, ex + (0 if soft else 4), ey + 3, 15 if soft else 12, max(hgt * (0.7 if soft else 0.6), 1)); setc(ctx, hexc('4a2500')); ctx.fill()
            ellipse(ctx, ex - 10, ey - 12, 7, 7); setc(ctx, (1, 1, 1, 0.9)); ctx.fill()
        else:
            ctx.set_line_width(6); setc(ctx, DARK); ctx.move_to(ex - 26, ey); ctx.line_to(ex + 26, ey); ctx.stroke()
        # fluffy brow
        b = -1 if ex < 0 else 1
        tilt = (-14 if not soft else 10)
        toon(ctx, [lambda ex=ex, ey=ey, k=k: ellipse(ctx, ex + k * 34, ey - 62 + (k * b) * tilt * 0.8, 38, 28) for k in (-1, 0, 1)], LINT_L, lw=4)
    # mouth
    mw = 190; mh = 18 + 150 * mouth
    my = cy - 60
    if soft and mouth < 0.08:
        ctx.set_line_width(9); setc(ctx, DARK); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-90, my + 10); ctx.curve_to(-40, my - 20, 40, my - 20, 90, my + 10); ctx.stroke()
        ctx.restore(); return
    ellipse(ctx, 0, my + mh * 0.4, mw, mh); setc(ctx, hexc('3a2140')); ctx.fill_preserve(); ctx.set_line_width(LW * 1.4); setc(ctx, DARK); ctx.stroke()
    if mouth > 0.08:
        ctx.save(); ellipse(ctx, 0, my + mh * 0.4, mw, mh); ctx.clip()
        for k in range(6):
            tx = -150 + k * 60
            rrect(ctx, tx - 24, my + mh * 0.4 - mh - 10, tx + 24, my + mh * 0.4 - mh + 34, 12); setc(ctx, hexc('f6ecd8')); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
        for k in range(5):
            tx = -120 + k * 60
            rrect(ctx, tx - 22, my + mh * 0.4 + mh - 30, tx + 22, my + mh * 0.4 + mh + 10, 12); setc(ctx, hexc('f6ecd8')); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
        ellipse(ctx, 0, my + mh * 0.4 + mh * 0.7, mw * 0.55, mh * 0.35); setc(ctx, hexc('c9566e')); ctx.fill()
        ctx.restore()
    elif soft:
        pass
    ctx.restore()

def dust(ctx, x, y, s, t, n=24, seed=3, spread=500):
    rnd = random.Random(seed)
    for k in range(n):
        px = x + rnd.uniform(-spread, spread) * s + math.sin(t * 0.8 + k) * 20 * s
        py = y + rnd.uniform(-spread * 1.6, 0) * s - ((t * 40 + k * 37) % 200) * s
        ctx.set_source_rgba(1, 1, 1, 0.5); ctx.arc(px, py, rnd.uniform(3, 8) * s, 0, 7); ctx.fill()

# ---------------------------------------------------------------- HAND
def hand(ctx, x, y, s, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    skin = hexc('f2c19b')
    toon(ctx, [lambda: rrect(ctx, 0, -60, 260, 60, 50),
               lambda: rrect(ctx, -130, -22, 40, 22, 22),
               lambda: rrect(ctx, 20, 30, 120, 80, 25),
               lambda: rrect(ctx, 200, -40, 420, 70, 30)], skin)
    ctx.set_line_width(4); setc(ctx, DARK)
    for k in range(3):
        ctx.move_to(40 + k * 50, -58); ctx.curve_to(30 + k * 50, -20, 30 + k * 50, 10, 40 + k * 50, 40); ctx.stroke()
    toon(ctx, [lambda: rrect(ctx, 200, -40, 420, 70, 30)], hexc('4a7fd0'))
    ctx.restore()

# ---------------------------------------------------------------- TEXT
def text_pill(ctx, txt, cx, cy, size=58, fg=(1, 1, 1), bg=hexc('2a1b3d'), font='Archivo Black', scale=1.0, alpha=1.0, pad=(34, 22), outline=None):
    ctx.save(); ctx.translate(cx, cy); scale = max(scale, 0.01); ctx.scale(scale, scale)
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
    te = ctx.text_extents(txt); fe = ctx.font_extents()
    w = te.x_advance + pad[0] * 2; h = size * 1.0 + pad[1] * 2
    if bg is not None:
        rrect(ctx, -w / 2 + 6, -h / 2 + 8, w / 2 + 6, h / 2 + 8, h / 2); ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.fill()
        rrect(ctx, -w / 2, -h / 2, w / 2, h / 2, h / 2); ctx.set_source_rgba(bg[0], bg[1], bg[2], alpha); ctx.fill_preserve()
        ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, alpha); ctx.stroke()
    ctx.move_to(-te.x_advance / 2, size * 0.36)
    ctx.text_path(txt)
    if outline:
        ctx.set_line_width(outline); ctx.set_source_rgba(*DARK, alpha); ctx.stroke_preserve()
    ctx.set_source_rgba(fg[0], fg[1], fg[2], alpha); ctx.fill()
    ctx.restore()

def big_text(ctx, lines, cx, cy, size=96, fg=(1, 1, 1), hi=None, scale=1.0, alpha=1.0, rot=0.0, font='Archivo Black', lh=1.1):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); scale = max(scale, 0.01); ctx.scale(scale, scale)
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
    for i, ln in enumerate(lines):
        te = ctx.text_extents(ln)
        y = (i - (len(lines) - 1) / 2) * size * lh + size * 0.36
        ctx.move_to(-te.x_advance / 2 + 6, y + 8); ctx.text_path(ln); ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.fill()
        ctx.move_to(-te.x_advance / 2, y); ctx.text_path(ln)
        ctx.set_line_width(size * 0.16); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgba(*DARK, alpha); ctx.stroke_preserve()
        col = hi[i] if hi and hi[i] else fg
        ctx.set_source_rgba(col[0], col[1], col[2], alpha); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- QUEEN GLIMMER (ep2)
GEM = hexc('e8489a'); GEM_L = hexc('ff9ad0'); GEM_D = hexc('b02a72'); GOLD = hexc('f2c14e'); GOLD_D = hexc('c8902a')
def _gem_path(ctx):
    ctx.move_to(0, -215)
    ctx.curve_to(40, -175, 112, -140, 112, -78)
    ctx.curve_to(112, -18, 60, 12, 0, 12)
    ctx.curve_to(-60, 12, -112, -18, -112, -78)
    ctx.curve_to(-112, -140, -40, -175, 0, -215); ctx.close_path()

def queen(ctx, x, y, s, t=0.0, eyes='smug', mouth='smile', talk=0.0, armL=(-60, 40), armR=(60, 40), rot=0.0, gleam=0.0, look=(0, 0)):
    """single sparkly drop earring. (x, y) = bottom of the gem."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    # ear-wire hook
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, w in ((DARK, 22), (GOLD, 9)):
        ctx.move_to(0, -262); ctx.curve_to(0, -330, 70, -350, 70, -300); ctx.curve_to(70, -270, 40, -255, 34, -240)
        ctx.set_line_width(w); setc(ctx, col); ctx.stroke()
    # pearl dangle
    noodle(ctx, 0, 8, 0, 40, 0, GOLD, w=5)
    toon(ctx, [lambda: ellipse(ctx, 0, 58, 22, 22)], hexc('f7f2ea'), lw=5)
    ellipse(ctx, -7, 51, 6, 5); setc(ctx, (1, 1, 1)); ctx.fill()
    # arms (gold chain-y noodles)
    for side, (ax, ay) in ((-1, armL), (1, armR)):
        sx0, sy0 = 100 * side, -85
        noodle(ctx, sx0, sy0, sx0 + ax, sy0 + ay, 18 * side, GOLD, w=10, hand=GOLD, hand_r=13)
    # bezel + gem
    toon(ctx, [lambda: ellipse(ctx, 0, -238, 30, 26)], GOLD)
    toon(ctx, [lambda: _gem_path(ctx)], GEM)
    ctx.save(); _gem_path(ctx); ctx.clip()
    # facets
    for (pts, col) in ((((0, -215), (-112, -78), (-40, -70)), GEM_L), (((0, -215), (40, -70), (112, -78)), GEM_D),
                       (((-112, -78), (0, 12), (-40, -70)), GEM_D), (((112, -78), (0, 12), (40, -70)), GEM_L)):
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); ctx.set_source_rgba(col[0], col[1], col[2], 0.55); ctx.fill()
    ctx.set_line_width(3); ctx.set_source_rgba(1, 1, 1, 0.35)
    for (a, b) in (((0, -215), (-40, -70)), ((0, -215), (40, -70)), ((-40, -70), (40, -70)), ((-40, -70), (0, 12)), ((40, -70), (0, 12))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    ellipse(ctx, -55, -140, 16, 30); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
    ctx.restore()
    # crown
    toon(ctx, [lambda: (ctx.move_to(-38, -228), ctx.line_to(-44, -268), ctx.line_to(-20, -248), ctx.line_to(0, -280),
                        ctx.line_to(20, -248), ctx.line_to(44, -268), ctx.line_to(38, -228), ctx.close_path())], GOLD, lw=4.5)
    for cx_, col in ((-44, '42c26a'), (0, '3e8ef7'), (44, '42c26a')):
        ellipse(ctx, cx_, -270 if cx_ else -282, 6, 6); setc(ctx, hexc(col)); ctx.fill()
    # face
    ex1, ex2, ey = -36 + look[0], 36 + look[0], -100 + look[1]
    for i, ex in enumerate((ex1, ex2)):
        if eyes == 'closed':
            ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(ex - 16, ey); ctx.curve_to(ex - 6, ey + 8, ex + 6, ey + 8, ex + 16, ey); ctx.stroke()
        else:
            ry = {'smug': 15, 'wide': 25, 'narrow': 9}.get(eyes, 18)
            ellipse(ctx, ex, ey, 18, ry + 4); setc(ctx, (1, 1, 1)); ctx.fill_preserve(); ctx.set_line_width(4); setc(ctx, DARK); ctx.stroke()
            ellipse(ctx, ex + 3, ey + 2, 9, min(ry, 13)); setc(ctx, hexc('3b1340')); ctx.fill()
            ellipse(ctx, ex, ey - 3, 3.5, 3.5); setc(ctx, (1, 1, 1)); ctx.fill()
            if eyes in ('smug', 'narrow'):  # heavy lids
                ctx.save(); ellipse(ctx, ex, ey, 19, ry + 5); ctx.clip()
                ctx.rectangle(ex - 25, ey - 40, 50, 40 - (ry * 0.15)); setc(ctx, GEM_D); ctx.fill(); ctx.restore()
                ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(ex - 19, ey - ry * 0.15); ctx.line_to(ex + 19, ey - ry * 0.15); ctx.stroke()
        # lashes
        ctx.set_line_width(4); setc(ctx, DARK); sd = -1 if i == 0 else 1
        for k in range(3):
            bx = ex + sd * (8 + k * 6); by = ey - 18 + k * 3
            ctx.move_to(bx, by); ctx.line_to(bx + sd * 10, by - 10); ctx.stroke()
        # brow
        ctx.set_line_width(5); ctx.move_to(ex - 16, ey - 34 - (6 * sd if eyes != 'wide' else 0)); ctx.line_to(ex + 16, ey - 34 + (6 * sd if eyes != 'wide' else -4)); ctx.stroke()
    mx, my = 0, -48
    if talk > 0 or mouth == 'open':
        rx, ry = 20, 6 + 14 * (talk if talk else 0.8)
        ellipse(ctx, mx, my, rx, ry); setc(ctx, hexc('5a1a2a')); ctx.fill_preserve(); ctx.set_line_width(4.5); setc(ctx, DARK); ctx.stroke()
    elif mouth == 'smirk':
        ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(mx - 20, my); ctx.curve_to(mx - 5, my + 6, mx + 10, my + 4, mx + 24, my - 10); ctx.stroke()
    else:
        ctx.set_line_width(5); setc(ctx, DARK); ctx.move_to(mx - 20, my - 3); ctx.curve_to(mx - 8, my + 10, mx + 8, my + 10, mx + 20, my - 3); ctx.stroke()
    # blush
    for ex in (ex1 - 12, ex2 + 12):
        ellipse(ctx, ex, -62, 14, 8); ctx.set_source_rgba(1, 0.75, 0.85, 0.6); ctx.fill()
    # gleam star
    if gleam > 0:
        gx, gy, r = 60, -165, 60 * gleam
        ctx.move_to(gx, gy - r); ctx.line_to(gx + r * 0.18, gy - r * 0.18); ctx.line_to(gx + r, gy); ctx.line_to(gx + r * 0.18, gy + r * 0.18)
        ctx.line_to(gx, gy + r); ctx.line_to(gx - r * 0.18, gy + r * 0.18); ctx.line_to(gx - r, gy); ctx.line_to(gx - r * 0.18, gy - r * 0.18); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.95); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- SEQUIN GUARD (ep2)
SILVER = hexc('cfd8e3'); SILVER_D = hexc('9aa6b5')
def guard(ctx, x, y, s, t=0.0, face=1, legs=0.0, rot=0.0, eyes='angry', mouth='grr', spear=True, look=(0, 0)):
    """round silver sequin soldier with a thimble helmet and toothpick spear. (x, y) = feet."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * face, s)
    # legs
    for side in (-1, 1):
        kx = side * 26 + legs * side * 30
        noodle(ctx, side * 22, -60, kx, 0, 8 * side, SILVER_D, w=10)
        toon(ctx, [lambda kx=kx: ellipse(ctx, kx + 8, 0, 20, 10)], hexc('2a2d33'), lw=4)
    # spear (behind body, right hand)
    if spear:
        ctx.save(); ctx.translate(85, -110); ctx.rotate(-0.5)
        toon(ctx, [lambda: rrect(ctx, -5, -150, 5, 120, 4)], hexc('e9c99a'), lw=4)
        toon(ctx, [lambda: (ctx.move_to(-5, -150), ctx.line_to(0, -178), ctx.line_to(5, -150), ctx.close_path())], hexc('e9c99a'), lw=4)
        toon(ctx, [lambda: (ctx.move_to(5, -140), ctx.line_to(48, -126), ctx.line_to(5, -110), ctx.close_path())], hexc('ff6fb5'), lw=4)
        ctx.restore()
    # arms
    noodle(ctx, -62, -110, -90, -70, -10, SILVER_D, w=9, hand=SILVER, hand_r=11)
    noodle(ctx, 62, -110, 85, -110, 10, SILVER_D, w=9, hand=SILVER, hand_r=11)
    # sequin body
    toon(ctx, [lambda: ellipse(ctx, 0, -120, 72, 72)], SILVER)
    ctx.set_line_width(5); ctx.set_source_rgba(1, 1, 1, 0.7); ctx.arc(0, -120, 58, 3.6, 4.6); ctx.stroke()
    ctx.set_line_width(3); setc(ctx, SILVER_D); ctx.arc(0, -120, 50, 0, 7); ctx.stroke()
    ellipse(ctx, 0, -78, 7, 6); setc(ctx, DARK); ctx.fill()  # sequin hole
    # thimble helmet
    toon(ctx, [lambda: (ctx.move_to(-56, -168), ctx.line_to(-46, -228), ctx.curve_to(-40, -250, 40, -250, 46, -228), ctx.line_to(56, -168), ctx.close_path())], GOLD, lw=5)
    toon(ctx, [lambda: rrect(ctx, -62, -176, 62, -160, 8)], GOLD_D, lw=4)
    setc(ctx, GOLD_D)
    for (dx, dy) in ((-24, -190), (0, -192), (24, -190), (-12, -212), (12, -212), (0, -232)):
        ctx.arc(dx, dy, 4, 0, 7); ctx.fill()
    # face
    for i, ex in enumerate((-22 + look[0], 22 + look[0])):
        ey = -128 + look[1]
        if eyes == 'wide':
            ellipse(ctx, ex, ey, 14, 17); setc(ctx, (1, 1, 1)); ctx.fill_preserve(); ctx.set_line_width(3.5); setc(ctx, DARK); ctx.stroke()
            ellipse(ctx, ex + 2, ey + 2, 6, 8); setc(ctx, DARK); ctx.fill()
        else:
            ellipse(ctx, ex, ey, 9, 12); setc(ctx, DARK); ctx.fill()
            ellipse(ctx, ex - 3, ey - 4, 3, 3); setc(ctx, (1, 1, 1)); ctx.fill()
            sd = -1 if i == 0 else 1
            ctx.set_line_width(6); setc(ctx, DARK); ctx.move_to(ex - 14, ey - (28 if i == 0 else 19)); ctx.line_to(ex + 14, ey - (19 if i == 0 else 28)); ctx.stroke()
    ctx.set_line_width(5); setc(ctx, DARK)
    if mouth == 'grr':
        ctx.move_to(-18, -92); [ctx.line_to(-18 + k * 6, -92 + (4 if k % 2 else -4)) for k in range(1, 7)]; ctx.stroke()
    else:
        ellipse(ctx, 0, -92, 9, 9); ctx.fill()
    ctx.restore()

def pause_bars(ctx, cx, cy, s, alpha=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    for x0 in (-60, 15):
        rrect(ctx, x0 + 6, -70 + 8, x0 + 51, 78, 12); ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.fill()
        rrect(ctx, x0, -70, x0 + 45, 70, 12); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill_preserve()
        ctx.set_line_width(10); ctx.set_source_rgba(*DARK, alpha); ctx.stroke()
    ctx.restore()
