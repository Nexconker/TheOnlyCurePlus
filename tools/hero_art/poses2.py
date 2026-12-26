import os, sys, re
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(T, "hero_art", "export_hero.py"), encoding="utf-8").read().split('W = clip_w("Bob_AimToIdle_2H_Heavy.X", 0)')[0]
exec(compile(s, os.path.join(T, "hero_art", "x.py"), "exec"))
P.OUT = os.path.join(T, "out", "hero", "scene_poses2")
L = [("Bob_IdleSawLog.X", .3), ("Bob_IdleSawSmallItem.x", .3), ("Bob_IdleHammering_Kneel.x", .2), ("Bob_BandageLeftArm.X", .5), ("Bob_SitGround_Idle.X", 0), ("Bob_Deadbody_OnBack.X", 0),
     ("Bob_IdleLooting_Low.X", .3), ("Bob_ScrambleFloorBackIdle.X", 0), ("Bob_IdleRifle.X", 0), ("Bob_IdleAimRifle.X", 0), ("Bob_IdleNoAimRifle.x", 0), ("Bob_IdleSneak_Rifle_HBreathing.X", 0),
     ("Bob_Attack1Hand01_Hit.X", .25), ("Bob_Attack1Hand01_Hit.X", .4), ("Bob_IdleAim1Hand.X", 0), ("TOC_Crutch_Walk_L_R.X", .2), ("TOC_Crutch_Walk_L_R.X", .6), ("TOC_Crutch_Idle_R.X", 0), ("Bob_SitGround_Making.X", .4), ("Bob_GetInBed.X", .99)]
for i, (n, f) in enumerate(L):
    p = os.path.join(P.ANIMS, "Bob", n)
    if not os.path.exists(p): p = os.path.join("C:/Users/nexco/Zomboid/mods/TheOnlyCurePlusDev/42/media/anims_X/Bob", n)
    W = clip_w(p, f)
    ms = person(W, "Male", hair=("Short", (90, 60, 40)))
    P.export("p%02d" % i, ms)
