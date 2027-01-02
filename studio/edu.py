"""Patient-education scenes for the engine (mixed into engine.Video). Use with the "clinic" style (or any style).

  mythfact {"label": "MYTH OR FACT?", "claim": "Reading in dim light damages your eyes",
            "verdict": "MYTH" | "FACT" | "HALF TRUE", "fact": "It can make your eyes tired, but it does no lasting harm.",
            "source": "College of Optometrists"}
           claim card -> verdict stamp slams on -> the explanation slides in. Give it 3-3.5 s.
  quiz     {"question": "To drive, you must read a number plate from...", "options": ["10 metres", "20 metres", "50 metres"],
            "answer": 1, "note": "That's the legal minimum - GOV.UK", "source": "GOV.UK"}
           options pop in, a timer bar runs, then the right answer turns green. Give it 3-3.5 s.
  steps    {"title": "THE 20-20-20 RULE", "steps": [{"big": "20", "text": "Every 20 minutes of screen time"}, ...],
            "source": "College of Optometrists"}
           up to 3 rows; numeric "big" values count up. ~1 s per row.
  decode   {"title": "YOUR PRESCRIPTION, DECODED", "label": "Example", "boxes": [{"code": "SPH", "value": "-1.25",
            "meaning": "The main lens power for short or long sight"}, ...], "source": ""}
           a card of boxes (prescription / frame size); each box lights up in turn with its meaning. ~0.9 s per box.
  timeline {"title": "THE NHS SAYS", "big": "EVERY 2 YEARS", "nodes": ["NOW", "+2 YEARS", "+4 YEARS"],
            "lines": ["main caption", "second caption"], "source": "NHS"}
           animated: a line draws across a timeline, an eye pops up at each node, captions follow. Give it 3.5-4 s.
  eyeexam  {"mode": "look" | "checks", ...} animated: an eye is examined outside then inside (look), or 2x2 animated
            tiles (checks: focus / together / depth / colours). See s_eyeexam. look 4-4.5 s, checks 3-3.5 s.
  battery  {"text": "POV: ...", "label": "EYE BATTERY", "from": 100, "to": 3, "warn": "LOW BATTERY"} animated hook: an
            "eye battery" drains while a cartoon eye gets sleepy (shows a myth as a joke; bust it in the next scene). 2-2.5 s.
Every scene takes an optional "source" (small line at the bottom: where the fact comes from).
Wording rules for education videos are in STUDIO.md (section 7) and studio/edu_topics.md.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from lib import *

RED2 = (214, 32, 44)
GREEN = (22, 150, 88)
AMBER = (214, 140, 20)
TEAL_D = (16, 122, 98)


def _wrap(txt, fnt, maxw):
    words, lines, cur = txt.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if fnt.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def text_block(txt, size, col, maxw, weight='Medium', lh=1.25, align='center', max_lines=5):
    """multi-line text image (shrinks the font until it fits max_lines)"""
    while True:
        f = font('dm', size, weight); lines = _wrap(txt, f, maxw)
        if len(lines) <= max_lines or size <= 30: break
        size -= 4
    ms = [text_mask(l, f) for l in lines]; step = int(size * lh)
    wmax = max(m.width for m in ms); im = Image.new('RGBA', (wmax, step * len(ms) + 10), (0, 0, 0, 0))
    for j, m in enumerate(ms):
        x = (wmax - m.width) // 2 if align == 'center' else 0
        im.alpha_composite(fill(m, col), (x, j * step + (step - m.height) // 2))
    return im


def verdict_col(v):
    v = v.upper()
    return RED2 if 'MYTH' in v or 'FALSE' in v or 'FICTION' in v else (GREEN if v in ('FACT', 'TRUE') else AMBER)


class EduScenes:
    # helpers
    def _edu_head(self, c, i, key, txt, bgcol, y=400, maxh=150, lt=0.0):
        if len(txt) > 24:                                  # long titles wrap onto 2-3 lines instead of shrinking
            def blk():
                f = self.st['head'] if self.st['bg'] in ('cream', 'clinic') else 'Anton'
                fn = font('dm', 86, 'Bold') if f == 'dm' else font(f, 96)
                lines = _wrap(txt, fn, 940); ms = [text_mask(l, fn, track=2) for l in lines]; gap = 12
                hh = sum(m.height for m in ms) + gap * (len(ms) - 1); out = Image.new('L', (max(m.width for m in ms), hh), 0); yy = 0
                for m in ms: out.paste(m, ((out.width - m.width) // 2, yy)); yy += m.height + gap
                return out
            m = self.txt((key, i, 'blk'), blk)
            place(c, self.head_fill(m, bgcol, accent=True), W / 2, y + m.height / 2 - 60, alpha=self.enter(lt, 0, .3))
            return
        m = self.txt((key, i), lambda: self._fit_head(txt, 940, maxh))
        place(c, self.head_fill(m, bgcol, accent=True), W / 2, y, alpha=self.enter(lt, 0, .3))

    def _fit_head(self, txt, maxw, maxh):
        from engine import fit
        f = self.st['head'] if self.st['bg'] in ('cream', 'clinic') else 'Anton'
        return fit(txt, f, maxw, maxh, size=150)

    def _txtcol(self, bgcol):
        return self.st['fg'] if bgcol is None else self.fg_on(bgcol)

    def _source(self, c, i, sc, bgcol, lt, t0=.8, y=1560):
        if not sc.get('source'): return
        m = self.txt(('src', i), lambda: text_block('Source: ' + sc['source'], 34, self.st['muted'] if bgcol is None else self.fg_on(bgcol), 900, 'Regular', max_lines=1))
        place(c, m, W / 2, y, alpha=.85 * self.enter(lt, t0, .4))

    def _plain_bg(self, i, lt):
        c, bgcol = self.bg(i, lt)
        if self.st['bg'] == 'punch': c = Image.new('RGBA', (W, H), (255, 255, 255, 255)); bgcol = (255, 255, 255)
        return c, bgcol

    def _vstamp(self, text, col):
        key = ('vstamp', text)
        if key in self.cache: return self.cache[key]
        from engine import fit
        m = fit(text, 'Anton', 560, 200, size=220); w, h = m.width + 100, m.height + 70
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, w - 5, h - 5), 28, fill=(255, 255, 255, 235), outline=col + (255,), width=14)
        im.alpha_composite(fill(m, col), ((w - m.width) // 2, (h - m.height) // 2))
        self.cache[key] = im; return im

    # ---------------------------------------------------------------- myth / fact
    def s_mythfact(self, i, sc, lt, dur):
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        self._edu_head(c, i, 'mfl', sc.get('label', 'MYTH OR FACT?'), bgcol, 390, 130, lt)
        col = verdict_col(sc.get('verdict', 'MYTH'))
        ROOM = 170
        def card():
            tb = text_block('“' + sc['claim'] + '”', 66, INK, 780, 'Bold', 1.2, max_lines=4)
            # ROOM px at the bottom of the card are kept free for the verdict stamp so it never covers the claim
            cd = round_rect((940, max(400, tb.height + 160) + ROOM), 36, (255, 255, 255), shadow=26); p = (cd.width - 920) // 2
            cd.alpha_composite(tb, (p + (940 - tb.width) // 2, p + (cd.height - ROOM - 2 * p - tb.height) // 2)); return cd
        cd = self.txt(('mfc', i), card)
        t_hit = min(1.2, dur * .38); pin = ease_out(prog(lt, .05, .3))
        shake = 16 * math.exp(-(lt - t_hit) * 14) if lt > t_hit else 0
        cy = 800
        place(c, cd, W / 2 + math.sin(lt * 80) * shake, cy + (1 - pin) * 160, alpha=pin)
        if lt > t_hit and 'MYTH' in sc.get('verdict', 'MYTH').upper():          # strike-through
            ps = ease_out(prog(lt, t_hit, .18)); d = ImageDraw.Draw(c)
            x0 = W / 2 - 360; x1 = x0 + 720 * ps; yy = cy - ROOM / 2
            d.line([(x0, yy + 30), (x1, yy - 30 * (2 * ps - 1))], fill=col + (170,), width=10)
        ps = prog(lt, t_hit, .14)
        if ps > 0:
            vs = self._vstamp(sc.get('verdict', 'MYTH').upper(), col); bw = vs.width * .988 + vs.height * .156   # rotated width
            place(c, vs, min(W / 2 + 220, W - 50 - bw / 2), cy + cd.height / 2 - 30, scale=lerp(2.3, 1, ease_in(ps)), rot=-9, alpha=clamp(ps * 3))
        if sc.get('fact'):
            pf = self.enter(lt, t_hit + .45, .4)
            if pf > 0:
                fb = self.txt(('mff', i), lambda: text_block(sc['fact'], 54, self._txtcol(bgcol), 900, 'Medium', 1.28, max_lines=5))
                place(c, fb, W / 2, cy + cd.height / 2 + 150 + fb.height / 2 + 30 * (1 - pf), alpha=pf)
        fbh = self.txt(('mff', i), lambda: text_block(sc['fact'], 54, self._txtcol(bgcol), 900, 'Medium', 1.28, max_lines=5)).height if sc.get('fact') else 0
        self._source(c, i, sc, bgcol, lt, t_hit + .6, y=max(1560, min(1700, cy + cd.height / 2 + 150 + fbh + 60)))
        return c

    # ---------------------------------------------------------------- quiz
    def s_quiz(self, i, sc, lt, dur):
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        q = self.txt(('qq', i), lambda: text_block(sc['question'], 70, self._txtcol(bgcol), 920, 'Bold', 1.18, max_lines=3))
        place(c, q, W / 2, 330 + q.height / 2, alpha=self.enter(lt, 0, .3))
        opts = sc['options'][:4]; ans = int(sc.get('answer', 0)); t_rev = max(1.4, dur * .55)
        y0 = 330 + q.height + 150
        for j, o in enumerate(opts):
            p = ease_back(prog(lt, .25 + j * .15, .25))
            if p <= 0: continue
            right = j == ans; revealed = lt >= t_rev
            bgc = (GREEN if right else (235, 235, 235)) if revealed else (255, 255, 255)
            key = ('qo', i, j, revealed)
            def pill(o=o, j=j, right=right, revealed=revealed, bgc=bgc):
                im = round_rect((860, 140), 70, bgc, shadow=14); pd = (im.width - 860) // 2; d = ImageDraw.Draw(im)
                lc = (255, 255, 255) if (revealed and right) else TEAL_D
                d.ellipse((pd + 22, pd + 22, pd + 118, pd + 118), fill=lc + (255,))
                lm = text_mask('ABCD'[j], font('dm', 52, 'Bold')); im.alpha_composite(fill(lm, GREEN if (revealed and right) else (255, 255, 255)), (pd + 70 - lm.width // 2, pd + 70 - lm.height // 2))
                tc = (255, 255, 255) if (revealed and right) else (INK if not revealed else (120, 120, 120))
                tb = text_block(o, 54, tc, 640, 'Bold', 1.1, 'left', 2); im.alpha_composite(tb, (pd + 150, pd + 70 - tb.height // 2))
                if revealed and right:
                    d.line([(pd + 770, pd + 72), (pd + 795, pd + 97), (pd + 835, pd + 45)], fill=(255, 255, 255, 255), width=12)
                return im
            im = self.txt(key, pill)
            pop = 1 + .07 * math.exp(-(lt - t_rev) * 9) if (revealed and right) else 1
            place(c, im, W / 2, y0 + j * 175, scale=p * pop, alpha=(.55 if (revealed and not right) else 1))
        if lt < t_rev:                                    # timer bar
            pb = prog(lt, .6, t_rev - .6); d = ImageDraw.Draw(c); yb = y0 + len(opts) * 175 - 20
            d.rounded_rectangle((W / 2 - 400, yb, W / 2 + 400, yb + 16), 8, fill=(210, 220, 216, 255))
            if pb > 0: d.rounded_rectangle((W / 2 - 400, yb, W / 2 - 400 + 800 * (1 - pb) + 1, yb + 16), 8, fill=TEAL_D + (255,))
        elif sc.get('note'):
            pn = self.enter(lt, t_rev + .3, .35)
            nb = self.txt(('qn', i), lambda: text_block(sc['note'], 50, self._txtcol(bgcol), 900, 'Medium', 1.25, max_lines=3))
            place(c, nb, W / 2, y0 + len(opts) * 175 + 10 + nb.height / 2 + 20 * (1 - pn), alpha=pn)
        self._source(c, i, sc, bgcol, lt, t_rev + .5)
        return c

    # ---------------------------------------------------------------- steps
    def s_steps(self, i, sc, lt, dur):
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        self._edu_head(c, i, 'stt', sc.get('title', ''), bgcol, 400, 150, lt)
        rows = sc['steps'][:3]; per = max(.6, (dur - .6) / len(rows))
        ac = TEAL_D if self.st['bg'] == 'clinic' else (GOLD if self.st['bg'] == 'dark' else (RED2 if self.st['bg'] == 'punch' else (138, 118, 80)))
        for j, r in enumerate(rows):
            p = self.enter(lt, .3 + j * per, .3)
            if p <= 0: continue
            big = str(r.get('big', j + 1))
            if big.isdigit():                              # count up
                big = str(int(round(int(big) * ease_out(prog(lt, .3 + j * per, .45)))))
            from engine import fit
            bm = fit(big, 'Anton', 250, 190, size=200)
            y = 690 + j * 290
            place(c, fill(bm, ac), 230, y + (1 - p) * 40, alpha=p)
            tb = self.txt(('stx', i, j), lambda r=r: text_block(r['text'], 56, self._txtcol(bgcol), 580, 'Medium', 1.22, 'left', 3))
            c.alpha_composite(with_alpha(tb, p), (390 + int((1 - p) * 40), int(y - tb.height / 2)))
        self._source(c, i, sc, bgcol, lt, min(.8, .3 + len(rows) * per - .2))   # early, so the source is readable
        return c

    # ---------------------------------------------------------------- decode
    def s_decode(self, i, sc, lt, dur):
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        self._edu_head(c, i, 'dct', sc.get('title', ''), bgcol, 390, 140, lt)
        boxes = sc['boxes'][:4]; n = len(boxes); per = max(.6, (dur - .5) / n); k = min(n - 1, int(max(0, lt - .4) / per)) if lt >= .4 else -1
        cw = 960; bw = (cw - 60 - 24 * (n - 1)) // n
        card = self.txt(('dcc', i), lambda: round_rect((cw, 330), 34, (255, 255, 255), shadow=24)).copy()
        pd = (card.width - cw) // 2; d = ImageDraw.Draw(card)
        if sc.get('label'):
            lm = text_mask(sc['label'].upper(), font('dm', 28, 'Bold'), track=6); card.alpha_composite(fill(lm, (130, 136, 132)), (pd + 30, pd + 20))
        for j, b in enumerate(boxes):
            x = pd + 30 + j * (bw + 24); on = j == k
            d.rounded_rectangle((x, pd + 70, x + bw, pd + 300), 22, fill=(TEAL_D if on else (243, 246, 245)) + (255,))
            cm = text_mask(b['code'], font('dm', 40, 'Bold'), track=4); card.alpha_composite(fill(cm, (255, 255, 255) if on else (110, 120, 116)), (x + (bw - cm.width) // 2, pd + 100))
            if b.get('value'):
                from engine import fit
                vm = fit(b['value'], 'Anton', bw - 30, 110, size=110); card.alpha_composite(fill(vm, (255, 255, 255) if on else INK), (x + (bw - vm.width) // 2, pd + 160))
        pin = ease_out(prog(lt, .05, .35)); cy = 880
        place(c, card, W / 2, cy + (1 - pin) * 150, alpha=pin)
        if k >= 0:
            u = lt - .4 - k * per; pm = self.enter(u, 0, .25)
            x = W / 2 - cw / 2 + 30 + k * (bw + 24) + bw / 2
            d2 = ImageDraw.Draw(c); ya = cy + 175
            d2.polygon([(x - 26, ya + 30), (x + 26, ya + 30), (x, ya)], fill=TEAL_D + (int(255 * pm),))
            mb = self.txt(('dcm', i, k), lambda: text_block(boxes[k]['meaning'], 60, self._txtcol(bgcol), 920, 'Bold', 1.22, max_lines=4))
            place(c, mb, W / 2, ya + 70 + mb.height / 2 + 25 * (1 - pm), alpha=pm)
        self._source(c, i, sc, bgcol, lt, .6)
        return c

    # ---------------------------------------------------------------- timeline
    def _eye_glyph(self, w=150):
        key = ('eyeg', w)
        if key in self.cache: return self.cache[key]
        S = 3; h = int(w * .62); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        cx, cy = w * S / 2, h * S / 2; pts_u, pts_l = [], []
        for k in range(41):
            x = -1 + k / 20; y = (1 - x * x) ** .9
            pts_u.append((cx + x * w * S * .47, cy - y * h * S * .44)); pts_l.append((cx + x * w * S * .47, cy + y * h * S * .44))
        d.polygon(pts_u + pts_l[::-1], fill=(255, 255, 255, 255), outline=TEAL_D + (255,))
        d.line(pts_u, fill=TEAL_D + (255,), width=6 * S); d.line(pts_l, fill=TEAL_D + (255,), width=6 * S)
        r = h * S * .3; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TEAL_D + (255,))
        r2 = r * .45; d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(20, 32, 28, 255))
        d.ellipse((cx + r * .2, cy - r * .55, cx + r * .2 + r * .32, cy - r * .55 + r * .32), fill=(255, 255, 255, 230))
        im = im.resize((w, h), Image.LANCZOS); self.cache[key] = im; return im

    def s_timeline(self, i, sc, lt, dur):
        """timeline {"title": "THE NHS SAYS", "big": "EVERY 2 YEARS", "nodes": ["NOW", "+2 YEARS", "+4 YEARS"],
                     "lines": ["caption", "caption"], "source": "NHS"}
           a line draws across a timeline and an eye pops up at each node; captions appear one after another."""
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        self._edu_head(c, i, 'tlt', sc.get('title', ''), bgcol, 380, 120, lt)
        if sc.get('big'):
            from engine import fit
            bm = self.txt(('tlb', i), lambda: fit(sc['big'], 'Anton', 860, 180, size=200))
            pb = ease_back(prog(lt, .15, .35))
            if pb > 0: place(c, fill(bm, TEAL_D), W / 2, 585, scale=pb)
        nodes = sc.get('nodes', ['NOW', '+2 YEARS', '+4 YEARS'])[:4]; n = len(nodes)
        x0, x1, y = 150, W - 150, 860; t0, t1 = .5, max(1.2, dur * .7)
        pl = ease_inout(prog(lt, t0, t1 - t0)); d = ImageDraw.Draw(c)
        d.rounded_rectangle((x0, y - 9, x1, y + 9), 9, fill=(214, 226, 222, 255))
        if pl > 0: d.rounded_rectangle((x0, y - 9, x0 + (x1 - x0) * pl, y + 9), 9, fill=TEAL_D + (255,))
        for j, lab in enumerate(nodes):
            fx = j / max(1, n - 1); x = x0 + (x1 - x0) * fx
            hit = t0 + (t1 - t0) * fx; on = pl >= fx - 1e-6 and lt >= t0
            r = 22; d.ellipse((x - r, y - r, x + r, y + r), fill=(TEAL_D if on else (214, 226, 222)) + (255,))
            if on:
                pe = ease_back(prog(lt, hit, .3)); bob = 6 * math.sin((lt - hit) * 5) if lt > hit + .3 else 0
                place(c, self._eye_glyph(150), x, y - 110 + bob, scale=pe)
            lm = self.txt(('tln', i, j), lambda lab=lab: text_mask(lab, font('dm', 40, 'Bold'), track=2))
            place(c, fill(lm, TEAL_D if on else (130, 140, 136)), x, y + 70, alpha=self.enter(lt, .3, .3))
        if pl > 0 and pl < 1:                              # travelling dot
            xd = x0 + (x1 - x0) * pl; d.ellipse((xd - 16, y - 16, xd + 16, y + 16), fill=(255, 255, 255, 255), outline=TEAL_D + (255,), width=6)
        lines = sc.get('lines', [])[:2]; yy = 1060
        for j, ln in enumerate(lines):
            p = self.enter(lt, .7 + j * max(.6, (dur - 1.2) / max(1, len(lines))), .35)
            tb = self.txt(('tll', i, j), lambda ln=ln: text_block(ln, 56 if j == 0 else 50, self._txtcol(bgcol), 900, 'Bold' if j == 0 else 'Medium', 1.22, max_lines=3))
            if p > 0: place(c, tb, W / 2, yy + tb.height / 2 + 25 * (1 - p), alpha=p)
            yy += tb.height + 50
        self._source(c, i, sc, bgcol, lt, .8)
        return c

    # ---------------------------------------------------------------- eyeexam (animated: what an eye test looks at)
    def _big_eye(self, w, open_=1.0, look=0.0):
        """front view of an eye drawn in code: white, teal iris, pupil, lashes line. open_ 0..1 (blink), look -1..1 (gaze)"""
        key = ('bige', w, round(open_, 2), round(look, 2))
        if key in self.cache: return self.cache[key]
        S = 2; h = int(w * .58); im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        cx, cy = w * S / 2, h * S / 2; oa = max(.04, open_); pu, pl = [], []
        for k in range(61):
            x = -1 + k / 30; y = (1 - x * x) ** .85
            pu.append((cx + x * w * S * .47, cy - y * h * S * .45 * oa)); pl.append((cx + x * w * S * .47, cy + y * h * S * .45))
        if open_ < 1:                                          # lower lid rises a little too
            pl = [(x, cy + (y - cy) * max(oa, .35)) for x, y in pl]
        mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).polygon(pu + pl[::-1], fill=255)
        inner = Image.new('RGBA', im.size, (0, 0, 0, 0)); di = ImageDraw.Draw(inner)
        di.rectangle((0, 0) + im.size, fill=(255, 255, 255, 255))
        r = h * S * .33; ix = cx + look * w * S * .12
        for k in range(12, 0, -1):                             # iris with a soft radial gradient
            rr = r * k / 12; t = k / 12
            col = tuple(int(a * (1 - t) + b * t) for a, b in zip((70, 200, 165), TEAL_D))
            di.ellipse((ix - rr, cy - rr, ix + rr, cy + rr), fill=col + (255,))
        for a in range(0, 360, 15):                             # iris fibres
            ra = math.radians(a); di.line([(ix + math.cos(ra) * r * .5, cy + math.sin(ra) * r * .5), (ix + math.cos(ra) * r * .93, cy + math.sin(ra) * r * .93)], fill=(12, 96, 76, 150), width=2 * S)
        r2 = r * .42; di.ellipse((ix - r2, cy - r2, ix + r2, cy + r2), fill=(18, 26, 24, 255))
        di.ellipse((ix + r * .18, cy - r * .58, ix + r * .18 + r * .3, cy - r * .58 + r * .3), fill=(255, 255, 255, 235))
        im.paste(inner, (0, 0), mask)
        d.line(pu, fill=INK + (255,), width=9 * S, joint='curve'); d.line(pl, fill=TEAL_D + (200,), width=4 * S, joint='curve')
        for k in range(7):                                      # lashes on the upper lid
            j = 8 + k * 7; x0, y0 = pu[j]; x1, y1 = pu[j + 1]; nx, ny = (y1 - y0), (x0 - x1); ln = math.hypot(nx, ny) or 1
            d.line([(x0, y0), (x0 + nx / ln * 34 * S * (.6 + .4 * oa), y0 + ny / ln * 34 * S * (.6 + .4 * oa))], fill=INK + (255,), width=6 * S)
        im = im.resize((w, h), Image.LANCZOS); self.cache[key] = im; return im

    def _fundus(self, D):
        """stylised inside-of-the-eye view (circle), drawn in code"""
        key = ('fundus', D)
        if key in self.cache: return self.cache[key]
        S = 2; N = D * S; yy, xx = np.mgrid[0:N, 0:N]
        rr = np.sqrt((xx - N / 2) ** 2 + (yy - N / 2) ** 2) / (N / 2)
        arr = np.zeros((N, N, 4)); base = np.array([236, 120, 66]); edge = np.array([150, 44, 28])
        k = np.clip(rr, 0, 1)[..., None] ** 1.6
        arr[..., :3] = base * (1 - k) + edge * k; arr[..., 3] = np.where(rr <= 1, 255, 0)
        im = Image.fromarray(arr.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
        mx, my = N * .36, N * .52; d.ellipse((mx - N * .07, my - N * .07, mx + N * .07, my + N * .07), fill=(176, 62, 36, 150))
        ox, oy = N * .64, N * .5; rnd = random.Random(7)
        def branch(x, y, ang, ln, wd, depth):
            if depth == 0 or wd < 1: return
            pts = [(x, y)]
            for _ in range(6):
                ang += rnd.uniform(-.25, .25); x += math.cos(ang) * ln / 6; y += math.sin(ang) * ln / 6; pts.append((x, y))
            d.line(pts, fill=(150, 26, 30, 255), width=int(wd), joint='curve')
            for s_ in (-1, 1):
                if rnd.random() < .85: branch(x, y, ang + s_ * rnd.uniform(.35, .7), ln * .68, wd * .68, depth - 1)
        for a in (-2.2, -2.75, 2.2, 2.75, -.6, .6):
            branch(ox, oy, a, N * .3, 9 * S, 4)
        d.ellipse((ox - N * .075, oy - N * .075, ox + N * .075, oy + N * .075), fill=(252, 226, 160, 255))
        d.ellipse((ox - N * .035, oy - N * .035, ox + N * .035, oy + N * .035), fill=(255, 244, 210, 255))
        circ = Image.new('L', (N, N), 0); ImageDraw.Draw(circ).ellipse((0, 0, N - 1, N - 1), fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.split()[3]), np.array(circ))))
        im = im.resize((D, D), Image.LANCZOS); self.cache[key] = im; return im

    def _chip(self, txt, on=True):
        key = ('chip', txt, on)
        if key in self.cache: return self.cache[key]
        m = text_mask(txt, font('dm', 46, 'Bold'), track=3); w = m.width + 130; h = 96
        im = round_rect((w, h), 48, TEAL_D if on else (255, 255, 255), shadow=14); p = (im.width - w) // 2; d = ImageDraw.Draw(im)
        d.ellipse((p + 20, p + 20, p + 76, p + 76), fill=(255, 255, 255, 255))
        d.line([(p + 33, p + 48), (p + 44, p + 60), (p + 64, p + 36)], fill=TEAL_D + (255,), width=7)
        im.alpha_composite(fill(m, (255, 255, 255)), (p + 96, p + (h - m.height) // 2)); self.cache[key] = im; return im

    def _magnifier(self, R):
        key = ('mag', R)
        if key in self.cache: return self.cache[key]
        S = 2; D = int(R * 3.2); im = Image.new('RGBA', (D * S, D * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R * S * 1.1
        d.ellipse((c - R * S, c - R * S, c + R * S, c + R * S), fill=(230, 248, 242, 70), outline=INK + (255,), width=14 * S)
        d.arc((c - R * S * .7, c - R * S * .7, c + R * S * .7, c + R * S * .7), 200, 250, fill=(255, 255, 255, 220), width=8 * S)
        a = math.radians(45); x0 = c + math.cos(a) * R * S * 1.05; y0 = c + math.sin(a) * R * S * 1.05
        d.line([(x0, y0), (x0 + math.cos(a) * R * S * 1.3, y0 + math.sin(a) * R * S * 1.3)], fill=INK + (255,), width=30 * S)
        im = im.resize((D, D), Image.LANCZOS); self.cache[key] = (im, R * 1.1); return self.cache[key]

    def _check_icon(self, kind, lt, D=220):
        """small animated icons for the 'checks' tiles"""
        S = 2; im = Image.new('RGBA', (D * S, D * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = D * S / 2
        if kind == 'focus':                                   # two blurry copies of a target slide into one sharp one
            off = 34 * S * (1 - ease_inout(prog(lt, .1, .8)))
            for dx, a in ((-off, 150 if off > 1 else 255), (off, 150 if off > 1 else 0)):
                if a == 0: continue
                for k, r in enumerate((90, 60, 30)):
                    rr = r * S; d.ellipse((c + dx - rr, c - rr, c + dx + rr, c + rr), outline=TEAL_D + (a,), width=10 * S)
                d.ellipse((c + dx - 10 * S, c - 10 * S, c + dx + 10 * S, c + 10 * S), fill=TEAL_D + (a,))
        elif kind == 'together':                              # two eyes, sight lines meet at one point
            e = self._eye_glyph(95); eS = e.resize((e.width * S, e.height * S))
            for x in (c - 52 * S, c + 52 * S): im.alpha_composite(eS, (int(x - eS.width / 2), int(c + 40 * S - eS.height / 2)))
            p = ease_out(prog(lt, .2, .6)); ty = c - 80 * S
            for x in (c - 52 * S, c + 52 * S):
                y0 = c + 20 * S; d.line([(x, y0), (x + (c - x) * p, y0 + (ty - y0) * p)], fill=TEAL_D + (255,), width=6 * S)
            if p >= 1:
                pr = (10 + 4 * math.sin(lt * 9)) * S; d.ellipse((c - pr, ty - pr, c + pr, ty + pr), fill=(214, 32, 44, 255))
        elif kind == 'depth':                                 # three cards spread out front to back
            sp = ease_out(prog(lt, .1, .7))
            for k in range(3):
                o = (k - 1) * 46 * S * sp; w2 = (66 - k * 8) * S
                col = [(16, 122, 98), (70, 170, 140), (150, 214, 196)][k]
                d.rounded_rectangle((c - o - w2, c + o * .6 - w2, c - o + w2, c + o * .6 + w2), 14 * S, fill=col + (255,), outline=(255, 255, 255, 255), width=4 * S)
        elif kind == 'colours':                               # a ring of colour dots popping in
            cols = [(214, 32, 44), (240, 150, 30), (240, 206, 40), (40, 160, 90), (40, 120, 210), (130, 70, 190)]
            for k, col in enumerate(cols):
                p = ease_back(prog(lt, .1 + k * .09, .25))
                if p <= 0: continue
                a = math.radians(-90 + k * 60); x = c + math.cos(a) * 66 * S; y = c + math.sin(a) * 66 * S; r = 30 * S * p
                d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,))
        return im.resize((D, D), Image.LANCZOS)

    def s_eyeexam(self, i, sc, lt, dur):
        """eyeexam {"mode": "look" | "checks", "title": "...", "lines": ["caption"], "source": "NHS",
                    "chips": ["OUTSIDE", "INSIDE"],                       # look mode
                    "tiles": [{"icon": "focus|together|depth|colours", "text": "How they focus"}, ...]}   # checks mode (up to 4)
           look:   a big eye blinks in, a magnifier circles the outside (chip 1), then we zoom through the pupil to a
                   drawn inside-of-the-eye view (chip 2). Give it 4-4.5 s.
           checks: 2x2 tiles, each with a small animated icon, pop in one after another. Give it 3-3.5 s."""
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        if sc.get('title'): self._edu_head(c, i, 'eet', sc['title'], bgcol, 380, 120, lt)
        mode = sc.get('mode', 'look')
        if mode == 'look':
            ex, ey, ew = W / 2, 790, 860
            pe = ease_back(prog(lt, 0, .35))
            blink = 1 - math.sin(math.pi * prog(lt, .42, .22))          # one blink, moving from frame 1
            look = math.sin(prog(lt, .6, 1.0) * math.pi * 2) * .6 if lt < 1.6 else 0
            t_zoom, zd = max(1.75, dur * .4), .7
            pz = ease_inout(prog(lt, t_zoom, zd))
            eye = self._big_eye(ew, blink, look)
            place(c, eye, ex, ey, scale=pe * (1 + .25 * pz), alpha=1 - .35 * pz)
            if lt < t_zoom + .1:                                       # magnifier circles the outside of the eye
                pm = prog(lt, .55, t_zoom - .55); a = -math.pi * .9 + pm * math.pi * 2.0
                mag, off = self._magnifier(95); al = self.enter(lt, .5, .2) * (1 - prog(lt, t_zoom - .15, .25))
                mx = ex + math.cos(a) * ew * .36; my = ey + math.sin(a) * ew * .2
                if al > 0: place(c, mag, mx - off + mag.width / 2, my - off + mag.height / 2, alpha=al)
            if pz > 0:                                                  # zoom through the pupil: the inside of the eye
                R = int(lerp(55, 330, pz)); fd = self._fundus(660)
                fr = fd.resize((2 * R, 2 * R), Image.LANCZOS) if R < 330 else fd
                ring = Image.new('RGBA', (2 * R + 40, 2 * R + 40), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((4, 4, 2 * R + 35, 2 * R + 35), fill=(255, 255, 255, 255), outline=TEAL_D + (255,), width=12)
                place(c, ring, ex, ey); place(c, fr, ex, ey, rot=-40 * (1 - pz))
            chips = sc.get('chips', ['OUTSIDE', 'INSIDE'])[:2]
            for j, ch in enumerate(chips):
                tj = (.9 if j == 0 else t_zoom + zd + .05)
                pc = ease_back(prog(lt, tj, .3))
                if pc > 0: place(c, self._chip(ch), W / 2 + (-240 if j == 0 else 240), 1180, scale=pc)
            yy = 1290
            for j, ln in enumerate(sc.get('lines', [])[:2]):
                p = self.enter(lt, .5 + j * 1.2, .35)
                tb = self.txt(('eel', i, j), lambda ln=ln, j=j: text_block(ln, 56 if j == 0 else 48, self._txtcol(bgcol), 920, 'Bold' if j == 0 else 'Medium', 1.2, max_lines=3))
                if p > 0: place(c, tb, W / 2, yy + tb.height / 2 + 25 * (1 - p), alpha=p)
                yy += tb.height + 30
            self._source(c, i, sc, bgcol, lt, .8)
        else:
            tiles = sc.get('tiles', [])[:4]; tw, th = 460, 400
            for j, tl in enumerate(tiles):
                t0 = .25 + j * max(.3, (dur - 1.4) / max(1, len(tiles)))
                p = ease_back(prog(lt, t0, .3))
                if p <= 0: continue
                x = W / 2 + (-1 if j % 2 == 0 else 1) * (tw / 2 + 18); y = 720 + (j // 2) * (th + 36)
                card = self.txt(('eetile', i, j), lambda: round_rect((tw, th), 34, (255, 255, 255), shadow=18)).copy()
                pd = (card.width - tw) // 2
                card.alpha_composite(self._check_icon(tl.get('icon', 'focus'), lt - t0, 220), (pd + (tw - 220) // 2, pd + 22))
                tb = self.txt(('eetx', i, j), lambda tl=tl: text_block(tl['text'], 44, INK, tw - 50, 'Bold', 1.12, max_lines=2))
                card.alpha_composite(tb, (pd + (tw - tb.width) // 2, pd + 262 + (120 - tb.height) // 2))
                place(c, card, x, y, scale=p)
            yy = 720 + 2 * (th + 36) - th / 2 + 10
            for j, ln in enumerate(sc.get('lines', [])[:1]):
                p = self.enter(lt, .4, .35)
                tb = self.txt(('eel', i, j), lambda ln=ln: text_block(ln, 46, self._txtcol(bgcol), 940, 'Medium', 1.2, max_lines=2))
                if p > 0: place(c, tb, W / 2, yy + tb.height / 2, alpha=p)
                yy += tb.height + 20
            self._source(c, i, sc, bgcol, lt, .6, y=max(1560, int(yy) + 30))
        return c

    # ---------------------------------------------------------------- sounds
    # ---------------------------------------------------------------- battery (animated hook)
    def _battery(self, level, col, pct_txt):
        """phone-style battery icon, level 0..1, with the percentage inside"""
        key = ('batt', round(level, 3), col, pct_txt)
        if key in self.cache: return self.cache[key]
        bw, bh, nub = 600, 230, 34; S = 2
        im = Image.new('RGBA', ((bw + nub + 20) * S, (bh + 20) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        o = 10 * S
        d.rounded_rectangle((o, o, o + bw * S, o + bh * S), 44 * S, fill=(255, 255, 255, 255), outline=INK + (255,), width=14 * S)
        d.rounded_rectangle((o + bw * S + 6 * S, o + bh * .3 * S, o + (bw + nub) * S, o + bh * .7 * S), 12 * S, fill=INK + (255,))
        pad = 28; fw = (bw - 2 * pad) * max(.02, level)
        d.rounded_rectangle((o + pad * S, o + pad * S, o + (pad + fw) * S, o + (bh - pad) * S), 24 * S, fill=col + (255,))
        im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
        from engine import fit
        m = fit(pct_txt, 'Anton', 300, 130, size=140)
        tx = 10 + bw // 2; place(im, fill(m, INK), tx, 10 + bh // 2)
        self.cache[key] = im; return im

    def s_battery(self, i, sc, lt, dur):
        """battery {"text": "POV: ...", "label": "EYE BATTERY", "from": 100, "to": 3, "warn": "LOW BATTERY"}
           animated hook: a POV caption types in, a big cartoon eye blinks while an "eye battery" drains from 100% to a
           few per cent (green -> amber -> red), the eye gets sleepier, then a red warning pill pulses. 2-2.5 s.
           It shows the myth as a joke: follow it with a mythfact scene that busts it."""
        c, bgcol = self._plain_bg(i, lt); self.top_logo(c, bgcol)
        a0, a1 = float(sc.get('from', 100)), float(sc.get('to', 3))
        t0, t1 = .15, max(.9, dur * .72)
        u = ease_inout(prog(lt, t0, t1 - t0)); pct = lerp(a0, a1, u); lvl = pct / 100
        col = GREEN if lvl > .5 else (AMBER if lvl > .2 else RED2)
        # eye: pops in, blinks more and more sleepily as the battery drops
        pe = ease_back(prog(lt, -.1, .3))
        droop = .55 * u
        blink = 1.0
        for tb in (.35, .9, 1.45):
            if tb < dur: blink = min(blink, 1 - math.sin(math.pi * prog(lt, tb, .2)))
        open_ = max(.05, min(1 - droop, blink))
        shake = (math.sin(lt * 70) * 10 * prog(lt, t1, .1) * (1 - prog(lt, t1 + .35, .2))) if lt > t1 else 0
        place(c, self._big_eye(700, open_, math.sin(lt * 3.0) * .35), W / 2 + shake, 1000, scale=pe)
        # label + battery
        pl = self.enter(lt, -.1, .25)
        lab = self.txt(('batl', i), lambda: text_block(sc.get('label', 'EYE BATTERY'), 50, self._txtcol(bgcol), 900, 'Bold', max_lines=1))
        place(c, lab, W / 2, 1300, alpha=pl)
        bat = self._battery(lvl, col, f"{int(round(pct))}%")
        place(c, bat, W / 2 + shake, 1470 + 30 * (1 - pl), alpha=pl)
        # warning pill
        if sc.get('warn') and lt > t1:
            pw = ease_back(prog(lt, t1, .25)); pulse = 1 + .05 * math.sin((lt - t1) * 14)
            pill = self.txt(('batw', i), lambda: self._warn_pill(sc['warn']))
            place(c, pill, W / 2, 1690, scale=pw * pulse)
        # POV caption (types in word by word, like the pov scene)
        txt = sc.get('text', '')
        if txt:
            n = len(txt.split()); k = min(n, 1 + int(lt / max(.1, min(.2, (dur * .5) / n))))
            cap = self.caption_block(txt, k); c.alpha_composite(cap, (int(W / 2 - cap.width / 2), 400))
        return c

    def _warn_pill(self, txt):
        f = font('dm', 54, 'Bold'); m = text_mask(txt, f)
        im = round_rect((m.width + 90, 104), 52, RED2); im.alpha_composite(fill(m, (255, 255, 255)), ((im.width - m.width) // 2, (im.height - m.height) // 2))
        return im

    def edu_audio(self, tr, sfx, tone):
        for i, (a, e, sc) in enumerate(self.scenes):
            t = sc['type']; dur = e - a
            if t == 'battery':
                t1 = max(.9, dur * .72); tr.add(sfx.whoosh(.2, .2), a)
                for j in range(6): tr.add(sfx.blip(1400 - 150 * j, .14), a + .15 + (t1 - .15) * j / 6)
                tr.add(sfx.blip(440, .22, .12), a + t1); tr.add(sfx.blip(330, .22, .16), a + t1 + .14)
            if t == 'mythfact':
                th = a + min(1.2, dur * .38); tr.add(sfx.whoosh(.2, .25), a)
                tr.add(sfx.impact(.8, .3), th); tr.add(sfx.bell(tone(1 if 'MYTH' in sc.get('verdict', 'MYTH').upper() else 4), .16, .8), th + .05)
            elif t == 'quiz':
                tr_ = max(1.4, dur * .55)
                for j in range(len(sc['options'][:4])): tr.add(sfx.blip(900 + 120 * j, .16), a + .25 + j * .15)
                k = .7
                while k < tr_ - .05: tr.add(sfx.click(.25), a + k); k += .25
                tr.add(sfx.bell(tone(4), .22, 1.0), a + tr_); tr.add(sfx.bell(tone(6), .16, 1.0), a + tr_ + .09)
            elif t == 'steps':
                rows = sc['steps'][:3]; per = max(.6, (dur - .6) / len(rows))
                for j in range(len(rows)): tr.add(sfx.bell(tone(j + 2), .16, .6), a + .3 + j * per); tr.add(sfx.whoosh(.18, .15), a + .25 + j * per)
            elif t == 'timeline':
                n = len(sc.get('nodes', ['NOW', '+2 YEARS', '+4 YEARS'])[:4]); t0, t1 = .5, max(1.2, dur * .7)
                tr.add(sfx.whoosh(.2, .2), a + .1)
                for j in range(n): tr.add(sfx.bell(tone(j + 2), .16, .6), a + t0 + (t1 - t0) * j / max(1, n - 1))
            elif t == 'eyeexam':
                if sc.get('mode', 'look') == 'look':
                    tz = max(1.75, dur * .4); tr.add(sfx.whoosh(.2, .2), a); tr.add(sfx.blip(1200, .12), a + .45)
                    tr.add(sfx.bell(tone(2), .16, .6), a + .9); tr.add(sfx.whoosh(.35, .3), a + tz); tr.add(sfx.bell(tone(4), .18, .8), a + tz + .75)
                else:
                    n = len(sc.get('tiles', [])[:4])
                    for j in range(n): tr.add(sfx.blip(900 + 140 * j, .15), a + .25 + j * max(.3, (dur - 1.4) / max(1, n)))
            elif t == 'decode':
                n = len(sc['boxes'][:4]); per = max(.6, (dur - .5) / n)
                for j in range(n): tr.add(sfx.bell(tone(j + 1), .15, .5), a + .4 + j * per)
