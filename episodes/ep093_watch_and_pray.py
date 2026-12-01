import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

DX = 300                 # the disciple's hips (sitting under the olive tree)
LAMP_X = 440             # his lamp, on the ground in front of him
LIE_FEET = 400           # his feet when he lies down (head to the left)
JX = 800                 # Jesus, kneeling at the rock
ROCK = (850, 1060)
STOP = 560               # where Jesus stops when he comes back to them

# the disciple
d_sit = ground_sit_pose(lean=-2, head=-6, rs=25, re=45, ls=20, le=40)
d_nod = ground_sit_pose(lean=14, head=40, rs=18, re=30, ls=14, le=30)
d_slump = ground_sit_pose(lean=26, head=50, rs=10, re=20, ls=8, le=20)
d_jolt = ground_sit_pose(lean=-8, head=-14, rs=40, re=40, ls=30, le=40)
d_lie_down = ground_sit_pose(lean=-60, head=-10, rs=20, re=20, ls=20, le=20)
d_kneel = pose("kneel", lean=6, head=-4, rs=60, re=40, ls=40, le=30)
d_pray = pose("kneel", lean=2, head=-14, rs=128, re=-6, ls=120, le=-6)       # hands lifted, eyes up
sleep_pose = pose("lie", ls=4, le=4, rs=7, re=4, head=0)

# Jesus
j_pray = pose("kneel", lean=10, head=-16, rs=135, re=-12, ls=126, le=-10)
j_rise = pose("kneel", lean=10, head=6)
j_stand = pose("stand", head=8)
j_sorrow = pose("stand", head=14, lean=4, rs=48, re=-12, ls=40, le=-8)        # open hands over the sleeper
j_wake = pose("stand", head=6, lean=6, rs=80, re=-30, ls=20, le=20)           # "Be vigilant and pray"


def breathe(t, k=0.0):
    return 2.5 * math.sin(t * 1.7 + k)


class WatchAndPray(Episode):
    dur = 18.0
    cta = "Pray it with Ave – Catholic Prayer Lock"
    caption_bg = True
    kicker = "MATTHEW 26  •  WATCH AND PRAY"
    headline = "Jesus asked them to keep watch.\nOnly one stayed awake."
    captions = [
        (cpdv("Matthew", 26, 40, "…found them sleeping. And he said to Peter: “So, were you not able to keep vigil with me for one hour?"), "Matthew 26:40", 9.8),
        (cpdv("Matthew", 26, 41, "…Indeed, the spirit is willing, but the flesh is weak."), "Matthew 26:41", 12.4),
        (cpdv("Matthew", 26, 41, "Be vigilant and pray, so that you may not enter into temptation."), "Matthew 26:41", 6.4),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        olive_tree(cr, 150, gy, h=170, s=1.3)
        olive_tree(cr, 660, gy, h=150, s=1.0, color=(0.30, 0.29, 0.27))
        rock_mound(cr, ROCK[0], ROCK[1], gy, h=46, slope=70)

        # ---------- how bright his lamp burns ----------
        if i == 0:
            lit = 1 - prog(t, 5.0, 6.4)
        elif i == 1:
            lit = 1 - 0.5 * prog(t, 7.0, 8.0)
        else:
            lit = 1.0
        fx, fy = lamp(cr, LAMP_X, gy, lit=max(lit, 0.0), flicker=t)

        # ---------- Jesus ----------
        jx, jface, jsit = JX, 1, True
        jp = dict(j_pray); jp["head"] += 2 * math.sin(t * 0.9)
        if i in (0, 1) and t >= 8.0:
            # he rises and comes back to find them
            if t < 8.6:
                jp = keyed([(8.0, j_pray), (8.6, j_rise)], t)
            else:
                jsit = False
                keys = [(8.8, JX), (10.0, STOP)]
                if i == 1:
                    keys += [(12.6, STOP), (14.4, JX)]
                jx, wa, d = track(t, keys)
                jface = -1 if (t < 12.6 or i == 0) else 1
                if i == 0:
                    jk = [(8.6, j_stand), (10.0, j_stand), (10.5, j_sorrow)]
                else:
                    jk = [(8.6, j_stand), (10.0, j_stand), (10.4, j_wake), (11.6, j_wake), (12.2, j_stand)]
                jp = body(t, keyed(jk, t), wa, speed=1.3)
                if i == 1 and t >= 14.4:
                    jsit = True
                    jp = keyed([(14.4, j_rise), (15.0, j_pray)], t)
        draw_figure(cr, jx, gy, jp, s=1.0, face=jface, prop="robe")

        # ---------- the disciple ----------
        J = None
        if i == 0:
            if t < 3.8:
                dk = [(0, d_sit), (1.6, d_sit), (2.4, d_nod), (3.2, d_slump), (3.8, d_lie_down)]
                J = draw_figure(cr, DX, gy - 9, keyed(dk, t), s=1.0, face=1, prop="robe")
            else:
                sp = dict(sleep_pose); sp["lean"] = breathe(t)
                J = draw_rotated(cr, LIE_FEET, gy, -90, sp, s=1.0, lift=19)
        elif i == 1:
            dk = [(0, d_sit), (1.6, d_sit), (2.4, d_nod), (2.9, d_nod), (3.1, d_jolt), (3.8, d_sit),
                  (4.8, d_sit), (5.6, d_nod), (6.0, d_nod), (6.2, d_jolt), (6.9, d_sit),
                  (7.4, d_nod), (8.2, d_slump), (10.0, d_slump), (10.3, d_jolt), (11.6, d_jolt),
                  (12.0, d_sit), (12.8, d_nod), (13.6, d_slump)]
            dp = keyed(dk, t)
            shake = tremble(t, max(prog(t, 3.0, 3.2) * (1 - prog(t, 3.4, 3.8)),
                                   prog(t, 6.1, 6.3) * (1 - prog(t, 6.5, 6.9)),
                                   prog(t, 10.2, 10.4) * (1 - prog(t, 10.7, 11.0))))
            if 8.2 < t < 10.0 or t > 13.6:
                dp["head"] += 2 * math.sin(t * 1.7)
            J = draw_figure(cr, DX + shake, gy - 9, dp, s=1.0, face=1, prop="robe")
        else:
            if t < 4.4:
                dk = [(0, d_sit), (1.6, d_sit), (2.4, d_nod), (2.9, d_nod), (3.1, d_jolt), (3.8, d_jolt), (4.4, d_jolt)]
                shake = tremble(t, prog(t, 3.0, 3.2) * (1 - prog(t, 3.4, 3.8)))
                J = draw_figure(cr, DX + shake, gy - 9, keyed(dk, t), s=1.0, face=1, prop="robe")
            else:
                # he gets up onto his knees, and prays
                u = prog(t, 4.4, 5.2)
                dp = keyed([(4.4, d_jolt), (5.2, d_kneel), (5.8, d_kneel), (6.4, d_pray)], t)
                if t > 6.4:
                    dp["head"] += 1.5 * math.sin(t * 1.1)
                J = draw_figure(cr, DX + 30 * u, gy - 9 * (1 - u), dp, s=1.0, face=1, prop="robe")

        # ---------- night ----------
        watch = prog(t, 6.4, 8.4) if i == 2 else 0.0
        lights = [(fx, fy, 420, 0.70 * lit), (fx, fy, 220, 1.0 * lit),
                  (DX, gy - 80, 300, 0.45), (JX + 20, gy - 110, 280, 0.75)]
        if i in (0, 1) and t > 8.6:
            lights.append((STOP, gy - 100, 240, 0.55 * prog(t, 8.6, 10.0)))
        if watch > 0:
            lights.append((DX + 40, gy - 110, 300, watch))
        darkness(cr, y0, PANEL_H, 0.86, lights)
        crescent_moon(cr, 985, y0 + 75, r=24, alpha=0.9)
        if lit > 0:
            warm_glow(cr, fx, fy, 100, (0.6 + 0.08 * math.sin(t * 9)) * lit)
        if watch > 0:
            warm_glow(cr, DX + 40, gy - 150, 230, 0.7 * watch)


OUTPUT_NAME = "day47a_watch_and_pray_matthew26"
