import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

JX = 330                  # where the man with the board stops
NX = 650                  # his brother, rubbing a splinter in his eye
GREY = (0.27, 0.26, 0.25)
FAR = (0.78, 0.75, 0.69)
SPLIT = 3.8               # the moment the three responses differ
BL = 170                  # board length

j_walk = pose("stand")
j_look = pose("stand", lean=6, head=-6)
j_point = pose("stand", lean=-6, head=-10, rs=92, re=-8, ls=10, le=60)        # pointing, chin up
j_point2 = pose("stand", lean=-4, head=-12, rs=98, re=-20, ls=10, le=70)
j_reach = pose("stand", lean=14, head=-4, rs=104, re=-12, ls=8, le=20)
j_startle = pose("stand", lean=-10, head=-14, rs=60, re=60, ls=40, le=60)
j_grip = pose("stand", lean=2, head=4, rs=78, re=100, ls=70, le=100)           # both hands up at his own board
j_pull = pose("stand", lean=-8, head=2, rs=96, re=10, ls=90, le=20)            # arms out, board drawn out
j_lower = pose("stand", lean=22, head=18, rs=40, re=10, ls=36, le=12)          # bends to lay it down
j_gentle = pose("stand", lean=8, head=-6, rs=118, re=-24, ls=10, le=30)       # reaches up to his brother's eye
j_hold = pose("stand", lean=2, head=-4, rs=118, re=-50, ls=10, le=30)
j_clasp = pose("stand", lean=6, head=6, rs=72, re=-4, ls=50, le=40)

n_rub = pose("stand", lean=6, head=12, rs=84, re=100, ls=10, le=20)           # hand at his sore eye
n_rub2 = pose("stand", lean=6, head=16, rs=80, re=108, ls=10, le=20)
n_bow = pose("stand", lean=10, head=30, rs=8, re=10, ls=6, le=10)
n_hit = pose("stand", lean=-22, head=-30, rs=150, re=30, ls=120, le=40, lt=-10, rt=-24)
n_down = pose("sad_sit", lean=10, head=24, rs=84, re=108, ls=40, le=60)
n_still = pose("stand", lean=4, head=-10, rs=10, re=14, ls=8, le=12)
n_clasp = pose("stand", lean=6, head=6, rs=72, re=-4, ls=50, le=40)


def rub(t):
    u = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.7)
    return mix(n_rub, n_rub2, smooth(u))


class MoteAndBeam(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    kicker = "MATTHEW 7  •  THE SPLINTER AND THE BOARD"
    headline = "All three saw his splinter.\nOnly one saw his own board."
    captions = [
        (cpdv("Matthew", 7, 3, "And how can you see the splinter in your brother’s eye, and not see the board in your own eye?"),
         "Matthew 7:3", 5.0),
        (cpdv("Matthew", 7, 4, "…how can you say to your brother, ‘Let me take the splinter from your eye,’ while, behold, a board is in your own eye?"),
         "Matthew 7:4", 5.6),
        (cpdv("Matthew", 7, 5, "…first remove the board from your own eye, and then you will see clearly enough to remove the splinter…"),
         "Matthew 7:5", 6.0),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        hill_city(cr, 860, gy, w=300, h=96, color=FAR)
        olive_tree(cr, 110, gy, h=150, s=1.1, color=(0.30, 0.29, 0.27))
        for gx in (240, 520, 790, 990):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))

        # ---------- the man with the board ----------
        jkeys = [(0.0, -140), (2.0, JX)]
        jk = [(0.0, j_walk), (2.0, j_walk), (2.6, j_look)]
        board = 0.0          # 0 = in his eye, 1 = in his hands
        lay = 0.0            # 0 = held, 1 = lying on the ground
        wag = False
        if i == 0:
            if t >= SPLIT:
                jk = [(SPLIT, j_look), (4.4, j_point)]
                wag = t > 4.4
        elif i == 1:
            jkeys += [(SPLIT, JX), (4.95, JX + 150), (5.4, JX + 128), (6.0, JX + 115)]
            if t >= SPLIT:
                jk = [(SPLIT, j_look), (4.4, j_reach), (5.0, j_reach), (5.3, j_startle), (6.6, j_startle), (7.6, j_look)]
        else:
            jkeys += [(7.4, JX), (8.6, JX + 150)]
            if t >= SPLIT:
                jk = [(SPLIT, j_look), (4.4, j_grip), (4.8, j_grip), (5.8, j_pull), (6.3, j_pull),
                      (7.0, j_lower), (7.4, j_look), (8.6, j_look), (9.2, j_gentle), (9.8, j_gentle),
                      (10.4, j_hold), (11.2, j_hold), (12.0, j_clasp)]
            board = prog(t, 4.8, 5.8)
            lay = prog(t, 6.3, 7.0)
        jx, jwa, _ = track(t, jkeys)
        jp = keyed(jk, t)
        if wag:
            u = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.6)
            jp = mix(j_point, j_point2, smooth(u))
        if jwa > 0.15:
            walked = body(t, jp, jwa, speed=1.4)
            if t > 2.2:
                for k_ in ("rs", "re", "ls", "le", "head", "lean"):
                    walked[k_] = jp[k_]
            jp = walked

        # ---------- his brother ----------
        nx = NX; nface = -1; np_ = rub(t); nrot = None
        speck = 1.0
        if i == 0:
            # he hangs his head under the finger, then walks off alone
            if t >= 4.6:
                np_ = mix(rub(t), n_bow, prog(t, 4.6, 5.4))
            if t >= 7.6:
                nface = 1
                nkx, nwa, _ = track(t, [(7.6, NX), (11.0, 1200)])
                nx = nkx
                np_ = body(t, n_bow, nwa, speed=1.2)
                np_["head"] = 26; np_["lean"] = 10
        elif i == 1:
            # the board's end knocks him back onto the ground
            hit = prog(t, 4.95, 5.35)
            if t >= 4.95:
                nx = lerp(NX, NX + 90, prog(t, 4.95, 5.9))
                np_ = keyed([(4.95, rub(4.95)), (5.25, n_hit), (5.9, n_down)], t)
                if t > 6.4:
                    np_ = mix(n_down, dict(n_down, rs=84, re=114), 0.5 + 0.5 * math.sin(t * 7))
        else:
            # he stands still for the hand that helps, then they clasp hands
            if t >= 8.8:
                np_ = keyed([(8.8, rub(8.8)), (9.3, n_still), (10.4, n_still), (11.2, dict(n_still, head=-2)),
                             (12.0, n_clasp)], t)
            speck = 1.0 - prog(t, 9.8, 10.1)

        # ---------- draw ----------
        peace = prog(t, 11.4, 12.6) if i == 2 else 0.0
        if peace > 0:
            warm_glow(cr, (jx + nx) / 2, gy - 120, 340, 0.8 * peace)
        if i == 2 and lay > 0:
            pass
        N = draw_figure(cr, nx, gy, np_, s=1.0, face=nface, color=GREY)
        ex, ey = eye_point(N, nface)
        if i != 0 or t < 7.6:
            splinter(cr, ex - 2, ey, ang=math.radians(200), L=19, alpha=speck)
        J = draw_figure(cr, jx, gy, jp, s=1.0, face=1)

        # the board
        jex, jey = eye_point(J, 1)
        tilt = -0.06 + (0.03 * math.sin(t * 9) if wag else 0.0)
        if i == 1 and t > 5.0:
            tilt += -0.10 * prog(t, 5.0, 5.3) * (1 - prog(t, 6.0, 7.0))
        eye_c = (jex + math.cos(tilt) * BL / 2 - 4, jey + math.sin(tilt) * BL / 2)
        hx = (J["rhand"][0] + J["lhand"][0]) / 2; hy = (J["rhand"][1] + J["lhand"][1]) / 2
        hand_c = (hx + 40, hy)
        gr_c = (JX - 70, gy - 7)
        bx = lerp(eye_c[0], hand_c[0], board); by = lerp(eye_c[1], hand_c[1], board)
        bang = lerp(tilt, 0.0, board)
        bx = lerp(bx, gr_c[0], lay); by = lerp(by, gr_c[1], lay)
        plank(cr, bx, by, bang, L=BL)
        # redraw the near arm over the board so the hands hold it
        if i == 2 and 4.4 <= t < 7.0:
            cr.set_source_rgb(*INK); cr.set_line_width(7.5)
            cr.move_to(*J["rhand_mid"]); cr.line_to(*J["rhand"]); cr.stroke()

        # the plucked splinter, held up between finger and thumb
        if i == 2 and 9.8 <= t < 12.0:
            a = 1 - prog(t, 11.2, 11.8)
            splinter(cr, J["rhand"][0] - 4, J["rhand"][1] - 4, ang=math.radians(-60), L=15, alpha=a)
            if t > 10.2:
                light_rays(cr, J["rhand"][0], J["rhand"][1] - 8, 0.5 * a * prog(t, 10.2, 10.6), r0=16, r1=34, n=8, t=t)


OUTPUT_NAME = "day49a_mote_and_beam_matthew7"
