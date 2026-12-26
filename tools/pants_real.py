"""Pantalones reales + pierna amputada + protesis nueva con las reglas del juego (sim_clothes). python pants_probe.py LowerLeg|Foot|UpperLeg"""
import sys; PART = sys.argv[1]; AR = sys.argv[:]
import sim_clothes as SC, build_assets as BA
SC.MOD = AR[2] if len(AR) > 2 else "out/lp/media"; code = {"LowerLeg": "0001", "UpperLeg": "0002"}.get(PART); st = "StumpLook_%s_R_%s" % (PART, code) if code else "Amputation_Foot_R"; lv = {"Foot": "Ankle", "LowerLeg": "", "UpperLeg": "Thigh"}[PART]; W = (1, 1, 1)
CL = ["Shorts_ShortDenim", "Shorts_LongDenim", "Shorts_LongSport", "Shorts_FootballPants", "LongJohns_Bottoms", "Trousers_Denim", "Trousers_Suit", "TrousersMesh_DenimLight"]; rows = []
for n in ("CyberLeg", "PegLeg"):
    for alt in (2,):
        C = []
        for c in CL:
            p = "Prost_%s%s_R" % (n, lv)
            try: under = c not in ("Trousers_Denim", "Trousers_Suit"); it = [(st, W), (p, W)]; g_ = [(c, (.55, .6, .8))]; C.append(SC.draw(SC.compose("Male", g_ + it if under else it + g_, alt=() if under else (p,)), "front", (0, .27, .62), 230))
            except Exception as e: print(c, repr(e)[:120])
        rows.append(("%s %s %s: %s" % (n, PART, "orden real", "  ".join(CL)), C))
SC.sheet("out/lp/pantsreal_%s%s.png" % (PART, "_old" if len(AR) > 2 else ""), rows, 230)
