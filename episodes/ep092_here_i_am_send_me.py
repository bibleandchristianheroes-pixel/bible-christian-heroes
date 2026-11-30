import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

IX = 330                 # where Isaiah falls down
IX2 = 450                # where he steps forward to answer
AX = 600                 # the altar
TX = 905                 # the throne
HOME = (790, 110)       # the seraph's place above, beside the throne (x, lift)
SS = 0.9                 # seraph scale

i_walk = pose("stand", head=-6)
i_recoil = pose("stand", lean=-14, head=-20, rs=120, re=40, ls=110, le=40)
i_woe = pose("kneel", lean=30, head=34, rs=150, re=150, ls=150, le=150)          # face hidden in his hands
i_lift = pose("kneel", lean=6, head=-10, rs=40, re=50, ls=34, le=50)           # head raised, lips touched
i_still = pose("kneel", lean=4, head=-6, rs=70, re=-95, ls=64, le=-95)         # hands joined at the heart
i_up = pose("stand", head=-14)
i_send = pose("stand", head=-16, lean=-2, rs=165, re=-4, ls=20, le=30)         # "Here I am. Send me."
a_fly = pose("stand", head=6, lt=-6, lk=26, rt=-24, rk=34, rs=64, re=4, ls=18, le=24)


def tip_of(J, face):
    h = J["rhand"]
    return (h[0] + face * 30, h[1] - 6)


class HereIAmSendMe(Episode):
    dur = 18.0
    cta = "Start your day with Ave Missal"
    kicker = "ISAIAH 6  •  HERE I AM, SEND ME"
    headline = "“Woe to me!” became\n“Here I am. Send me.”"
    captions = [
        (cpdv("Isaiah", 6, 5, "“Woe to me! … For I am a man of unclean lips… and I have seen with my eyes the King, the Lord of hosts!”"), "Isaiah 6:5", 2.8),
        (cpdv("Isaiah", 6, 7, "And he touched my mouth, and he said, “Behold, this has touched your lips, and so your iniquities will be taken away…"), "Isaiah 6:7", 6.9),
        (cpdv("Isaiah", 6, 8, "…“Whom shall I send?” and, “Who will go for us?” And I said: “Here I am. Send me.”"), "Isaiah 6:8", 10.6),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        # ---------- the throne, high and lifted up, filled with glory and smoke ----------
        top = throne_dais(cr, TX, gy, w=200, steps=3, step_h=12)
        gc = (TX, top - 120)
        glory = 0.55 + 0.45 * prog(t, 1.0, 2.0)
        warm_glow(cr, gc[0], gc[1], 260, glory)
        throne(cr, TX, top, face=-1)
        light_rays(cr, gc[0], gc[1] + 20, 0.75 * glory, r0=40, r1=96, n=16, t=t)
        smoke_cloud(cr, TX - 40, gy - 230, t, amount=0.9, w=300)
        coal_top = altar_coals(cr, AX, gy, t, w=84, h=64)

        # ---------- Isaiah ----------
        ix, iwa, _ = track(t, [(0.2, -70), (2.0, IX)])
        ik = [(2.0, i_walk), (2.3, i_recoil), (2.6, pose("kneel", head=10, lean=-6, rs=120, re=40, ls=110, le=40)), (3.0, i_woe)]
        if i >= 1:
            ik += [(6.4, i_woe), (6.8, i_lift), (7.8, i_lift), (8.4, i_still)]
        if i == 2:
            ik += [(10.0, i_still), (10.3, pose("kneel", lean=0, head=-24, rs=40, re=40, ls=34, le=40)), (10.9, i_up)]
        ip = body(t, i_walk, iwa, speed=1.3) if t < 2.0 else keyed(ik, t)
        shake = 0.0
        if t >= 2.6:
            shake = tremble(t, 0.8 * prog(t, 2.6, 3.0) * (1 - (prog(t, 6.4, 6.8) if i >= 1 else 0.0)))
        if i == 2 and t >= 10.9:
            ix, iwa, _ = track(t, [(11.0, IX), (11.9, IX2)])
            ip = body(t, i_up, iwa, speed=1.2)
            if t >= 11.9:
                ip = keyed([(11.9, i_up), (12.5, i_send)], t)
        J = draw_figure(cr, ix + shake, gy, ip, s=0.96, face=1, prop="robe")
        lips = (J["head"][0] + 13, J["head"][1] + 6)

        # cleansed: light on him
        if i >= 1:
            c = prog(t, 6.9, 7.3) * (1 - 0.6 * prog(t, 8.5, 10.0))
            if i == 2:
                c = max(c, 0.6 * prog(t, 11.9, 12.6))
            warm_glow(cr, J["head"][0], J["head"][1], 150, c)
            light_rays(cr, J["head"][0], J["head"][1], 0.6 * c, r0=22, r1=40, n=10, t=t)

        # ---------- the voice: "Whom shall I send?" ----------
        if i == 2:
            v = prog(t, 9.6, 10.0) * (1 - prog(t, 12.4, 13.0))
            call_rings(cr, gc[0], gc[1] + 20, v, t, t0=9.6, n=3, r1=150)

        # ---------- the seraph ----------
        holding = i >= 1 and 5.2 <= t < 8.0
        sx, lift = HOME
        if i >= 1 and 4.0 <= t < 9.6:
            Jg = ghost_joints(0, 0, a_fly, s=SS, face=-1)
            tx0, ty0 = tip_of(Jg, -1)
            Ji = ghost_joints(IX, 0, i_lift, s=0.96, face=1)
            lx, ly = Ji["head"][0] + 16, Ji["head"][1] + 6          # his lips, relative to the ground line
            at_lips = (lx - tx0, ty0 - ly)                          # (x, lift) that puts the coal on his lips
            at_altar = (AX - tx0 + 4, max(34, ty0 - (coal_top[1] - 4 - gy)))
            K = [(4.0, HOME), (4.9, at_altar), (5.4, at_altar), (6.4, at_lips), (7.6, at_lips), (9.4, HOME)]
            sx = keyed([(a, {"x": p[0]}) for a, p in K], t)["x"]
            lift = keyed([(a, {"y": p[1]}) for a, p in K], t)["y"]
        bob = 5 * math.sin(t * 2.2)
        flap = 0.85 + 0.15 * math.sin(t * 9)
        A = angel_figure(cr, sx, gy - lift + bob, a_fly, s=SS, face=-1, spread=flap)
        if holding and A is not None:
            tip = tip_of(A, -1)
            tongs(cr, A["rhand"][0], A["rhand"][1], tip[0], tip[1])
            burning_coal(cr, tip[0], tip[1], t, amount=1.0 - 0.5 * prog(t, 7.4, 8.0))


OUTPUT_NAME = "day46b_here_i_am_send_me_isaiah6"
