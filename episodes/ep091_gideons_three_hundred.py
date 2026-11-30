import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

GX = 600                 # Gideon
SX = 420                 # where the soldier stops to hear the proclamation
BANK = 700               # where he kneels at the water's edge
S0, S1 = 735, 905        # the stream
FAR = (0.62, 0.59, 0.54)

g_stand = pose("stand", head=-4)
g_proclaim = pose("stand", head=-8, lean=-2, rs=150, re=-8, ls=8, le=12)
g_point = pose("stand", head=-2, rs=88, re=-4, ls=8, le=12)
g_send = pose("stand", head=0, lean=-4, rs=60, re=-30, ls=8, le=12)            # "go back"
g_hand = pose("stand", head=4, lean=6, rs=72, re=-6, ls=8, le=12)              # hand on his shoulder
g_give = pose("stand", head=2, lean=4, rs=12, re=10, ls=70, le=-4)             # holds out the horn
g_cheer = pose("stand", head=-14, lean=-2, rs=160, re=-6, ls=8, le=12)

s_firm = pose("stand", head=-2, rs=8, re=10, ls=6, le=10)
s_afraid = pose("stand", head=14, lean=-10, rs=70, re=110, ls=64, le=110)      # arms pulled in, shrinking back
s_slump = pose("stand", head=22, lean=8)
k_down = pose("kneel", lean=15, head=10)
k_drink = pose("kneel", lean=72, head=40, rs=30, re=10, ls=24, le=12)         # face down in the water
k_alert = pose("kneel", lean=4, head=-10, rs=30, re=30, ls=20, le=24)          # upright, eyes ahead
k_scoop = pose("kneel", lean=26, head=-22, rs=62, re=-8, ls=20, le=24)         # hand down to the water, head up
k_sip = pose("kneel", lean=8, head=-12, rs=28, re=138, ls=20, le=24)           # hand to mouth
s_take = pose("stand", head=0, rs=70, re=-4, ls=6, le=10)
s_blow = pose("stand", head=-20, lean=-6, rs=118, re=-56, ls=104, le=-50)


class GideonsThreeHundred(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    kicker = "JUDGES 7  •  GIDEON'S THREE HUNDRED"
    headline = "Thirty-two thousand came.\nGod chose three hundred."
    captions = [
        (cpdv("Judges", 7, 3, "…‘Whoever has dread or fear, let him return.’ And twenty-two thousand of the men from the people withdrew…"), "Judges 7:3", 2.8),
        (cpdv("Judges", 7, 6, "…all the remainder of the multitude drank by bending the knee."), "Judges 7:6", 6.8),
        (cpdv("Judges", 7, 7, "And the Lord said to Gideon: “By the three hundred men who lapped the water, I will free you…"), "Judges 7:7", 9.4),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        # Israel's camp behind, Midian's camp far beyond the stream
        tent(cr, 70, gy, w=96, h=62, color=FAR)
        tent(cr, 170, gy, w=74, h=48, color=FAR)
        mountain(cr, 860, gy, w=240, h=110, color=(0.80, 0.77, 0.71))
        for tx in (960, 1040):
            tent(cr, tx, gy, w=50, h=32, color=FAR)
        stream_bank(cr, S0, S1, gy, t)
        for gx in (300, 990):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        # ---------- Gideon ----------
        gface = -1
        gk = [(0, g_stand), (1.8, g_stand), (2.4, g_proclaim), (3.4, g_proclaim), (3.9, g_stand)]
        gx = GX
        if i >= 1:
            gk += [(4.0, g_point), (4.8, g_point), (5.4, g_stand)]
            if t >= 3.9:
                gface = 1
        if i == 1:
            gk += [(9.0, g_stand), (9.5, g_send), (10.0, g_send), (10.5, g_stand)]
        if i == 2:
            gx, _, _ = track(t, [(8.6, GX), (9.2, GX + 20)])
            gk += [(8.6, g_stand), (9.2, g_hand), (9.9, g_hand), (10.3, g_stand), (10.8, g_give), (11.5, g_give),
                   (11.9, g_stand), (12.6, g_cheer)]
        gp = keyed(gk, t)
        G = draw_figure(cr, gx, gy, gp, s=1.0, face=gface, prop="robe")
        if i == 2 and 10.4 <= t < 11.4:          # he brings out the horn and holds it out
            h = G["lhand"]
            cr.push_group(); rams_horn(cr, h[0], h[1], ang=-10, s=0.8, face=gface)
            cr.pop_group_to_source(); cr.paint_with_alpha(prog(t, 10.4, 10.8))

        # ---------- the soldier ----------
        sx, swa, _ = track(t, [(0.2, -80), (2.0, SX)])
        face = 1
        sp = body(t, s_firm, swa, speed=1.4)
        shake = 0.0
        horn = None
        if t >= 2.0:
            if i == 0:
                sp = keyed([(2.0, s_firm), (2.6, s_afraid), (3.6, s_afraid), (4.0, s_slump)], t)
                shake = tremble(t, prog(t, 2.3, 2.6) * (1 - prog(t, 3.6, 3.9)))
                if t >= 3.8:
                    face = -1
                    sx, swa, _ = track(t, [(4.0, SX), (6.6, -120)])
                    sp = body(t, s_slump, swa, speed=1.2)
            else:
                sp = s_firm
                if t >= 4.6:
                    sx, swa, _ = track(t, [(4.6, SX), (6.0, BANK)])
                    sp = body(t, s_firm, swa, speed=1.4)
                if t >= 6.0 and i == 1:
                    sp = keyed([(6.0, s_firm), (6.4, k_down), (7.0, k_drink)], t)
                    if 7.0 < t < 9.6:
                        sp["head"] += 4 * math.sin(t * 6)
                    if t >= 9.6:
                        sp = keyed([(9.6, k_drink), (10.0, k_down), (10.4, s_slump)], t)
                    if t >= 10.4:
                        face = -1
                        sx, swa, _ = track(t, [(10.5, BANK), (13.4, -120)])
                        sp = body(t, s_slump, swa, speed=1.2)
                if t >= 6.0 and i == 2:
                    sp = keyed([(6.0, s_firm), (6.4, k_alert), (6.8, k_scoop), (7.2, k_sip), (7.8, k_sip), (8.2, k_scoop),
                                (8.6, k_sip), (9.6, k_sip), (10.0, k_alert), (10.5, s_firm)], t)
                    if t >= 10.5:
                        face = -1 if t < 11.8 else 1
                        sp = keyed([(10.5, s_firm), (11.1, s_take), (11.6, s_take), (11.9, s_firm), (12.6, s_blow)], t)
                        if t >= 11.4:
                            horn = True
        S = draw_figure(cr, sx + shake, gy, sp, s=0.96, face=face)
        soldier_helmet(cr, S, s=0.96, face=face)

        # water lapped from the hand / the face in the stream
        if i == 2 and 6.0 <= t < 10.0:
            for a, b in ((6.7, 7.3), (8.1, 8.7)):
                u = prog(t, a, a + 0.15) * (1 - prog(t, b - 0.2, b))
                if u > 0:
                    h = S["rhand"]
                    pour_drops(cr, h[0] + 2, h[1] + 4, gy + 6, t, amount=0.8 * u, drift=2)
        if i == 1 and 7.0 <= t < 9.6:
            ripples(cr, S["head"][0] + 14, gy + 8, prog(t, 7.0, 7.4), t, t0=7.0, w=60, color=INK)

        # ---------- chosen: the horn ----------
        if horn:
            if t < 11.9:
                h = S["rhand"]
                rams_horn(cr, h[0], h[1], ang=-10, s=0.8, face=face)
            else:
                hd = S["head"]
                lift = prog(t, 11.9, 12.6)
                bell = rams_horn(cr, hd[0] + face * (10 + 4 * lift), hd[1] + 6, ang=-10 - 25 * lift, s=0.95, face=face)
                blow = prog(t, 12.6, 13.0)
                warm_glow(cr, bell[0], bell[1], 170, 0.8 * blow)
                call_rings(cr, bell[0] + 10, bell[1] - 8, blow, t, t0=12.6, n=3, r1=60)


OUTPUT_NAME = "day46a_gideons_three_hundred_judges7"
