"""Hoja de poses para elegir la del heroe."""
import os, sys, json
sys.argv = sys.argv[:1]
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, T)
src = open(os.path.join(T, "export_workshop33.py"), encoding="utf-8").read().split("# ---- héroe")[0]
exec(compile(src.replace("os.path.abspath(__file__)", repr(os.path.join(T, "x.py"))), "ws33", "exec"))
P.OUT = os.path.join(T, "out", "hero", "scene_poses"); os.makedirs(P.OUT, exist_ok=True)
import glob
names = [("Bob_Idle2H_Heavy.X", 0), ("Bob_AimToIdle_2H_Heavy.X", 0), ("Bob_AimToIdle_Bat.X", 0), ("Bob_IdleAim1Hand.X", .12),
         ("Bob_AimToIdle_1Hand.X", 0), ("Bob_AimToIdle_Spear.X", 0), ("Bob_Attack2H_Heavy01_Hit.X", .25), ("Bob_AttackBat01_Hit.X", .2),
         ("Bob_Idle1HandExt02.X", .6), ("Bob_IdleAim1Hand_LookDown.X", .3), ("Bob_WalkAim1Hand.X", .3), ("Bob_Run.X", .3)]
for i, (n, f) in enumerate(names):
    p = os.path.join(P.ANIMS, "Bob", n)
    if not os.path.exists(p): print("no", n); continue
    W = clip_w(n, f)
    P.export("p%02d" % i, person(W, "Male", arm=("R", "", "Cyber", "CyberHand"), leg=("L", "", "mechLeg"), hair=("Short", (40, 30, 24)), beard=("Full", (40, 30, 24))))
for i, (n, f) in enumerate([("Zombie_Idle.X", 0), ("Zombie_Walk1.X", .2), ("Zombie_Idle_Lunge.X", .5)]):
    p = os.path.join(P.ANIMS, "Zombie", n)
    if not os.path.exists(p): print("no", n, [os.path.basename(x) for x in glob.glob(os.path.join(P.ANIMS, "Zombie", "*Walk*"))][:20])
