import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

PX = 420                  # the man who is wronged
NX = 610                  # his brother, waiting at his right
HIT = PX + 78             # where the brother's shove lands
GREY = (0.27, 0.26, 0.25)
FAR = (0.78, 0.75, 0.69)
C0, CP = 1.4, 1.12        # first shove, time between shoves
N_SEVEN = 7               # pebbles counted
EIGHTH = C0 + N_SEVEN * CP + 0.2   # the eighth time (~9.4s)

def slot(k):
    """Where pebble k lands: a neat row behind him."""
    return 372 - k * 21

# the wronged man
p_stand = pose("stand", head=-2)
p_stagger = pose("stand", lean=-16, head=-14, rs=-30, re=30, ls=-24, le=30)
p_forgive = pose("stand", head=8, lean=4, rs=62, re=-12, ls=-6, le=8)          # open hand, a nod
p_drop = pose("stand", head=10, lean=2, rs=14, re=10, ls=-8, le=4)              # lets a pebble fall behind him
p_shove = pose("stand", lean=16, head=-4, rs=92, re=-6, ls=84, le=-4)
p_fists = pose("stand", lean=8, head=-8, rs=55, re=95, ls=45, le=100)
p_arms = pose("stand", head=-6, lean=-3, rs=14, re=78, ls=10, le=82)          # arms folded
p_look_down = pose("stand", head=26, lean=6, rs=14, re=10, ls=8, le=10)
p_kick = pose("stand", lean=-6, head=14, lt=-40, lk=6, rs=40, re=10, ls=-30, le=10)
p_hug = pose("stand", rs=95, re=-55, ls=95, le=-60, lean=8, head=10)

# his brother
n_stand = pose("stand", head=0)
n_shove = pose("stand", lean=18, head=-4, rs=95, re=-6, ls=88, le=-4)
n_sorry = pose("stand", lean=10, head=30, rs=48, re=-26, ls=40, le=-20)        # head bowed, hands open
n_fall = ground_sit_pose(lean=-24, head=-10, rs=-20, re=20, ls=-14, le=20)
n_rise = pose("kneel", lean=10, head=0)
n_fists = pose("stand", lean=8, head=-8, rs=55, re=95, ls=45, le=100)
n_hug = pose("stand", rs=90, re=-60, ls=90, le=-55, lean=6, head=8)


class SeventyTimesSeven(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    kicker = "MATTHEW 18  •  SEVENTY TIMES SEVEN"
    headline = "Wronged again and again.\nWho stopped counting?"
    captions = [
        (cpdv("Romans", 12, 17, "Render to no one harm for harm…"), "Romans 12:17", 2.6),
        (cpdv("Matthew", 18, 21, "…“Lord, how many times shall my brother sin against me, and I forgive him? Even seven times?”"), "Matthew 18:21", 10.4),
        (cpdv("Matthew", 18, 22, "Jesus said to him: “I do not say to you, even seven times, but even seventy times seven times."), "Matthew 18:22", 11.4),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        hill_city(cr, 790, gy, w=300, h=100, color=FAR)
        sun(cr, 985, y0 + 70, r=22, rays=10, color=SOFT)
        for gx in (60, 250, 760):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        n_cycles = 1 if i == 0 else N_SEVEN
        shoves = [C0 + k * CP for k in range(n_cycles)]
        if i >= 1:
            shoves.append(EIGHTH)

        # ---------- the brother ----------
        nk = [(0.0, n_stand)]
        nkeys = [(0.0, NX)]
        for k, c in enumerate(shoves):
            nkeys += [(c, NX), (c + 0.28, HIT), (c + 0.62, NX)]
            nk += [(c, n_stand), (c + 0.24, n_shove), (c + 0.5, n_stand), (c + 0.66, n_sorry), (c + 0.98, n_sorry)]
            if not (i == 0 or c == shoves[-1]):
                nk += [(c + 1.08, n_stand)]
        nface = -1
        ndraw_y = gy
        if i == 0:
            # he gets shoved back, falls, gets up angry
            nk = [(0.0, n_stand), (C0, n_stand), (C0 + 0.24, n_shove), (C0 + 0.5, n_stand), (C0 + 0.66, n_sorry), (2.0, n_sorry)]
            nkeys = [(0.0, NX), (C0, NX), (C0 + 0.28, HIT), (C0 + 0.62, NX), (2.2, NX), (2.6, NX + 70)]
            if t >= 2.5:
                nk = [(2.5, n_sorry), (2.9, n_fall), (3.9, n_fall), (4.4, n_rise), (4.9, n_fists)]
                if t >= 6.8:
                    nk = [(6.8, n_fists), (7.2, p_arms)]
                    nface = 1
                nkeys = [(2.5, NX + 70), (6.8, NX + 70), (8.6, 900)]
        elif i == 1 and t >= EIGHTH + 1.0:
            nk = [(EIGHTH + 1.0, n_sorry), (12.0, n_sorry), (12.8, pose("stand", head=34, lean=8))]
        elif i == 2 and t >= EIGHTH + 1.0:
            nk = [(EIGHTH + 1.0, n_sorry), (12.0, n_sorry), (12.4, n_hug)]
            nkeys = [(EIGHTH + 1.0, NX), (12.0, NX), (12.4, NX - 18)]
        nx, nwa, _ = track(t, nkeys)
        np_ = keyed(nk, t)
        if i == 0 and 6.8 < t < 8.6:
            np_ = body(t, np_, nwa, speed=1.3)
        elif i == 0 and 4.9 <= t < 6.8:
            np_["lean"] += 2 * math.sin(t * 7)
        # the brother sits for the fall (the pose is a sitting one; lift it onto the ground)
        if i == 0 and 2.9 <= t < 4.4:
            ndraw_y = gy - 9

        # ---------- the wronged man ----------
        pk = [(0.0, p_stand)]
        pkeys = [(0.0, PX)]
        for k, c in enumerate(shoves):
            last = (c == shoves[-1] and i >= 1)
            pk += [(c + 0.22, p_stand), (c + 0.34, p_stagger), (c + 0.62, p_stand)]
            pkeys += [(c + 0.22, PX), (c + 0.4, PX - 22), (c + 0.8, PX)]
            if i >= 1 and not last:
                pk += [(c + 0.72, p_forgive), (c + 0.9, p_drop), (c + 1.05, p_stand)]
        pface = 1
        pebbles = []                          # (k, time it lands)
        if i >= 1:
            for k in range(N_SEVEN):
                pebbles.append((k, shoves[k] + 0.9))
        scatter = 0.0
        if i == 0:
            c = C0
            pk = [(0.0, p_stand), (c + 0.22, p_stand), (c + 0.34, p_stagger), (c + 0.62, p_stand),
                  (2.2, p_stand), (2.5, p_shove), (2.9, p_stand), (4.4, p_stand), (4.9, p_fists)]
            pkeys = [(0.0, PX), (c + 0.22, PX), (c + 0.4, PX - 22), (c + 0.8, PX), (2.2, PX), (2.5, PX + 40), (2.9, PX + 30)]
            if t >= 6.8:
                pk = [(6.8, p_fists), (7.2, p_arms)]
                pface = -1
                pkeys = [(6.8, PX + 30), (8.6, 170)]
        elif i == 1 and t >= EIGHTH + 0.8:
            # he counts his seven, folds his arms and walks away
            pk = [(EIGHTH + 0.8, p_stand), (EIGHTH + 1.3, p_look_down), (10.6, p_look_down), (11.0, p_arms)]
            if t >= EIGHTH + 1.1:
                pface = -1
            pkeys = [(11.2, PX), (14.6, -140)]
        elif i == 2 and t >= EIGHTH + 0.8:
            # he looks at the count, kicks it away, and embraces his brother
            pk = [(EIGHTH + 0.8, p_stand), (EIGHTH + 1.3, p_look_down), (10.6, p_look_down), (10.85, p_kick),
                  (11.1, p_stand), (11.4, p_stand), (12.2, p_hug)]
            pface = -1 if t < 11.3 else 1
            pkeys = [(11.3, PX), (12.2, NX - 82)]
            scatter = prog(t, 10.75, 11.6)
        px, pwa, _ = track(t, pkeys)
        pp = keyed(pk, t)
        if pwa > 0.15 and ((i == 0 and t > 6.8) or (i == 1 and t > 11.2) or (i == 2 and 11.3 < t < 12.2)):
            pp = body(t, pp, pwa, speed=1.3)
            if i != 2:
                for key in ("rs", "re", "ls", "le", "head"):
                    pp[key] = keyed(pk, t)[key]

        # ---------- draw (the one embracing on top) ----------
        hugging = i == 2 and t >= 11.9
        warm_glow(cr, (px + nx) / 2, gy - 120, 340, 0.8 * prog(t, 12.0, 13.2) if i == 2 else 0.0)
        N = draw_figure(cr, nx, ndraw_y, np_, s=0.98, face=nface, color=GREY)
        P = draw_figure(cr, px, gy, pp, s=1.0, face=pface)

        # shouting at each other
        if i == 0 and 4.9 <= t < 6.8:
            a = prog(t, 4.9, 5.2) * (1 - prog(t, 6.4, 6.8))
            cry_lines(cr, P["head"][0] + 8, P["head"][1], face=1, amount=a, t=t)
            cry_lines(cr, N["head"][0] - 8, N["head"][1], face=-1, amount=a, t=t + 0.5)

        # ---------- the pebbles he counts ----------
        for k, tl in pebbles:
            t0 = tl - 0.22
            if t < t0:
                continue
            sx, sy = slot(k), gy - 6
            if t < tl:
                u = prog(t, t0, tl)
                hx, hy = P["lhand"]
                x, y = lerp(hx, sx, u), lerp(hy, sy, u) - 30 * math.sin(math.pi * u)
            else:
                x, y = sx, sy
            alpha = 1.0
            if scatter > 0:
                x -= scatter * (180 + 40 * k)
                y -= 70 * math.sin(math.pi * min(1, scatter * 1.3)) * (0.6 + 0.1 * k)
                alpha = 1 - prog(scatter, 0.6, 1.0)
            if alpha > 0:
                pebble(cr, x, y, r=8, color=tuple(lerp(BG[j], INK[j], alpha) for j in range(3)))


OUTPUT_NAME = "day47b_seventy_times_seven_matthew18"
