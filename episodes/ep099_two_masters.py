import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

MX = 250                  # where he finds the bag
BAGX = 330                # the bag on the path
CX = 900                  # the cross
FAR = (0.78, 0.75, 0.69)
SPLIT = 4.0
BS = 1.45                 # bag size

m_stand = pose("stand")
m_look = pose("stand", head=14, lean=4)
m_bend = pose("stand", lean=42, head=22, rs=58, re=-4, ls=30, le=10, lt=18, lk=24, rt=-6, rk=16)
m_hold = pose("stand", head=-2, rs=24, re=-6)                     # bag hanging from his near hand
m_gaze = pose("stand", head=-12, lean=-2, rs=24, re=-6)            # looks up at the cross
m_clutch = pose("stand", head=26, lean=10, rs=30, re=118, ls=26, le=120)
m_hunch = ground_sit_pose(lean=30, head=30, rs=70, re=50, ls=60, le=60)  # hunched over his coins
m_hunch2 = ground_sit_pose(lean=34, head=36, rs=84, re=30, ls=60, le=60)
m_strain = pose("stand", lean=22, head=-14, rs=-34, re=4, ls=118, le=-12, lt=26, lk=8, rt=-26, rk=10)
m_strain2 = pose("stand", lean=26, head=-18, rs=-30, re=4, ls=124, le=-14, lt=30, lk=8, rt=-28, rk=10)
m_down = pose("sad_sit", lean=26, head=34, rs=150, re=150, ls=150, le=150)
m_kneel = pose("kneel", lean=-4, head=-16, rs=130, re=-10, ls=120, le=-10)
m_kneel2 = pose("kneel", lean=8, head=18, rs=72, re=110, ls=66, le=112)   # hands folded, head bowed


class TwoMasters(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    kicker = "MATTHEW 6  •  TWO MASTERS"
    headline = "Gold in one hand, the cross ahead.\nOnly one let go."
    captions = [
        (cpdv("Matthew", 6, 19, "Do not choose to store up for yourselves treasures on earth: where rust and moth consume…"),
         "Matthew 6:19", 6.2),
        (cpdv("Matthew", 6, 24, "No one is able to serve two masters. … You cannot serve God and wealth."), "Matthew 6:24", 6.8),
        (cpdv("Matthew", 6, 33, "Therefore, seek first the kingdom of God and his justice, and all these things shall be added to you as well."),
         "Matthew 6:33", 8.8),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        hill_city(cr, 430, gy, w=300, h=90, color=FAR)
        olive_tree(cr, 1035, gy, h=120, s=0.9, color=(0.30, 0.29, 0.27))
        for gx in (180, 420, 640, 1040):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        # the cross and its light
        glow = 0.55 * prog(t, 2.8, 3.8)
        if i == 0:
            glow *= 1 - 0.85 * prog(t, 5.0, 9.0)
        elif i == 1:
            glow *= 1 - 0.6 * prog(t, 8.6, 10.6)
        else:
            glow = max(glow, prog(t, 8.4, 10.4))
        cross(cr, CX, gy, h=176, glow=glow)

        # ---------- the man ----------
        keys = [(0.0, -140), (2.0, MX)]
        pk = [(0.0, m_stand), (2.0, m_stand), (2.3, m_look), (2.6, m_bend), (3.0, m_bend), (3.4, m_hold), (3.8, m_gaze)]
        face = 1
        bag_in_hand = 3.0 <= t
        bag_ground = (BAGX, gy)
        sat = False
        if i == 0:
            if t >= SPLIT:
                pk = [(SPLIT, m_gaze), (4.6, m_hold), (5.2, m_clutch)]
                face = -1 if t >= 5.0 else 1
            keys += [(5.4, MX), (7.0, 190)]
            if t >= 7.0:
                sat = True
                pk = [(7.0, m_clutch), (7.6, m_hunch)]
                if t >= 7.6:
                    u = 0.5 + 0.5 * math.sin((t - 7.6) * 2 * math.pi / 1.1)
                    pk = [(7.6, mix(m_hunch, m_hunch2, smooth(u)))]
        elif i == 1:
            keys += [(SPLIT + 0.3, MX), (6.0, 520), (6.4, 520), (8.6, 470)]
            if t >= SPLIT:
                pk = [(SPLIT, m_gaze), (4.3, m_hold), (6.0, m_hold), (6.5, m_strain)]
                if t >= 6.5:
                    u = 0.5 + 0.5 * math.sin((t - 6.5) * 2 * math.pi / 0.5)
                    pk = [(6.5, mix(m_strain, m_strain2, smooth(u)))]
                if t >= 8.6:
                    pk = [(8.6, m_strain), (9.4, m_down)]
        else:
            if t >= SPLIT:
                pk = [(SPLIT, m_gaze), (4.6, m_look), (5.0, m_bend), (5.6, m_bend), (6.0, m_gaze), (6.3, m_stand)]
            bag_in_hand = 3.0 <= t < 5.5
            keys += [(6.3, MX), (8.6, 800)]
            if t >= 8.6:
                pk = [(8.6, m_stand), (9.2, m_kneel), (11.0, m_kneel), (11.8, m_kneel2)]
        x, wa, _ = track(t, keys)
        p = keyed(pk, t)
        if wa > 0.15 and not sat:
            walked = body(t, p, wa, speed=1.4 if i != 0 else 1.0)
            if t > 2.2:
                for k_ in ("rs", "re", "ls", "le", "head", "lean"):
                    walked[k_] = p[k_]
            p = walked

        # the bag on the path, before he picks it up / after he leaves it
        if not bag_in_hand:
            bx = BAGX if t < 3.0 else MX + 70
            coin_bag(cr, bx, gy - 31 * BS, s=BS)
            if t < 3.0:
                coin_glint(cr, bx + 14, gy - 40, prog(t, 1.4, 2.0) * (1 - prog(t, 2.6, 3.0)), t=t)

        # middle panel: the bag drops to the ground and won't come along
        drag = i == 1 and t >= 6.3
        if i == 0 and sat:
            coin_stack(cr, x - 105, gy, 5 * prog(t, 7.6, 9.0), r=11)
        J = draw_figure(cr, x, gy, p, s=1.0, face=face)

        if bag_in_hand and not drag:
            if i == 0 and t >= 4.6:
                hx = (J["rhand"][0] + J["lhand"][0]) / 2; hy = (J["rhand"][1] + J["lhand"][1]) / 2
                if sat:
                    coin_bag(cr, x - 70, gy - 31 * BS * 0.8, s=BS * 0.8, fill=0.6)
                else:
                    coin_bag(cr, hx + 12 * face, hy - 14, s=BS)
            else:
                swing = 4 * math.sin(t * 9) * wa
                coin_bag(cr, J["rhand"][0] + swing, J["rhand"][1] - 2, s=BS)
        if drag:
            gbx = x - 92
            coin_bag(cr, gbx, gy - 31 * BS * 1.15, s=BS * 1.15)
            cr.set_source_rgb(*INK); cr.set_line_width(3)
            cr.move_to(*J["rhand"]); cr.line_to(gbx, gy - 31 * BS * 1.15 - 4); cr.stroke()
            if t < 9.4:
                tremble_x = tremble(t, 0.8)
                cr.set_line_width(3.2); cr.set_source_rgba(*INK, 0.5)
                for k in range(2):
                    yy = J["sh"][1] + 10 + 14 * k
                    cr.move_to(J["sh"][0] - 34 + tremble_x, yy); cr.line_to(J["sh"][0] - 46 + tremble_x, yy); cr.stroke()

        # rust and moth: the coins dull and the moths come
        if i == 0 and sat:
            ma = prog(t, 9.4, 10.4)
            for k in range(3):
                mx = x - 90 + 34 * math.sin(t * (1.3 + 0.4 * k) + k * 2)
                my = gy - 96 + 20 * math.cos(t * (1.7 + 0.3 * k) + k)
                moth(cr, mx, my, t + k * 0.3, s=0.9, alpha=ma)

        if i == 2 and t >= 9.2:
            light_rays(cr, CX, gy - 176 * 0.72, 0.6 * prog(t, 9.2, 10.4), r0=30, r1=70, n=12, t=t)


OUTPUT_NAME = "day50a_two_masters_matthew6"
