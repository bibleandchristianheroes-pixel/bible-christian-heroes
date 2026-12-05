import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

HOUSE = 800              # left wall of Nicodemus' house (door at 840..912)
DOOR = 876
NX = 760                 # Nicodemus at his door
PAUSE = 690              # the step he takes towards the fire before deciding
JX = 170                 # Jesus, sitting by the fire
FIRE = 285
KX = 455                 # where Nicodemus kneels before him
CROSS = 175
HILL = (175, 440, 26)    # Calvary: centre, width, height
SPLIT = 3.0

n_stand = pose("stand", head=-4, rs=48, re=-36)          # lamp held out in front
n_look = pose("stand", head=-14, rs=48, re=-36)
n_back = pose("stand", head=10, rs=20, re=10)
n_kneel = pose("kneel", head=-8, lean=6, rs=52, re=-30, ls=40, le=30)
n_listen = pose("kneel", head=-2, lean=2, rs=40, re=-20, ls=30, le=30)
n_carry = pose("stand", head=-4, rs=-158, re=36, ls=20, le=30)      # jar up on his shoulder
n_set = pose("kneel", head=10, lean=22, rs=34, re=-30, ls=30, le=-30)
n_bow = pose("kneel", head=24, lean=14, rs=20, re=40, ls=14, le=40)

j_sit = ground_sit_pose(lean=-2, head=-4, rs=22, re=40, ls=18, le=40)
j_teach = ground_sit_pose(lean=4, head=-2, rs=78, re=-30, ls=18, le=40)
j_teach2 = ground_sit_pose(lean=6, head=4, rs=60, re=-10, ls=18, le=40)


class NicodemusByNight(Episode):
    dur = 18.0
    cta = "Pray it with Ave – Catholic Prayer Lock"
    caption_bg = True
    kicker = "JOHN 3  •  NICODEMUS BY NIGHT"
    headline = "Afraid to be seen with Jesus?\nOne finally stopped hiding."
    captions = [
        (cpdv("John", 12, 43, "For they loved the glory of men more than the glory of God."), "John 12:43", 5.6),
        (cpdv("John", 3, 2, "He went to Jesus at night, and he said to him: “Rabbi, we know that you have arrived as a teacher from God…"), "John 3:2", 7.2),
        (cpdv("John", 19, 39, "Now Nicodemus also arrived, (who had gone to Jesus at first by night) bringing a mixture of myrrh and aloe…"), "John 19:39", 10.6),
    ]

    # ---------------- the night ----------------
    def night(self, cr, i, t, y0, gy):
        if i == 0:
            door = 1 - prog(t, 5.0, 5.6); light = 0.8 * (1 - prog(t, 5.0, 5.6))
        else:
            door, light = 1.0, 0.8 * (1 - prog(t, 3.4, 4.4)) + 0.25
        house(cr, HOUSE, gy, w=230, h=200, door_open=door, light=light)

        # Jesus by the fire
        fl = campfire(cr, FIRE, gy, t)
        jk = [(0.0, j_sit)]
        if i >= 1 and t >= 7.0:
            u = 0.5 + 0.5 * math.sin((t - 7.0) * 2.2)
            jk = [(7.0, j_sit), (7.5, mix(j_teach, j_teach2, u))]
        else:
            jk = [(0.0, dict(j_sit, head=-4 + 3 * math.sin(t * 1.1)))]
        draw_figure(cr, JX, gy - 9, keyed(jk, t), s=1.0, face=1, prop="robe")

        # Nicodemus
        nx, face, alpha, lit = NX, -1, 1.0, 0.0
        if t < SPLIT:
            nx, wa, _ = track(t, [(1.0, NX), (2.4, PAUSE)])
            p = body(t, keyed([(0.0, n_stand), (0.6, n_look), (2.4, n_look), (2.9, n_stand)], t), wa, speed=1.0)
        elif i == 0:
            nx, wa, _ = track(t, [(3.4, PAUSE), (4.8, DOOR)])
            face = 1 if t >= 3.2 else -1
            p = body(t, keyed([(3.0, n_stand), (3.4, n_back)], t), wa, speed=1.3)
            alpha = 1 - prog(t, 4.5, 5.0)
        else:
            lit = prog(t, 3.0, 3.5)
            if t < 6.8:
                nx, wa, _ = track(t, [(3.6, PAUSE), (6.8, KX)])
                p = body(t, n_stand, wa, speed=1.0)
            else:
                nx = KX
                p = keyed([(6.8, n_stand), (7.3, n_kneel), (7.8, n_kneel), (8.2, n_listen)], t)
        if alpha > 0.01:
            cr.push_group()
            J = draw_figure(cr, nx, gy, p, s=1.0, face=face, prop="robe_hat")
            hx, hy = J["rhand"]
            fx, fy = lamp(cr, hx - 22 if face < 0 else hx + 4, hy + 6, lit, t)
            cr.pop_group_to_source(); cr.paint_with_alpha(alpha)
        else:
            fx, fy = DOOR, gy - 80

        lights = [(fl[0], fl[1], 330, 1.0), (JX + 20, gy - 70, 220, 0.6),
                  (HOUSE + 76, gy - 75, 260, light), (HOUSE - 40, gy - 10, 200, 0.6 * light)]
        if lit > 0:
            lights.append((fx, fy, 170, 0.9 * lit))
        darkness(cr, y0, PANEL_H, 0.9, lights)
        crescent_moon(cr, 985, y0 + 62, r=22, alpha=0.9)
        warm_glow(cr, fl[0], fl[1], 120, 0.55 + 0.06 * math.sin(t * 9))
        if lit > 0:
            warm_glow(cr, fx, fy, 60, 0.7 * lit)

    # ---------------- the day of the burial ----------------
    def day(self, cr, t, y0, gy):
        house(cr, HOUSE, gy, w=230, h=200, door_open=1.0, light=0.0)
        cx, w, hh = HILL
        hill = calvary_hill(cr, cx, gy, w=w, h=hh)
        glow = prog(t, 12.6, 14.0)
        draped_cross(cr, CROSS, hill(CROSS) + 2, h=160, sway=1.5 * math.sin(t * 1.3), glow=0.5 + 0.5 * glow)
        nx, wa, _ = track(t, [(9.6, NX + 20), (13.0, CROSS + 110)])
        g = hill(nx)
        if t < 13.0:
            p = body(t, n_carry, wa, speed=1.25)
            J = draw_figure(cr, nx, g, p, s=1.0, face=-1, prop="robe_hat")
            spice_jar(cr, J["sh"][0] + 26, J["sh"][1] - 18, s=0.9)
        else:
            p = keyed([(13.0, n_carry), (13.5, n_set), (14.2, n_set), (14.8, n_bow)], t)
            J = draw_figure(cr, nx, g, p, s=1.0, face=-1, prop="robe_hat")
            u = prog(t, 13.4, 14.2)
            jx = lerp(J["sh"][0] + 26, CROSS + 52, u)
            jy = lerp(J["sh"][1] - 18, hill(CROSS + 52) - 23, u)
            spice_jar(cr, jx, jy, s=0.9)

    def draw_panel(self, cr, i, t, y0, gy):
        dawn = prog(t, 8.6, 9.6) if i == 2 else 0.0
        if dawn < 1:
            cr.push_group(); self.night(cr, i, t, y0, gy); cr.pop_group_to_source(); cr.paint_with_alpha(1 - dawn)
        if dawn > 0:
            cr.push_group()
            cr.set_source_rgb(*BG); cr.rectangle(0, y0, W, PANEL_H); cr.fill()
            sun(cr, 985, y0 + 70, r=26, rays=10, color=(0.86, 0.62, 0.30))
            self.day(cr, t, y0, gy)
            cr.pop_group_to_source(); cr.paint_with_alpha(dawn)


OUTPUT_NAME = "day51b_nicodemus_by_night_john3"
