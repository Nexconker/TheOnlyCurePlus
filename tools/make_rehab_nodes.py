"""3.4.0: nodos de la rehabilitación. Cojera leve de quien estrena pierna (copia de cada andar del juego con su clip de cojera leve,
algo más lento) y los dos ejercicios (acciones TOC_RehabArm / TOC_RehabLeg). Uso: python make_rehab_nodes.py [carpeta media]"""
import os, sys
if len(sys.argv) > 1: os.environ["TOC_CRUTCH_DST"] = os.path.abspath(sys.argv[1])
sys.argv = sys.argv[:1]
import make_crutch_combat as K, pose_x as P, xml.etree.ElementTree as ET
SPEED = "0.90"                    # la cojera leve del juego va a 1.04
VARS = ["TOC_Limp%d" % i for i in range(1, 8)]
WALKS = {"Default": ("defaultWalk.xml", None), "2handed": ("walk2handed.xml", "2handed"), "Heavy": ("walkHeavy.xml", "heavy"), "Spear": ("walkSpear.xml", "spear"), "Handgun": ("walkhandgun.xml", "handgun"), "Rifle": ("walkrifle.xml", "firearm")}
K.C.VARS = VARS
for w, (f, weapon) in WALKS.items():
    for s in "LR":
        nm = "A_TOC_Limp%s_%s" % (w, s); r = K.flat("movement", f, nm); real = [c.findtext("m_Value") for c in r.findall("m_Conditions") if c.findtext("m_Name") == "Weapon"]
        assert (real == [weapon]) if weapon else not real, (f, real)
        clip = [b.findtext("m_AnimName") for b in r.findall("m_2DBlends") if "LightLimp" + s in b.findtext("m_AnimName")]; assert len(clip) == 1, clip
        assert os.path.exists(os.path.join(P.ANIMS, "Bob", clip[0] + ".X")), clip
        for tag in ("m_2DBlends", "m_2DBlendTri", "m_Scalar", "m_Scalar2", "m_Transitions", "m_Conditions"):
            for e in r.findall(tag): r.remove(e)
        r.find("m_AnimName").text = clip[0]; r.find("m_SpeedScale").text = SPEED
        for n, v in (("isTurningAround", "false"), ("sneaking", "false"), ("inTrees", "false")): K.cond(r, n, "BOOL", v)
        K.cond(r, "TOC_LimpSide", "STRING", s)
        if weapon: K.cond(r, "Weapon", "STRING", weapon)
        K.save(r, "movement", nm); print(nm, clip[0])
for nm, clip, sp in (("TOC_RehabArm", "Bob_Idle_BicepCurl_2H", "0.70"), ("TOC_RehabLeg", "Bob_SquatLoop", "0.70")):
    assert os.path.exists(os.path.join(P.ANIMS, "Bob", clip + ".X"))
    r = ET.Element("animNode")
    for k, v in (("m_Name", nm), ("m_AnimName", clip), ("m_BlendTime", "0.40"), ("m_SpeedScale", sp), ("m_SyncTrackingEnabled", "false")): ET.SubElement(r, k).text = v
    K.cond(r, "PerformingAction", "STRING", nm)
    if nm == "TOC_RehabLeg": K.weights(r, [("Dummy01", 1, True), ("Translation_Data", 1, True)])      # como las vendas: la capa mueve también las piernas
    K.save(r, "actions", nm, False); print(nm, clip)
