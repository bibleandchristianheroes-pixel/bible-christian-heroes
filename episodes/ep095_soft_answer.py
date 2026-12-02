import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

PX = 400                  # the one who is shouted at
AX = 640                  # where the angry man stops, facing him
GREY = (0.27, 0.26, 0.25)
FAR = (0.78, 0.75, 0.69)
SPLIT = 4.0               # the moment the three answers differ

# the angry man
a_walk = pose("stand", lean=10, head=-6, rs=55, re=95, ls=45, le=100)
a_shout = pose("stand", lean=16, head=-14, rs=92, re=-8, ls=45, le=100)      # jabbing finger
a_shout2 = pose("stand", lean=12, head=-10, rs=60, re=90, ls=40, le=105)     # fists
a_fume = pose("stand", lean=4, head=-8, rs=12, re=30, ls=10, le=30)           # fists clenched at his sides
a_calm = pose("stand", lean=2, head=16, rs=8, re=8, ls=6, le=8)              # fists open, head drops
a_clasp = pose("stand", lean=6, head=8, rs=72, re=-4, ls=6, le=8)

# the one who answers
p_stand = pose("stand", head=-2)
p_flinch = pose("stand", lean=-10, head=-12, rs=-20, re=40, ls=-16, le=40)
p_shout = pose("stand", lean=16, head=-14, rs=92, re=-8, ls=45, le=100)
p_fists = pose("stand", lean=12, head=-10, rs=60, re=90, ls=40, le=105)
p_wave_off = pose("stand", lean=-4, head=-18, rs=120, re=-30, ls=10, le=10)  # throws up a hand
p_storm = pose("stand", head=-6, lean=10, rs=8, re=24, ls=4, le=24)            # fists at his sides, storming off
p_gentle = pose("stand", lean=4, head=10, rs=58, re=-28, ls=50, le=-24)      # open palms, head bowed
p_heart = pose("stand", lean=12, head=22, rs=50, re=-24, ls=44, le=-20)      # a small bow, palms open
p_clasp = pose("stand", lean=6, head=6, rs=72, re=-4, ls=6, le=8)


def jab(t, a, b, period=0.55):
    """Alternate between two shouting poses."""
    u = 0.5 + 0.5 * math.sin(t * 2 * math.pi / period)
    return mix(a, b, smooth(u))


class SoftAnswer(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    caption_bg = (False, True, False)
    kicker = "PROVERBS 15  •  A SOFT ANSWER"
    headline = "He came in shouting.\nOnly one answer ended it."
    captions = [
        (cpdv("Proverbs", 15, 1, "…a harsh word stirs up fury."), "Proverbs 15:1", 5.2),
        (cpdv("Ephesians", 4, 26, "…Do not let the sun set over your anger."), "Ephesians 4:26", 8.6),
        (cpdv("Proverbs", 15, 1, "A mild response shatters anger."), "Proverbs 15:1", 6.4),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        # ---------- the sky: in the middle panel the sun goes down on the quarrel ----------
        sink = prog(t, 7.4, 13.0) if i == 1 else 0.0
        sun(cr, 960, lerp(y0 + 80, gy + 40, sink), r=22, rays=10, color=SOFT)
        cr.set_source_rgb(*BG); cr.rectangle(0, gy, W, y0 + PANEL_H - gy); cr.fill()
        hill_city(cr, 780, gy, w=300, h=96, color=FAR)
        olive_tree(cr, 130, gy, h=150, s=1.1, color=(0.30, 0.29, 0.27))
        for gx in (250, 560, 760):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        # ---------- the angry man (same start in every panel) ----------
        akeys = [(0.0, 1160), (1.6, AX)]
        ak = [(0.0, a_walk), (1.6, a_walk), (1.9, a_shout)]
        aface = -1
        shout_a = prog(t, 1.7, 2.0)                 # his shouting
        shake_a = 0.0
        if t < 1.6:
            ap = None
        if i == 0:
            # the answer comes back just as hard; they close in, shouting
            akeys += [(5.6, AX), (7.0, AX - 25)]
            shake_a = prog(t, 6.0, 7.0)
        elif i == 1:
            # he keeps shouting at the back of the one who left, then stands fuming
            shout_a *= 1 - prog(t, 8.0, 8.8)
            shake_a = prog(t, 8.4, 9.4)
            if t > 8.4:
                ak = [(8.4, a_shout2), (9.0, a_fume)]
        else:
            # the gentle answer: his shouting fades, his fists open, he takes the hand
            shout_a *= 1 - prog(t, 5.0, 5.8)
            if t > 5.0:
                ak = [(5.0, a_shout2), (5.8, a_fume), (6.8, a_calm), (8.6, a_calm), (9.4, a_clasp)]
            akeys += [(8.4, AX), (9.4, AX - 50)]
        ax, awa, _ = track(t, akeys)
        if i in (0, 1) or t < 5.0:
            if 1.9 <= t and (i != 1 or t < 8.4) and (i != 2 or t < 5.0):
                ap = jab(t, a_shout, a_shout2)
            else:
                ap = keyed(ak, t)
        else:
            ap = keyed(ak, t)
        if t < 1.6:
            ap = body(t, a_walk, awa, speed=1.5)
            for k_ in ("rs", "re", "ls", "le", "lean", "head"):
                ap[k_] = a_walk[k_]
        elif awa > 0.15:
            ap = body(t, ap, awa * 0.6, speed=1.2)
        ax += tremble(t, 0.8 * shake_a)

        # ---------- the one who answers ----------
        pkeys = [(0.0, PX), (1.9, PX), (2.3, PX - 18)]
        pk = [(0.0, p_stand), (1.9, p_stand), (2.3, p_flinch), (3.4, p_flinch), (SPLIT, p_stand)]
        pface = 1
        shout_p = 0.0
        shake_p = 0.0
        p_jab = False
        if i == 0:
            pkeys += [(SPLIT, PX - 18), (5.6, PX - 18), (7.0, PX + 5)]
            if t >= SPLIT:
                p_jab = t > 4.6
                pk = [(SPLIT, p_stand), (4.6, p_shout)]
            shout_p = prog(t, 4.6, 5.0)
            shake_p = prog(t, 6.0, 7.0)
        elif i == 1:
            if t >= SPLIT:
                pk = [(SPLIT, p_stand), (4.4, p_wave_off), (5.0, p_wave_off), (5.4, p_storm)]
                if t >= 4.9:
                    pface = -1
            pkeys += [(5.2, PX - 18), (8.0, -160)]
        else:
            if t >= SPLIT:
                pk = [(SPLIT, p_stand), (4.6, p_heart), (5.4, p_heart), (6.0, p_gentle), (8.4, p_gentle), (9.4, p_clasp)]
            pkeys += [(6.0, PX - 18), (7.2, PX + 20), (8.4, PX + 20), (9.4, PX + 60)]
        px, pwa, _ = track(t, pkeys)
        pp = keyed(pk, t)
        if p_jab:
            pp = jab(t + 0.27, p_shout, p_fists)
        if pwa > 0.15:
            walked = body(t, pp, pwa, speed=1.7 if i == 1 else 1.2)
            for k_ in ("rs", "re", "ls", "le", "head"):
                walked[k_] = pp[k_]
            pp = walked
        px += tremble(t + 0.4, 0.8 * shake_p)

        # ---------- night falling on the middle panel ----------
        dusk = 0.5 * prog(t, 9.0, 14.0) if i == 1 else 0.0

        # ---------- draw ----------
        peace = prog(t, 9.2, 10.6) if i == 2 else 0.0
        if peace > 0:
            warm_glow(cr, (px + ax) / 2, gy - 120, 340, 0.8 * peace)
        A = draw_figure(cr, ax, gy, ap, s=1.0, face=aface, color=GREY)
        P = draw_figure(cr, px, gy, pp, s=1.0, face=pface)

        # shouting
        if shout_a > 0:
            cry_lines(cr, A["head"][0] - 8, A["head"][1], face=-1, amount=shout_a,
                      size=1.0 + 0.35 * shake_a, t=t)
        if shout_p > 0:
            cry_lines(cr, P["head"][0] + 8, P["head"][1], face=1, amount=shout_p,
                      size=1.0 + 0.35 * shake_p, t=t + 0.5)

        if dusk > 0:
            darkness(cr, y0, PANEL_H, dusk)


OUTPUT_NAME = "day48a_soft_answer_proverbs15"
