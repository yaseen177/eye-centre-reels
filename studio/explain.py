"""Animated "how it works" scenes (mixed into engine.Video). Best with the "clinic" style; drawn in code, no photos.

  lens  {"mode": "hook" | "molecules" | "indoors" | "car",
         "title": "DID YOU KNOW?",                  # heading at the top (optional)
         "lines": ["How do these go dark in the sun?"],   # captions under the picture, shown one after another
         "label": "sped up",                        # optional small tag on the picture (e.g. "sped up", "inside the lens")
         "source": "ABDO"}                          # optional source line
    hook      glasses in the middle; the sun slides in, UV rays reach the lenses and they darken
    molecules zoom into the lens: UV rays hit tiny molecules, part of each one swings round and darkens
    indoors   the sun goes, a house appears, the molecules swing back and the lens clears
    car       a windscreen sits between the sun and the glasses: the UV rays stop at the glass, lenses only tint a little
Photochromic facts are in studio/edu_topics.md (topic "photochromic"). The animation is sped up: real lenses take
around half a minute to darken and a few minutes to clear, so keep a "sped up" label on the hook.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

UV = (128, 72, 220)
SUN = (255, 190, 40)
TINT = (58, 52, 48)
MOL_PALE = (176, 190, 196)
MOL_DARK = (92, 40, 128)
SKY = (214, 236, 250)
CX, CY = W // 2, 1010          # centre of the picture


def _wrap(txt, fnt, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if fnt.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def _ss(size, S=3):
    return Image.new('RGBA', (size[0] * S, size[1] * S), (0, 0, 0, 0)), S


def glasses(width=860):
    """front view of a pair of glasses: returns (frame RGBA, lens mask L, (w, h))"""
    lw, lh, gap = int(width * .41), int(width * .31), int(width * .1)
    w, h = width + 60, lh + 80
    im, S = _ss((w, h)); d = ImageDraw.Draw(im)
    mk = Image.new('L', (w * S, h * S), 0); dm = ImageDraw.Draw(mk)
    x0 = (w - (2 * lw + gap)) // 2; y0 = 40; r = int(lh * .42)
    boxes = [(x0, y0, x0 + lw, y0 + lh), (x0 + lw + gap, y0, x0 + 2 * lw + gap, y0 + lh)]
    for b in boxes:
        bb = [v * S for v in b]
        dm.rounded_rectangle(bb, r * S, fill=255)
        d.rounded_rectangle(bb, r * S, outline=INK + (255,), width=20 * S)
    # bridge + temple stubs
    bx0, bx1 = (x0 + lw) * S, (x0 + lw + gap) * S; by = (y0 + lh * .3) * S
    d.arc([bx0 - 6 * S, by - 18 * S, bx1 + 6 * S, by + 50 * S], 200, 340, fill=INK + (255,), width=16 * S)
    for xa, xb in [(x0, x0 - 28), (x0 + 2 * lw + gap, x0 + 2 * lw + gap + 28)]:
        d.line([(xa * S, (y0 + 30) * S), (xb * S, (y0 + 14) * S)], fill=INK + (255,), width=18 * S)
    im = im.resize((w, h), Image.LANCZOS); mk = mk.resize((w, h), Image.LANCZOS)
    return im, mk


def sun_img(R=120, t=0.0):
    D = int(R * 4.4); im, S = _ss((D, D), 2); d = ImageDraw.Draw(im); c = D * S / 2
    for k in range(12):
        a = k * math.pi / 6 + t * .6; r0, r1 = R * 1.18 * S, R * 1.5 * S
        d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + r1 * math.cos(a), c + r1 * math.sin(a))], fill=SUN + (255,), width=14 * S)
    d.ellipse([c - R * S, c - R * S, c + R * S, c + R * S], fill=SUN + (255,))
    im = im.resize((D, D), Image.LANCZOS)
    glow = Image.new('RGBA', (D, D), (0, 0, 0, 0)); dg = ImageDraw.Draw(glow)
    dg.ellipse([D / 2 - R * 1.45, D / 2 - R * 1.45, D / 2 + R * 1.45, D / 2 + R * 1.45], fill=SUN + (90,))
    glow = glow.filter(ImageFilter.GaussianBlur(22)); glow.alpha_composite(im)
    return glow


def house_img(D=200, col=INK):
    im, S = _ss((D, D)); d = ImageDraw.Draw(im); P = lambda x, y: (x * D * S, y * D * S); w = int(9 * S)
    d.line([P(.12, .5), P(.5, .16), P(.88, .5)], fill=col + (255,), width=w, joint='curve')
    d.rectangle([P(.24, .47), P(.76, .86)], outline=col + (255,), width=w)
    d.rectangle([P(.43, .62), P(.57, .86)], outline=col + (255,), width=w)
    return im.resize((D, D), Image.LANCZOS)


def wavy(d, p0, p1, t, col, alpha, amp=16, wl=70, width=7, reach=1.0, head=True):
    """a UV ray: a sine wave from p0 towards p1 that crawls forward; reach 0..1 = how far it has got"""
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0)
    if L < 1 or reach <= 0: return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    n = max(2, int(L * reach / 6)); pts = []
    for k in range(n + 1):
        s = L * reach * k / n; o = amp * math.sin((s / wl - t * 3.2) * 2 * math.pi)
        pts.append((x0 + ux * s + nx * o, y0 + uy * s + ny * o))
    d.line(pts, fill=col + (int(255 * alpha),), width=width, joint='curve')
    if head and reach > .2:
        hx, hy = x0 + ux * L * reach, y0 + uy * L * reach; s = 22
        d.polygon([(hx + ux * s, hy + uy * s), (hx - ux * s * .6 + nx * s * .8, hy - uy * s * .6 + ny * s * .8),
                   (hx - ux * s * .6 - nx * s * .8, hy - uy * s * .6 - ny * s * .8)], fill=col + (int(255 * alpha),))


def hexagon(d, cx, cy, r, fillc, outc, w, rot=0.0):
    pts = [(cx + r * math.cos(rot + k * math.pi / 3), cy + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    d.polygon(pts, fill=fillc, outline=outc, width=w)


class ExplainScenes:
    # ---------------------------------------------------------------- helpers
    def _ex_text(self, c, i, sc, lt, dur, bgcol, y0=1480):
        lines = sc.get('lines') or []
        if not lines: return
        n = len(lines); per = dur / n; k = min(n - 1, int(lt / per)); u = lt - k * per
        col = self.st['fg'] if bgcol is None else self.fg_on(bgcol)
        def blk(txt):
            f = font('dm', 62, 'Bold'); ls = _wrap(txt, f, 920)
            if len(ls) > 2: f = font('dm', 52, 'Bold'); ls = _wrap(txt, f, 940)
            ms = [text_mask(l, f) for l in ls]; step = int(f.size * 1.25)
            im = Image.new('RGBA', (max(m.width for m in ms) + 80, step * len(ms) + 50), (0, 0, 0, 0))
            bg = round_rect(im.size, 34, (255, 255, 255)); im.alpha_composite(bg)
            for j, m in enumerate(ms): im.alpha_composite(fill(m, INK), ((im.width - m.width) // 2, 25 + j * step + (step - m.height) // 2))
            return im
        im = self.txt(('exl', i, k), lambda: blk(lines[k]))
        p = ease_out(prog(u, 0, .28))
        place(c, im, W / 2, y0 + 50 * (1 - p), scale=lerp(.92, 1, p), alpha=p)

    def _ex_title(self, c, i, sc, lt, bgcol):
        if sc.get('title'): self._edu_head(c, i, 'ext', sc['title'], bgcol, 400, 140, lt)

    def _ex_label(self, c, i, txt, x, y, lt, t0=.2):
        def mk():
            m = text_mask(txt.upper(), font('dm', 34, 'Bold'), track=3)
            im = round_rect((m.width + 56, m.height + 30), (m.height + 30) // 2, TEAL)
            im.alpha_composite(fill(m, (255, 255, 255)), (28, 15)); return im
        place(c, self.txt(('exlab', i, txt), mk), x, y, alpha=self.enter(lt, t0, .3))

    def _glasses(self):
        if 'ex_gl' not in self.cache:
            fr, mk = glasses(860)
            glare = Image.new('L', mk.size, 0); dg = ImageDraw.Draw(glare)
            for x in (mk.width * .2, mk.width * .64):
                dg.polygon([(x, mk.height * .2), (x + 60, mk.height * .2), (x - 30, mk.height * .8), (x - 90, mk.height * .8)], fill=90)
            glare = Image.fromarray(np.minimum(np.asarray(glare), np.asarray(mk)).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(6))
            self.cache['ex_gl'] = (fr, mk, glare)
        return self.cache['ex_gl']

    def _draw_glasses(self, c, cx, cy, tint, scale=1.0):
        fr, mk, glare = self._glasses()
        lay = Image.new('RGBA', fr.size, (0, 0, 0, 0))
        base = Image.new('RGBA', fr.size, (235, 244, 247, 255)); base.putalpha(mk.point(lambda v: int(v * .55)))
        lay.alpha_composite(base)
        if tint > 0:
            t = Image.new('RGBA', fr.size, TINT + (255,)); t.putalpha(mk.point(lambda v, a=tint: int(v * a))); lay.alpha_composite(t)
        g = Image.new('RGBA', fr.size, (255, 255, 255, 255)); g.putalpha(glare); lay.alpha_composite(g)
        lay.alpha_composite(fr)
        place(c, lay, cx, cy, scale=scale)
        w, h = fr.size
        return [(cx - w * .24 * scale, cy), (cx + w * .24 * scale, cy)]      # lens centres

    def _molecules(self, i):
        key = ('ex_mol', i)
        if key not in self.cache:
            rnd = random.Random(7 + i); pts = []
            for gy in range(-3, 4):
                for gx in range(-3, 4):
                    x = gx * 150 + (75 if gy % 2 else 0) + rnd.uniform(-18, 18); y = gy * 128 + rnd.uniform(-14, 14)
                    if math.hypot(x, y) < 300: pts.append((x, y, rnd.uniform(0, 6.28), rnd.uniform(0, .5)))
            self.cache[key] = pts
        return self.cache[key]

    def _zoom_circle(self, c, i, lt, open_amt, darken, R=360, rays=None):
        """the magnified lens: molecules whose arm swings out (open_amt per molecule via a function of the molecule)"""
        D = 2 * R + 40; S = 2
        im = Image.new('RGBA', (D * S, D * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bgc = tuple(int(lerp(a, b, darken)) for a, b in zip((236, 246, 249), (150, 140, 138)))
        d.ellipse([20 * S, 20 * S, (D - 20) * S, (D - 20) * S], fill=bgc + (255,))
        cx = cy = D * S / 2
        for (x, y, ph, dl) in self._molecules(i):
            o = clamp(open_amt(x, y, dl))
            col = tuple(int(lerp(a, b, o)) for a, b in zip(MOL_PALE, MOL_DARK))
            wob = math.sin(lt * 3 + ph) * 4
            ax, ay = cx + x * S, cy + (y + wob) * S
            ang = ph * .2 + lerp(math.pi * .92, 0, o)                      # the arm swings round
            r1, r2 = 30 * S, lerp(22, 30, o) * S; bond = lerp(30, 64, o) * S
            bx, by = ax + math.cos(ang) * bond, ay + math.sin(ang) * bond
            d.line([(ax, ay), (bx, by)], fill=col + (255,), width=int(9 * S))
            hexagon(d, ax, ay, r1, col + (255,), (255, 255, 255, 200), int(3 * S), ph)
            hexagon(d, bx, by, r2, col + (255,), (255, 255, 255, 200), int(3 * S), ph + ang)
        if rays: rays(d, S, D)
        # circular mask + rim
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([20 * S, 20 * S, (D - 20) * S, (D - 20) * S], fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')), np.asarray(m)), 'L'))
        d = ImageDraw.Draw(im); d.ellipse([20 * S, 20 * S, (D - 20) * S, (D - 20) * S], outline=INK + (255,), width=16 * S)
        im = im.resize((D, D), Image.LANCZOS)
        sh = Image.new('RGBA', (D + 60, D + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([40, 50, D + 20, D + 30], fill=(0, 0, 0, 70))
        sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(im, (30, 30))
        return sh

    # ---------------------------------------------------------------- the scene
    def s_lens(self, i, sc, lt, dur):
        c, bgcol = self._plain_bg(i, lt)
        mode = sc.get('mode', 'hook')
        if mode == 'hook': self._sky(c, .9 * ease_out(prog(lt, 0, .55)))
        elif mode == 'car': self._sky(c, .9)
        self.top_logo(c, bgcol)
        getattr(self, '_lens_' + mode)(c, i, sc, lt, dur, bgcol)
        self._ex_title(c, i, sc, lt, bgcol)
        self._ex_text(c, i, sc, lt, dur, bgcol, 1545 if mode == 'car' else 1480)
        if sc.get('source'): self._source(c, i, sc, bgcol, lt, .6, y=1700)
        return c

    def _sky(self, c, a):
        if a <= 0: return
        yy = np.linspace(0, 1, H)[:, None]
        if 'ex_sky' not in self.cache:
            arr = np.zeros((H, W, 4), np.uint8)
            top, bot = np.array((150, 205, 245)), np.array((236, 246, 252))
            arr[:, :, :3] = (top * (1 - yy) + bot * yy)[:, None, :].reshape(H, 1, 3).astype(np.uint8)
            arr[:, :, 3] = 255; self.cache['ex_sky'] = Image.fromarray(arr, 'RGBA')
        c.alpha_composite(with_alpha(self.cache['ex_sky'], a))

    def _lens_hook(self, c, i, sc, lt, dur, bgcol):
        ps = ease_out(prog(lt, 0, .55))
        sx, sy = lerp(W + 180, 850, ps), lerp(520, 700, ps)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        tint = .85 * ease_inout(prog(lt, .45, max(.6, dur * .55)))
        gy = CY + 90
        lens = [(CX - 200, gy), (CX + 200, gy)]
        for k, (lx, ly) in enumerate(lens):
            for j in (-1, 1):
                reach = ease_out(prog(lt, .25 + .08 * k + .05 * (j + 1), .45))
                wavy(d, (sx - 40 + 30 * j, sy + 60), (lx + 40 * j, ly - 40), lt + k * .3 + j * .2, UV, .9, reach=reach)
        place(c, sun_img(110, lt), sx, sy)
        self._draw_glasses(c, CX, gy, tint)
        c.alpha_composite(lay)
        if sc.get('label'): self._ex_label(c, i, sc['label'], CX, gy + 250, lt, .5)

    def _lens_molecules(self, c, i, sc, lt, dur, bgcol):
        t_hit = .35
        def open_amt(x, y, dl):
            t0 = t_hit + (y + 320) / 640 * .8 + dl * .6
            return ease_back(prog(lt, t0, .45), 1.4)
        mols = self._molecules(i); avg = sum(clamp(open_amt(x, y, dl)) for x, y, ph, dl in mols) / len(mols)
        def rays(d, S, D):
            for k, x in enumerate((-220, -70, 80, 230)):
                reach = ease_out(prog(lt, .05 + .07 * k, .7))
                wavy(d, ((D / 2 + x) * S, 0), ((D / 2 + x - 40) * S, D * .9 * S), lt + k * .25, UV, .85,
                     amp=14 * S, wl=70 * S, width=8 * S, reach=reach, head=True)
        circ = self._zoom_circle(c, i, lt, open_amt, .35 * avg, rays=rays)
        pz = ease_back(prog(lt, 0, .4), 1.3)
        place(c, circ, CX, CY, scale=lerp(.4, 1, pz), alpha=clamp(pz * 2))
        self._ex_label(c, i, sc.get('label', 'inside the lens'), CX, CY - 400, lt, .3)
        self._ex_label(c, i, 'UV', CX - 330, CY - 290, lt, .4)

    def _lens_indoors(self, c, i, sc, lt, dur, bgcol):
        def open_amt(x, y, dl):
            t0 = .35 + dl * .8 + (x + 320) / 640 * .5
            return 1 - ease_inout(prog(lt, t0, .55))
        mols = self._molecules(i); avg = sum(clamp(open_amt(x, y, dl)) for x, y, ph, dl in mols) / len(mols)
        circ = self._zoom_circle(c, i, lt, open_amt, .35 * avg)
        place(c, circ, CX, CY)
        ph = ease_back(prog(lt, .1, .4))
        place(c, house_img(190, TEAL), CX + 330, CY - 330, scale=ph, alpha=clamp(ph * 2))
        self._ex_label(c, i, sc.get('label', 'indoors'), CX, CY - 400, lt, .1)

    def _lens_car(self, c, i, sc, lt, dur, bgcol):
        sx, sy = 850, 650
        place(c, sun_img(100, lt), sx, sy)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        # windscreen: a tinted trapezoid band across the picture
        pw = ease_out(prog(lt, 0, .4)); wy = CY + 50
        poly = [(90, wy - 70), (W - 90, wy - 150), (W - 60, wy + 10), (60, wy + 90)]
        poly = [(x, y - (1 - pw) * 900) for x, y in poly]
        d.polygon(poly, fill=(170, 215, 235, 150), outline=(80, 120, 140, 255))
        d.line([poly[0], poly[1]], fill=(60, 70, 80, 255), width=14); d.line([poly[3], poly[2]], fill=(60, 70, 80, 255), width=14)
        gy = CY + 310
        tint = .15 * ease_inout(prog(lt, .9, 1.0))
        stops = []
        for k, tx in enumerate((300, 480, 660, 820)):
            reach = ease_out(prog(lt, .35 + .1 * k, .5))
            # ray stops on the windscreen (interpolate its y at x)
            t = (tx - 90) / (W - 180); y_ws = lerp(wy - 70, wy - 150, t)
            wavy(d, (sx - 60, sy + 80), (tx, y_ws), lt + k * .3, UV, .9, reach=reach, head=False)
            if reach >= .99: stops.append((tx, y_ws))
        for (x, y) in stops:                                                 # little "blocked" flash
            fl = .5 + .5 * math.sin(lt * 9 + x)
            d.ellipse([x - 16 - 6 * fl, y - 16 - 6 * fl, x + 16 + 6 * fl, y + 16 + 6 * fl], fill=(255, 255, 255, int(160 + 60 * fl)), outline=UV + (255,), width=5)
        c.alpha_composite(lay)
        self._draw_glasses(c, CX, gy, tint, scale=.66)
        self._ex_label(c, i, sc.get('label', 'windscreen'), 240, wy - 150, lt, .5)

    # ---------------------------------------------------------------- sounds
    def explain_audio(self, tr, sfx, tone):
        for i, (a, e, sc) in enumerate(self.scenes):
            if sc['type'] != 'lens': continue
            m = sc.get('mode', 'hook'); dur = e - a
            if m == 'hook':
                tr.add(sfx.whoosh(.3, .3), a); tr.add(sfx.riser(min(1.4, dur * .55), .22), a + .45); tr.add(sfx.bell(tone(4), .16, 1.0), a + .45 + min(1.4, dur * .55))
            elif m == 'molecules':
                tr.add(sfx.whoosh(.25, .3), a)
                for j in range(6): tr.add(sfx.blip(900 + 110 * j, .1), a + .4 + j * .18)
            elif m == 'indoors':
                tr.add(sfx.whoosh(.2, .2), a + .1)
                for j in range(5): tr.add(sfx.blip(1500 - 110 * j, .08), a + .45 + j * .2)
            elif m == 'car':
                tr.add(sfx.whoosh(.25, .3), a)
                for j in range(4): tr.add(sfx.click(.35), a + .85 + .1 * j)
