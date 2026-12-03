import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

WX = 230                  # where the walker first stops, at the scoffers' bench
S1X, S2X = 360, 460       # the two scoffers on the bench
B0, B1 = 310, 600         # the bench
SX = 550                  # the seat he takes in the middle panel
RX = 720                  # where he sits to read by the water
TX = 890                  # the young tree beside the stream
ST0, ST1 = 930, 1070      # the stream
GREY = (0.33, 0.32, 0.31)
FAR = (0.78, 0.75, 0.69)
SPLIT = 3.8

w_stand = pose("stand", head=-4)
w_listen = pose("stand", lean=4, head=6, rs=6, re=10)
w_nod = pose("stand", lean=6, head=22, rs=6, re=10)
w_refuse = pose("stand", lean=-6, head=-14, rs=62, re=-40, ls=6, le=10)   # palm up: "no"
w_sit = sit_pose(head=-6, rs=30, re=60, ls=30, le=60)
w_laugh = sit_pose(lean=-14, head=-22, rs=40, re=80, ls=36, le=86)
w_point = sit_pose(lean=4, head=-8, rs=96, re=-10, ls=30, le=60)
w_cower = sit_pose(lean=30, head=30, rs=150, re=140, ls=150, le=150)
r_sit = ground_sit_pose(head=10, lean=6, rs=55, re=-10, ls=50, le=-6)      # sat by the water, scroll in hand
r_read = ground_sit_pose(head=22, lean=10, rs=58, re=-22, ls=52, le=-18)

s_jeer = sit_pose(lean=4, head=-10, rs=98, re=-12, ls=30, le=60)
s_laugh = sit_pose(lean=-16, head=-24, rs=40, re=84, ls=36, le=86)
s_beckon = sit_pose(lean=6, head=-6, rs=100, re=-70, ls=30, le=60)
s_idle = sit_pose(lean=6, head=6)
s_up = pose("stand", head=-4)
s_wave = pose("stand", head=-6, rs=110, re=-60)


def osc(t, a, b, period, off=0.0):
    u = 0.5 + 0.5 * math.sin((t + off) * 2 * math.pi / period)
    return mix(a, b, smooth(u))


class BlessedIsTheMan(Episode):
    dur = 18.0
    cta = "Pray it with Ave – Catholic Prayer Lock"
    kicker = "PSALM 1  •  BLESSED IS THE MAN"
    headline = "Same road. Same mockers.\nOnly one kept walking."
    captions = [
        (cpdv("Psalms", 1, 1, "Blessed is the man who has not followed the counsel of the impious…"), "Psalm 1:1", 5.6),
        (cpdv("Psalms", 1, 4, "Not so the impious, not so. For they are like the dust that the wind casts along the face of the earth."),
         "Psalm 1:4", 8.0),
        (cpdv("Psalms", 1, 3, "And he will be like a tree that has been planted beside running waters, which will provide its fruit in its time…"),
         "Psalm 1:3", 9.0),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        soft_hill(cr, -160, 250, gy, h=70, slope=160)
        stream_bank(cr, ST0, ST1, gy, t)
        grow = prog(t, 8.4, 11.0) if i == 2 else 0.0
        fruit = prog(t, 11.0, 13.0) if i == 2 else 0.0
        if i == 2 and grow > 0:
            warm_glow(cr, TX - 40, gy - 120, 330, 0.75 * prog(t, 10.0, 12.0))
        fig_tree(cr, TX, gy, s=1.0, leaves=0.12 + 0.88 * grow, figs=fruit)
        for gx in (60, 330, 730, 1050):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))
        bench(cr, B0, B1, gy)

        # ---------- the scoffers ----------
        sx = [S1X, S2X]; sp = [None, None]; sface = [-1, -1]; jeer = [0.0, 0.0]
        for k in range(2):
            base = osc(t, s_jeer, s_laugh, 0.9, off=0.3 * k)
            sp[k] = mix(s_idle, base, prog(t, 1.4, 2.0))
            jeer[k] = prog(t, 1.6, 2.2)
        if i == 0:
            # they stand and beckon, then lead him away
            for k in range(2):
                if t >= SPLIT:
                    sp[k] = keyed([(SPLIT, osc(SPLIT, s_jeer, s_laugh, 0.9, off=0.3 * k)), (4.4, s_beckon), (4.8, s_up)], t)
                    jeer[k] = 1 - prog(t, 4.6, 5.0)
                if t >= 4.8:
                    xk, wa, _ = track(t, [(4.8 + 0.3 * k, sx[k]), (9.8 + 0.3 * k, -260 + 90 * k)])
                    sx[k] = xk
                    sp[k] = body(t + 0.2 * k, s_wave if k == 0 else s_up, wa, speed=1.3)
                    if k == 0:
                        sp[k]["rs"] = 110 + 15 * math.sin(t * 6); sp[k]["re"] = -60
        elif i == 1:
            if t >= 7.6:
                for k in range(2):
                    sp[k] = mix(sp[k], s_idle, 1.0)
                    sp[k] = keyed([(7.6, osc(7.6, s_jeer, s_laugh, 0.9, off=0.3 * k)), (8.3, w_cower)], t)
                    jeer[k] = 1 - prog(t, 7.6, 8.0)
        else:
            for k in range(2):
                if t >= 7.6:
                    sp[k] = keyed([(7.6, osc(7.6, s_jeer, s_laugh, 0.9, off=0.3 * k)), (8.4, s_idle)], t)
                    jeer[k] = 1 - prog(t, 7.6, 8.2)

        # ---------- the walker ----------
        wkeys = [(0.0, -140), (1.8, WX)]
        wk = [(0.0, w_stand), (1.8, w_stand), (2.4, w_listen)]
        wface = 1; seated = False
        laugh_w = 0.0
        scroll = None
        if i == 0:
            if t >= SPLIT:
                wk = [(SPLIT, w_listen), (4.3, w_nod), (5.2, w_nod), (5.6, w_stand)]
            if t >= 5.4:
                wface = -1
            wkeys += [(6.0, WX), (10.6, -160)]
        elif i == 1:
            wkeys += [(SPLIT, WX), (5.4, SX)]
            if t >= 5.4:
                seated = True
                wface = -1
                wk = [(5.4, w_stand), (6.1, w_sit), (6.4, w_point)]
                if t >= 6.4:
                    wk = [(6.4, osc(6.4, w_point, w_laugh, 0.9, off=0.6))]
                    laugh_w = prog(t, 6.4, 6.8) * (1 - prog(t, 7.6, 8.0))
                if t >= 7.6:
                    wk = [(7.6, osc(7.6, w_point, w_laugh, 0.9, off=0.6)), (8.3, w_cower)]
        else:
            if t >= SPLIT:
                wk = [(SPLIT, w_listen), (4.3, w_refuse), (5.0, w_refuse), (5.4, w_stand)]
            wkeys += [(5.2, WX), (7.4, RX)]
            if t >= 7.4:
                seated = True
                wk = [(7.4, w_stand), (8.1, r_sit), (9.4, r_read)]
                scroll = prog(t, 8.1, 8.8)
        wx, wwa, _ = track(t, wkeys)
        wp = keyed(wk, t)
        if wwa > 0.15 and not (seated and wwa < 0.4):
            walked = body(t, wp, wwa, speed=1.4)
            if t > 2.0:
                for k_ in ("rs", "re", "ls", "le", "head"):
                    walked[k_] = wp[k_]
            wp = walked

        # ---------- draw ----------
        Ss = []
        for k in range(2):
            Ss.append(draw_figure(cr, sx[k], gy, sp[k], s=1.0, face=sface[k], color=GREY))
        Wj = draw_figure(cr, wx, gy, wp, s=1.0, face=wface)
        for k in range(2):
            if jeer[k] > 0:
                scoffer_laugh(cr, Ss[k]["head"][0] - 16, Ss[k]["head"][1] + 4, t + 0.4 * k, jeer[k], face=-1)
        if laugh_w > 0:
            scoffer_laugh(cr, Wj["head"][0] - 16, Wj["head"][1] + 4, t + 0.2, laugh_w, face=-1)
        if scroll is not None and scroll > 0:
            hx = (Wj["rhand"][0] + Wj["lhand"][0]) / 2; hy = (Wj["rhand"][1] + Wj["lhand"][1]) / 2
            reading_scroll(cr, hx + 4, hy - 4, w=46, h=30, open_=scroll, ang=0.25)

        # the wind drives the scoffers' seat to dust
        if i == 1:
            wnd = prog(t, 7.4, 8.4)
            if wnd > 0:
                chaff(cr, 0, y0 + 150, PANEL_H - 160, t, amount=wnd, n=46)
                breeze(cr, (t * 300) % 1400 - 400, gy - 150, t, amount=0.8 * wnd, length=300)
                breeze(cr, ((t * 300) + 700) % 1400 - 400, gy - 80, t + 1, amount=0.8 * wnd, length=260)


OUTPUT_NAME = "day49b_blessed_is_the_man_psalm1"
