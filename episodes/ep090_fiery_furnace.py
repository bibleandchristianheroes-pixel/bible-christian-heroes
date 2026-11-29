import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

SX = 105                     # the golden statue
F0, F1, FH = 730, 1046, 220  # the furnace (cutaway)
MEN = (420, 485, 550)        # Shadrach, Meshach, Abednego, facing the statue
INSIDE = (800, 862, 924)     # where they land inside the fire
WALK_TO = (772, 834, 896)    # walking in the midst of the fire (panel 3)
FOURTH = (1000, 960)         # the fourth, like a son of God
BOWERS = (215, 290)
FAR = (0.42, 0.40, 0.37)
LIGHT = (1.0, 0.93, 0.70)

stand_firm = pose("stand", head=-4, rs=6, re=8, ls=4, le=8)
turn_away = pose("stand", head=10, rs=6, re=8, ls=4, le=8)
bound = pose("stand", head=14, lean=4, rs=-24, re=-40, ls=-20, le=-44)      # hands tied behind the back
praise = pose("stand", head=-16, lean=-4, rs=150, re=10, ls=140, le=12)
prostrate = pose("kneel", lean=50, head=28, rs=62, re=16, ls=56, le=18)
s_walk = pose("stand", head=2)
s_push = pose("stand", rs=88, re=-2, ls=80, le=0, lean=16)
s_recoil = pose("stand", lean=-16, head=-14, rs=120, re=40, ls=110, le=40)
son = pose("stand", head=-6, rs=60, re=-10, ls=34, le=10)


class FieryFurnace(Episode):
    dur = 18.0
    cta = "Pray it with Ave – Catholic Prayer Lock"
    kicker = "DANIEL 3  •  THE FIERY FURNACE"
    headline = "Bow down, or burn.\nThree men stayed standing."
    captions = [
        (cpdv("Daniel", 3, 18, "But even if he will not, let it be known to you, O king, that we will not worship your gods…"), "Daniel 3:18", 2.8),
        (cpdv("Daniel", 3, 21, "And immediately these men were bound… were cast into the middle of the furnace of burning fire."), "Daniel 3:21", 7.6),
        (cpdv("Daniel", 3, 92, "Behold, I see four men unbound and walking in the midst of the fire, and no harm is in them…"), "Daniel 3:92", 10.6),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        flare = prog(t, 7.9, 8.4) * (1 - 0.5 * prog(t, 9.2, 10.4)) if i >= 1 else 0.0
        calm = prog(t, 10.0, 11.2) if i == 2 else 0.0
        heat = 0.55 + 0.45 * flare - 0.35 * calm
        furnace_back(cr, F0, F1, gy, FH, t, heat=heat)
        gold_statue(cr, SX, gy, h=188)

        # ---------- the crowd bows to the image ----------
        bow = prog(t, 1.2, 2.0)
        for k, bx in enumerate(BOWERS):
            p = keyed([(0, pose("stand", head=-4)), (1.0 + 0.2 * k, pose("stand", head=-4)), (1.8 + 0.2 * k, prostrate)], t)
            draw_figure(cr, bx, gy, p, s=0.9, face=-1, color=FAR)

        # ---------- the fourth, in the fire (panel 3) ----------
        if i == 2:
            a = prog(t, 9.6, 10.6)
            fx, fwa, _ = track(t, [(11.0, FOURTH[0]), (14.2, FOURTH[1])])
            warm_glow(cr, fx, gy - 120, 260, a)
            G = ghost_joints(fx, gy, son, s=1.0, face=-1)
            light_rays(cr, G["head"][0], G["head"][1], 0.7 * a, r0=24, r1=46, n=12, t=t)
            if a > 0.01:
                cr.push_group()
                draw_figure(cr, fx, gy, body(t, son, fwa, speed=1.1), s=1.0, face=-1, color=LIGHT, prop="robe")
                cr.pop_group_to_source(); cr.paint_with_alpha(a)

        # ---------- soldiers (panels 2, 3) ----------
        if i >= 1 and 4.2 < t < 12.6:
            for k, (sx0, sx1) in enumerate(((-90, 360), (-170, 300))):
                sx, swa, _ = track(t, [(4.4, sx0), (5.8, sx1), (6.8, sx1), (7.9, sx1 + 300 - 40 * k), (8.6, sx1 + 300 - 40 * k), (9.0, sx1 + 250 - 40 * k), (12.4, sx0 - 60)])
                sface = -1 if t > 8.5 else 1
                sk = [(4.4, s_walk), (7.4, s_walk), (7.8, s_push), (8.2, s_push), (8.5, s_recoil), (9.2, s_recoil), (9.8, s_walk)]
                sp = body(t, keyed(sk, t), swa, speed=1.5)
                Jg = ghost_joints(sx, gy, sp, s=0.97, face=sface)
                cr.save(); cr.rectangle(0, y0, W, gy - y0 - 3); cr.clip()
                cape(cr, Jg, face=sface, s=0.97); cr.restore()
                J = draw_figure(cr, sx, gy, sp, s=0.97, face=sface)
                soldier_helmet(cr, J, s=0.97, face=sface)

        # ---------- Shadrach, Meshach and Abednego ----------
        tied = prog(t, 6.0, 6.6) if i >= 1 else 0.0
        untie = prog(t, 10.2, 10.9) if i == 2 else 0.0
        joints = []
        for k, mx0 in enumerate(MEN):
            mx, mwa, face = mx0, 0.0, -1
            p = keyed([(0, stand_firm), (2.0, stand_firm), (2.6, turn_away)], t)
            if i == 0:
                p = keyed([(0, stand_firm), (2.0, stand_firm), (2.6, turn_away), (5.0, turn_away), (5.6, stand_firm)], t)
            if i >= 1 and t >= 5.8:
                p = keyed([(5.8, turn_away), (6.4, bound)], t)
                face = -1 if t < 6.7 else 1
                mx, mwa, _ = track(t, [(6.8, mx0), (8.0, INSIDE[k])])
                p = body(t, p, mwa, speed=1.5)
                if t >= 8.0:
                    p = keyed([(8.0, bound), (8.4, pose("stand", head=24, lean=10, rs=-24, re=-40, ls=-20, le=-44))], t)
                if i == 2 and t >= 10.2:
                    mx, mwa, _ = track(t, [(11.0, INSIDE[k]), (14.2, WALK_TO[k])])
                    p = keyed([(10.2, pose("stand", head=24, lean=10, rs=-24, re=-40, ls=-20, le=-44)), (10.9, pose("stand", head=-4)),
                               (11.6, pose("stand", head=-6))], t)
                    face = -1 if t > 10.6 else 1
                    p = body(t, p, mwa, speed=1.1)
                    if t >= 14.2:
                        p = keyed([(14.2, pose("stand", head=-6)), (14.9, praise)], t)
            joints.append(draw_figure(cr, mx, gy, p, s=0.95, face=face))
        if tied > 0 and untie < 1:
            pts = [(J["hip"][0], J["hip"][1] - 22 + 70 * untie) for J in joints]
            cr.set_source_rgba(0.55, 0.42, 0.28, tied * (1 - untie)); cr.set_line_width(4)
            for (ax, ay) in pts:
                cr.move_to(ax - 13, ay - 3); cr.line_to(ax + 13, ay + 3); cr.stroke()
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                cr.move_to(ax + 10, ay); cr.curve_to(ax + 30, ay + 10, bx - 30, by + 10, bx - 10, by); cr.stroke()

        furnace_front(cr, F0, F1, gy, FH, t, heat=heat)


OUTPUT_NAME = "day45b_fiery_furnace_daniel3"
