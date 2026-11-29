import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import *
from props import *

P0, P1_ = 660, 1060      # the temple porch at Shiloh
EX = 860                 # Eli's seat by the doorpost
HX = 520                 # where Hannah kneels
BLESS_X = 650            # where Eli stands to bless her

weep = pose("kneel", lean=30, head=34, rs=150, re=150, ls=150, le=150)          # face in her hands
plead = pose("kneel", lean=6, head=-14, rs=140, re=12, ls=128, le=16)          # arms lifted: the vow
listen = pose("kneel", lean=8, head=-4, rs=70, re=-95, ls=64, le=-95)          # hands joined, head up
at_peace = pose("stand", head=-6, rs=20, re=110, ls=16, le=114)                # hands to her heart
cradle = dict(rs=22, re=100, ls=16, le=106)
offer = pose("stand", head=-16, lean=-2, rs=140, re=8, ls=130, le=14)          # lifting the child up
e_sit = sit_pose(lean=10, head=14, rs=40, re=40, ls=36, le=40)
e_bless = pose("stand", rs=122, re=-12, ls=10, le=14, head=4, lean=4)


class HannahsPrayer(Episode):
    dur = 18.0
    cta = "Read it in Scroll the Catholic Bible"
    kicker = "1 SAMUEL 1  •  HANNAH'S PRAYER"
    headline = "She poured out her soul.\nGod heard every tear."
    captions = [
        (cpdv("I Samuel", 1, 10, "And since Hannah was bitter in soul, she prayed to the Lord, weeping greatly."), "1 Samuel 1:10", 3.0),
        (cpdv("I Samuel", 1, 17, "Then Eli said to her: “Go in peace. And may the God of Israel grant to you your petition…"), "1 Samuel 1:17", 6.8),
        (cpdv("I Samuel", 1, 20, "…Hannah conceived and bore a son. And she called his name Samuel, because she had requested him from the Lord."), "1 Samuel 1:20", 11.6),
    ]

    def draw_panel(self, cr, i, t, y0, gy):
        temple_porch(cr, P0, P1_, gy, h=180)
        for gx in (60, 300):
            grass_tuft(cr, gx, gy, 12, sway=0.3 * math.sin(t * 2 + gx))
        blessed = i >= 1
        child = prog(t, 12.6, 13.4) if i == 2 else 0.0

        # ---------- Eli: seated by the doorpost; in panels 2-3 he rises and blesses her ----------
        plain_stool(cr, EX, gy)
        ex, ewa, eface = EX, 0.0, -1
        ep = e_sit
        if blessed and 4.6 <= t < 10.6:
            ex, ewa, _ = track(t, [(5.2, EX), (6.4, BLESS_X), (8.8, BLESS_X), (10.0, EX)])
            if t < 5.2:
                ep = keyed([(4.6, e_sit), (5.2, pose("stand", head=6))], t)
            elif t < 6.4:
                ep = body(t, pose("stand", head=6), ewa, speed=1.3)
            elif t < 8.8:
                ep = keyed([(6.4, pose("stand", head=6)), (6.8, e_bless), (8.2, e_bless), (8.8, pose("stand", head=6))], t)
            elif t < 10.0:
                eface = 1
                ep = body(t, pose("stand", head=6), ewa, speed=1.3)
            else:
                ep = keyed([(10.0, pose("stand", head=6)), (10.6, e_sit)], t)
        if i == 2 and t > 13.0:
            ep = keyed([(13.0, e_sit), (13.6, sit_pose(lean=4, head=-6, rs=96, re=-10, ls=36, le=40))], t)
        draw_figure(cr, ex, gy, ep, s=0.95, face=eface, prop="robe_hat")

        # ---------- Hannah ----------
        hx, hwa, _ = track(t, [(0.2, -70), (2.0, HX)])
        hface = 1
        if t < 2.0:
            hp = body(t, pose("stand", head=14, lean=6), hwa, speed=1.3)
        else:
            k = [(2.0, pose("stand", head=14)), (2.5, pose("kneel", head=24)), (3.0, weep), (4.6, weep), (5.2, plead), (6.2, plead)]
            if not blessed:
                k += [(6.8, weep), (9.6, weep), (10.2, plead), (11.4, plead), (12.0, weep)]
            else:
                k += [(6.8, listen), (8.4, listen), (9.0, pose("stand", head=-6)), (9.4, at_peace)]
            hp = keyed(k, t)
        tear_amt = 0.0
        if 2.8 < t:
            tear_amt = 1.0 if not blessed else 1 - prog(t, 6.6, 7.2)

        if i == 2 and t >= 9.8:
            # she goes on her way ... and comes back with her son
            if t < 10.9:
                hface = -1
                hx, hwa, _ = track(t, [(9.8, HX), (10.9, -90)])
                hp = body(t, at_peace, hwa, speed=1.5)
            else:
                hx, hwa, _ = track(t, [(10.9, -70), (12.4, HX - 40)])
                hp = body(t, pose("stand", head=8), hwa, speed=1.3)
                hp.update(cradle)
                if t >= 12.4:
                    hp = keyed([(12.4, dict(pose("stand", head=8), **cradle)), (13.2, offer)], t)
        if child > 0:
            warm_glow(cr, hx + 30, gy - 190, 240, child)
        J = draw_figure(cr, hx, gy, hp, s=0.93, face=hface, prop="robe")
        veil_drape(cr, J, s=0.93, face=hface)
        if tear_amt > 0 and t < 9.8:
            tears(cr, J["head"][0] + 8 * hface, J["head"][1] + 8, t, amount=tear_amt, face=hface)
        if i == 2 and t >= 10.9:
            bx = (J["rhand"][0] + J["lhand"][0]) / 2; by = (J["rhand"][1] + J["lhand"][1]) / 2
            swaddled_baby(cr, bx, by - 10, s=0.95, rot=-12 * hface)
            if child > 0:
                light_rays(cr, bx + 14, by - 16, 0.55 * child, r0=26, r1=46, n=10, t=t)


OUTPUT_NAME = "day45a_hannahs_prayer_1samuel1"
