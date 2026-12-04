import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

JX = 300                  # Jesus, facing right
FX = 430                  # the father, kneeling at his feet
MX = 565                  # where the messenger stops
H0, H1 = 750, 1062        # the house (cutaway, door in its left wall)
MAT = (800, 930)
GX = 840                  # the girl's hip on the mat
GREY = (0.42, 0.40, 0.38)
DEAD = (0.60, 0.57, 0.53)
FAR = (0.78, 0.75, 0.69)
SPLIT = 4.0

lying = dict(BASE, lt=90, lk=0, rt=90, rk=0, lean=-90, head=0, ls=90, le=0, rs=90, re=0)
sit_up = dict(BASE, lt=90, lk=0, rt=88, rk=0, lean=0, head=-6, ls=40, le=30, rs=70, re=-10)
g_stand = pose("stand", head=-4)
g_hug = pose("stand", rs=75, re=-70, ls=70, le=-70, lean=6, head=-8)

f_beg = pose("kneel", head=-14, lean=6, rs=70, re=-20, ls=40, le=30)
f_beg2 = pose("kneel", head=-6, lean=12, rs=80, re=-40, ls=50, le=10)
f_hear = pose("kneel", head=-4, lean=2, rs=40, re=20, ls=30, le=20)
f_droop = pose("kneel", head=36, lean=26, rs=14, re=20, ls=8, le=20)
f_up = pose("kneel", head=-22, lean=0, rs=30, re=30, ls=20, le=30)
f_walk = pose("stand", head=26, lean=8)
f_stand = pose("stand", head=-6)
f_mourn = pose("kneel", head=34, lean=28, rs=60, re=110, ls=56, le=116)
f_hug = pose("kneel", head=-6, lean=4, lt=95, lk=95, rs=75, re=-70, ls=70, le=-70)

j_stand = pose("stand", head=6)
j_touch = pose("reach", rs=80, re=12, lean=10, head=12)
j_lead = pose("stand", head=0, rs=30, re=20)
j_take = pose("reach", rs=58, re=-6, lean=30, head=24, lt=12, rt=-14)
j_rise = pose("reach", rs=74, re=-14, lean=12, head=6)

m_shake = pose("stand", head=22, lean=6, rs=40, re=-40, ls=20, le=30)


def walking(t, base, wa, speed=1.2, amp=20):
    if wa <= 0: return dict(base)
    w = walk(t, speed=speed, amp=amp); p = dict(base)
    for k in ("lt", "rt", "lk", "rk"):
        p[k] = lerp(base[k], w[k], wa)
    return p


class JairusDaughter(Episode):
    dur = 18.0
    cta = "Start your day with Ave Missal"
    kicker = "MARK 5  •  JAIRUS' DAUGHTER"
    headline = "“Your daughter is dead.”\nOnly one kept believing."
    captions = [
        (cpdv("Mark", 5, 35, "“Your daughter is dead. Why trouble the Teacher any further?”"), "Mark 5:35", 4.4),
        (cpdv("Mark", 5, 36, "…“Do not be afraid. You need only believe.”"), "Mark 5:36", 5.2),
        (cpdv("Mark", 5, 41, "And taking the girl by the hand, he said to her, … “Little girl, (I say to you) arise.”"), "Mark 5:41", 10.0),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        hill_city(cr, 90, gy, w=260, h=80, color=FAR)
        for gx in (60, 230, 520, 700):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))
        if i == 2:
            warm_glow(cr, 880, gy - 80, 280, prog(t, 10.2, 11.4))
        cutaway_house(cr, H0, H1, gy, h=215, door=(H0, H0 + 12), door_h=192)
        sleeping_mat(cr, MAT[0], MAT[1], gy, h=8, pillow="right")

        # ---------- the girl ----------
        alive = prog(t, 10.4, 11.2) if i == 2 else 0.0
        col = tuple(lerp(DEAD[k], INK[k], alive) for k in range(3))
        gx, gg, gp, gface = GX, gy - 10, lying, -1
        if i == 2 and t >= 10.4:
            if t < 11.8:
                gp = keyed([(10.4, lying), (11.2, sit_up)], t)
            elif t < 12.4:
                gp = keyed([(11.8, sit_up), (12.4, g_stand)], t); gg = lerp(gy - 10, gy, prog(t, 11.8, 12.4))
            else:
                gg = gy
                gx, gwa, _ = track(t, [(12.4, GX), (13.2, 805)])
                gp = walking(t, keyed([(12.4, g_stand), (13.0, g_stand), (13.4, g_hug)], t), gwa, speed=1.6, amp=22)
        draw_figure(cr, gx, gg, gp, s=0.68, face=gface, color=col)

        # ---------- the messenger ----------
        mx, mwa, _ = track(t, [(1.4, H0 + 60), (3.4, MX)])
        mface = -1; mp = run(t) if mwa > 0.2 else m_shake
        if 3.4 <= t:
            mp = dict(m_shake, head=22 + 10 * math.sin(t * 9) * (1 - prog(t, 4.6, 5.2)))
        if i == 0 and t >= 6.0:
            mx, mwa, _ = track(t, [(6.4, MX), (9.0, 650)])
            mface = 1; mp = walking(t, pose("stand", head=26, lean=6), mwa)
        if i >= 1 and t >= 6.0:
            mx, mwa, _ = track(t, [(6.4, MX), (8.6, 1024)])
            mface = 1 if t < 8.8 else -1
            mp = walking(t, pose("stand", head=10), mwa)
        if mwa > 0.2 and t < 3.4:
            mp = run(t)
        draw_figure(cr, mx, gy, mp, s=0.95, face=mface, color=GREY)

        # ---------- Jesus ----------
        jx = JX; jface = 1
        jk = [(0.0, j_stand)]
        if i >= 1:
            jk = [(0.0, j_stand), (SPLIT, j_stand), (4.6, j_touch), (6.2, j_touch), (6.7, j_lead)]
            if i == 1:
                jkeys = [(4.0, JX), (4.6, FX - 62), (6.8, FX - 62), (10.8, 590)]
                jk += [(10.8, j_lead), (11.4, dict(j_touch, head=4))]
            else:
                jkeys = [(4.0, JX), (4.6, FX - 62), (6.6, FX - 62), (9.4, 958)]
                if t >= 9.4:
                    jface = -1
                jk += [(9.4, j_lead), (9.9, j_take), (10.6, j_take), (11.6, j_rise), (12.6, j_rise), (13.4, pose("stand", head=8, rs=30, re=30))]
            jx, jwa, _ = track(t, jkeys)
            jp = body(t, keyed(jk, t), jwa, speed=1.3)
            if jwa > 0.15:
                p0 = keyed(jk, t)
                for k_ in ("rs", "re", "ls", "le", "head"):
                    jp[k_] = p0[k_]
        else:
            jk = [(0.0, j_stand), (SPLIT, j_stand), (5.2, pose("stand", head=10, rs=40, re=-10))]
            jp = keyed(jk, t)
        draw_figure(cr, jx, gy, jp, s=1.05, face=jface, prop="robe")

        # ---------- the father ----------
        fx = FX; fface = -1
        u = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.2)
        fk = [(0.0, mix(f_beg, f_beg2, smooth(u)))]
        if t >= 3.4:
            fk = [(3.4, mix(f_beg, f_beg2, smooth(0.5 + 0.5 * math.sin(3.4 * 2 * math.pi / 1.2)))), (3.9, f_hear)]
        fwa = 0.0; sh = 0.0
        if i == 0:
            if t >= 4.0:
                fk = [(4.0, f_hear), (4.6, f_droop), (5.6, f_droop), (6.2, f_walk)]
            if t >= 6.0:
                fface = 1
            fx, fwa, _ = track(t, [(6.2, FX), (9.6, 790)])
            if t >= 9.6:
                fk = [(9.6, f_walk), (10.2, f_mourn)]
        else:
            if t >= 4.0:
                fk = [(4.0, f_hear), (4.6, f_droop), (5.3, f_droop), (5.9, f_up), (6.6, f_up), (7.1, f_stand)]
                sh = tremble(t, 1.0) * (1 - prog(t, 5.2, 5.8)) if t < 5.8 else 0.0
            if t >= 7.0:
                fface = 1
            if i == 1:
                fx, fwa, _ = track(t, [(7.0, FX), (10.8, 680)])
                if t >= 10.8:
                    fface = -1
                    fk = [(10.8, f_stand), (11.4, pose("stand", head=-14))]
            else:
                fx, fwa, _ = track(t, [(6.8, FX), (9.2, 760)])
                if t >= 9.2:
                    fk = [(9.2, f_stand), (9.6, pose("stand", head=14))]
                if t >= 12.6:
                    fk = [(12.6, pose("stand", head=14)), (13.3, f_hug)]
        fp = walking(t, keyed(fk, t), fwa, speed=1.3 if i else 0.9)
        FJ = draw_figure(cr, fx + sh, gy, fp, s=1.0, face=fface)
        if i == 0 and t >= 10.2:
            tears(cr, FJ["head"][0] + 10, FJ["head"][1] + 12, t, prog(t, 10.2, 10.8), face=1)
        if i == 1:
            warm_glow(cr, (fx + jx) / 2, gy - 150, 260, 0.6 * prog(t, 10.8, 12.0))


OUTPUT_NAME = "day50b_jairus_daughter_mark5"
