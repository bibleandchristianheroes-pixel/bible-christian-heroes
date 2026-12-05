import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

TREE = 505               # juniper trunk
SX = 545                 # Elijah's hips when he sits with his back to the trunk
FEET = 631               # his feet when he lies down (head to the left, under the tree)
AX = 372                 # the angel, kneeling at his head
BREAD = (652, None)
JAR_X = 700
HOREB = 935              # where he stops, at the foot of the mountain
FAR = (0.80, 0.77, 0.71)
DUNE = (0.86, 0.83, 0.77)

tired = dict(BASE, lean=18, head=24)
sit_up = ground_sit_pose(lean=-4, head=8, rs=25, re=45, ls=20, le=40)
sit_lookup = ground_sit_pose(lean=-6, head=-10, rs=30, re=40, ls=20, le=40)
sit_despair = ground_sit_pose(lean=22, head=40, ls=150, le=150, rs=150, re=150)
sit_back = ground_sit_pose(lean=-60, head=-10, rs=20, re=20, ls=20, le=20)
sit_take = ground_sit_pose(lean=40, head=16, rs=52, re=-6, ls=20, le=40)
sit_eat = ground_sit_pose(lean=2, head=-4, rs=150, re=150, ls=20, le=40)
sit_chew = ground_sit_pose(lean=2, head=-2, rs=110, re=120, ls=20, le=40)
sleep_pose = pose("lie", ls=4, le=4, rs=7, re=4, head=0)
stand_up = pose("stand", head=-12)
stride = dict(BASE, lean=4, head=-8)

a_kneel = pose("kneel", lean=10, head=10, rs=50, re=30, ls=40, le=30)
a_touch = pose("kneel", lean=26, head=24, rs=96, re=4, ls=40, le=30)


def breathe(t, k=0.0):
    return 2.5 * math.sin(t * 1.7 + k)


def walking(t, base, wa, speed=1.0, amp=18):
    if wa <= 0: return dict(base)
    w = walk(t, speed=speed, amp=amp); p = dict(base)
    for k in ("lt", "rt", "lk", "rk", "ls", "rs"):
        p[k] = lerp(base[k], w[k], wa)
    return p


class ElijahJuniperTree(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    caption_bg = (True, False, False)
    kicker = "1 KINGS 19  •  UNDER THE JUNIPER TREE"
    headline = "Too tired to go on?\nOnly one rose up and walked."
    captions = [
        (cpdv("I Kings", 19, 4, "…“It is enough for me, O Lord. Take my soul. For I am no better than my fathers.”"), "1 Kings 19:4", 4.6),
        (cpdv("I Kings", 19, 6, "…at his head was bread baked under ashes, and a container of water. Then he ate and drank, and again he slept deeply."), "1 Kings 19:6", 10.6),
        (cpdv("I Kings", 19, 8, "…he ate and drank. And he walked by the strength of that food for forty days and forty nights…"), "1 Kings 19:8", 11.0),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        # ---------- the desert ----------
        dusk = prog(t, 7.0, 13.0) if i == 0 else 0.0
        sy = lerp(y0 + 86, gy + 36, dusk)
        cr.save(); cr.rectangle(0, y0, W, gy - y0); cr.clip()
        sun(cr, 980, sy, r=30, rays=10, color=(0.86, 0.62, 0.30))
        cr.restore()
        soft_hill(cr, -80, 330, gy, h=26, slope=150, color=DUNE)
        mountain(cr, 760, gy, w=340, h=200, color=FAR)
        juniper_tree(cr, TREE, gy, h=200, s=1.0, sway=math.sin(t * 0.8))
        for gx in (150, 300, 820):
            heat_waves(cr, gx, gy - 6, t + gx, amount=0.6 * (1 - dusk), n=2, h=34)

        # ---------- the bread and the water ----------
        food = prog(t, 6.8, 7.6) if i >= 1 else 0.0
        eaten = t >= 8.7
        if food > 0:
            warm_glow(cr, 676, gy - 20, 110, 0.8 * food * (1 - prog(t, 9.6, 10.6)))
            cr.push_group()
            if not eaten:
                loaf(cr, BREAD[0], gy - 9)
            water_jar(cr, JAR_X, gy - 23, s=0.95)
            cr.pop_group_to_source(); cr.paint_with_alpha(food)

        # ---------- the angel ----------
        if i >= 1:
            al = prog(t, 6.2, 7.0) * (1 - prog(t, 9.4, 10.2))
            ap = keyed([(6.2, a_kneel), (7.0, a_kneel), (7.5, a_touch), (8.0, a_touch), (8.5, a_kneel)], t)
            if al > 0:
                warm_glow(cr, AX + 20, gy - 110, 200, 0.7 * al)
                angel_figure(cr, AX, gy, ap, s=1.0, face=1, alpha=al, spread=0.75)

        # ---------- Elijah ----------
        x, g, face, J, lying = SX, gy - 9, 1, None, False
        hold_staff = False
        if t < 3.2:
            x, wa, _ = track(t, [(0.2, -70), (3.2, SX - 10)])
            p = walking(t, tired, wa); g = gy; hold_staff = True
        elif t < 3.9:
            u = prog(t, 3.2, 3.9)
            p = keyed([(3.2, tired), (3.9, sit_up)], t); x = lerp(SX - 10, SX, u); g = gy - 9 * u
        else:
            if i == 0:
                keys = [(3.9, sit_up), (4.2, sit_lookup), (4.6, sit_despair), (5.6, sit_despair), (6.1, sit_back)]
                lie_at = 6.1; rise_at = 99
            else:
                keys = [(3.9, sit_up), (4.2, sit_lookup), (4.6, sit_despair), (4.9, sit_despair), (5.4, sit_back)]
                lie_at = 5.4; rise_at = 7.8
            p = keyed(keys, t)
            if lie_at <= t < rise_at:
                lying = True
            if t >= rise_at:
                eat = [(7.8, sit_back), (8.3, sit_up), (8.5, sit_take), (8.8, sit_take), (9.1, sit_eat),
                       (9.4, sit_chew), (9.6, sit_eat), (9.9, sit_chew)]
                if i == 1:
                    eat += [(10.0, sit_up), (10.3, sit_back)]
                    if t >= 10.3:
                        lying = True
                    p = keyed(eat, t)
                else:
                    if t < 10.0:
                        p = keyed(eat, t)
                    elif t < 10.6:
                        u = prog(t, 10.0, 10.6)
                        p = keyed([(10.0, sit_chew), (10.6, stand_up)], t); g = gy - 9 * (1 - u)
                    else:
                        g = gy; hold_staff = True
                        x, wa, _ = track(t, [(10.7, SX), (14.6, HOREB)])
                        p = walking(t, keyed([(10.6, stand_up), (11.2, stride)], t), wa, speed=1.25, amp=26)
        if i == 2 and t > 10.6:
            warm_glow(cr, x, gy - 110, 200, 0.6 * prog(t, 10.6, 11.6))
        if lying:
            sp = dict(sleep_pose); sp["lean"] = breathe(t)
            J = draw_rotated(cr, FEET, gy, -90, sp, s=1.0, lift=19, prop="robe")
        else:
            J = draw_figure(cr, x, g, p, s=1.0, face=face, prop="robe")
            if i >= 1 and 8.7 <= t < 9.95:
                bite = prog(t, 9.0, 9.9)
                cr.save(); cr.translate(*J["rhand"]); cr.scale(1 - 0.6 * bite, 1 - 0.6 * bite)
                loaf(cr, 0, 2); cr.restore()

        # the staff: in his hand while walking, leaning on the tree while he rests
        if hold_staff:
            hx, hy = J["rhand"]; staff(cr, hx + 4, hy - 70, gy)
        else:
            cr.set_source_rgb(*INK); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(TREE - 44, gy); cr.line_to(TREE - 10, gy - 158); cr.stroke()
            cr.arc(TREE - 10 + 11, gy - 160, 11, math.pi, 2 * math.pi); cr.stroke()


        # ---------- dusk for the one who gave up ----------
        if dusk > 0:
            darkness(cr, y0, PANEL_H, 0.62 * dusk, [(SX + 10, gy - 40, 260, 0.25)])


OUTPUT_NAME = "day51a_elijah_juniper_tree_1kings19"
