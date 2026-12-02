import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

H0, H1, HH, SL = 360, 1110, 112, 220     # the hill: from x H0 to H1, height HH, slopes SL wide
CX = 770                                  # the cross on the hilltop
LAY = 712                                 # where the load is laid down, at the foot of the cross

BENT = pose("stand", lean=34, head=12, rs=20, re=110, ls=15, le=115)       # bent under the load, hands on the straps
STAGGER = pose("stand", lean=42, head=24, rs=20, re=110, ls=15, le=115)
CRUSHED = pose("kneel", lean=62, head=34, rs=30, re=10, ls=24, le=12)      # down on his knees under it
PULL = pose("stand", lean=40, head=8, rs=-34, re=-6, ls=-30, le=-8)        # dragging a rope behind him
PULL_REST = pose("stand", lean=30, head=24, rs=-24, re=-4, ls=-20, le=-6)
KNEEL = pose("kneel", lean=30, head=20, rs=50, re=20, ls=40, le=20)
KNEEL_UP = pose("kneel", lean=4, head=-12, rs=40, re=10, ls=32, le=10)
UPRIGHT = pose("stand", head=-6)
JOY = pose("joy")
LIGHT = pose("stand", head=-10, lean=-2, rs=20, re=10, ls=14, le=10)


def gyx(x, gy):
    return rock_y(x, H0, H1, gy, HH, SL)


class CastYourCares(Episode):
    dur = 18.0
    cta = "Start your day with Ave Missal"
    kicker = "1 PETER 5  •  CAST YOUR CARES"
    headline = "Same heavy load, same hill.\nOnly one set it down."
    captions = [
        (cpdv("Psalms", 37, 5, "…they have been like a heavy burden weighing upon me."), "Psalm 37:5", 6.6),
        (cpdv("Psalms", 37, 7, "…I have been bent down, even to the end."), "Psalm 37:7", 8.0),
        (cpdv("I Peter", 5, 7, "Cast all your cares upon him, for he takes care of you."), "1 Peter 5:7", 9.2),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        glow = prog(t, 9.2, 10.6) if i == 2 else 0.0
        sun(cr, 985, y0 + 75, r=20, rays=10, color=SOFT)
        soft_hill(cr, H0, H1, gy, h=HH, slope=SL)
        top = gy - HH
        cross(cr, CX, top, h=150, glow=glow)
        for gx in (90, 240, 330):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        # ---------- shared start: he trudges toward the hill, bent under the load ----------
        keys = [(0.0, -70), (3.6, 300)]
        pk = [(0.0, BENT)]
        load = "back"                       # back / ground / laid
        lx = ly = None                      # the load's position when it is not on his back
        bounce = 0.0
        walk_speed = 0.9
        if i == 0:
            keys += [(6.0, 445)]
            pk = [(0.0, BENT), (5.2, BENT), (5.7, STAGGER), (6.0, STAGGER), (6.8, CRUSHED)]
        elif i == 1:
            # it slides off; he drags it up by a rope, a little at a time
            keys += [(4.0, 330), (5.6, 330)]
            for k, (a, b) in enumerate([(5.6, 6.6), (7.4, 8.4), (9.4, 10.4), (11.4, 12.4), (13.4, 14.2)]):
                keys += [(b, 368 + 38 * k), ((a + 1.8) if k < 4 else 15.0, 368 + 38 * k)]
            pk = [(0.0, BENT), (3.6, BENT), (4.0, BENT), (4.6, pose("stand", lean=20, head=20)), (5.6, PULL)]
        else:
            keys += [(8.0, 650), (11.6, 650), (14.6, 1010)]
            pk = [(0.0, BENT), (7.6, BENT), (8.6, KNEEL), (9.6, KNEEL), (10.2, KNEEL_UP), (10.8, UPRIGHT),
                  (11.2, JOY), (11.9, JOY), (12.3, LIGHT)]
        x, wa, _ = track(t, keys)
        p = keyed(pk, t)
        if i == 1 and t > 5.6:
            # strain while pulling, slump while resting
            p = mix(PULL_REST, PULL, clamp(wa * 1.6))
        if wa > 0.08:
            sp = 1.6 if (i == 2 and t > 11.6) else walk_speed
            w = body(t, p, wa, speed=sp)
            for k_ in ("rs", "re", "ls", "le", "lean", "head"):
                w[k_] = p[k_]
            p = w
        if i == 2 and t > 12.3 and wa > 0.2:
            bounce = 5 * abs(math.sin(t * 2 * math.pi * 1.6))
        g = gyx(x, gy)
        if i == 0 and t > 6.8:
            p["lean"] += 1.5 * math.sin(t * 1.6)          # heavy breathing under it

        # where the load goes
        if i == 1 and t >= 4.0:
            load = "ground"
            if t >= 4.8:
                lx = x - 128
        elif i == 2 and t >= 8.8:
            load = "laid"

        J = draw_figure(cr, x, g - bounce, p, s=1.0, face=1)
        sx, sy = J["sh"]
        bw, bh = 64, 60
        back_x, back_y = sx - 72, sy - 26
        if load == "back":
            burden(cr, back_x, back_y, w=bw, h=bh)
            draw_figure(cr, x, g - bounce, p, s=1.0, face=1)
        elif load == "ground":
            # slides off his back and lands behind him
            u = prog(t, 4.0, 4.8)
            gx = x - 128 if lx is None else lx
            tx, ty = gx, gyx(gx + bw / 2, gy) - bh
            bx = lerp(back_x, tx, u); by = lerp(back_y, ty, u * u)
            burden(cr, bx, by, w=bw, h=bh)
            if t > 5.3:
                hx, hy = J["rhand"]
                rope(cr, hx, hy, bx + bw, by + 18, sag=0)
        elif load == "laid":
            # lifted off his back and set down at the foot of the cross
            u = prog(t, 8.8, 9.6)
            tx, ty = LAY - bw / 2, top - bh
            bx = lerp(back_x, tx, u); by = lerp(back_y, ty, u) - 50 * math.sin(math.pi * u)
            burden(cr, bx, by, w=bw, h=bh)
            if u < 1:
                draw_figure(cr, x, g, p, s=1.0, face=1)
        if i == 2:
            warm_glow(cr, x, g - 110, 200, 0.5 * glow * (1 - prog(t, 13.0, 15.0)) + 0.3 * glow)


OUTPUT_NAME = "day48b_cast_your_cares_1peter5"
