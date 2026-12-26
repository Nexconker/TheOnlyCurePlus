# rehace solo los modelos para bermudas (HemL) y las capas de zapato, a partir de los json ya generados. bash legs_hem.sh
L=out/lp; W="$(cygpath -w "$PWD/$L")"; S="$(cygpath -w "$PWD/../stage")"; A="$S\\TheOnlyCurePlus\\42\\media"; B="$S\\TheOnlyCurePlusTombBody\\42\\media"
h(){ rm -rf $L/$2; mkdir -p $L/$2; python - $1 $2 <<'P'
import sys,os,re; j,o=sys.argv[1:]; sys.argv=['x']; import lowpoly_legs as G
for f in os.listdir("out/lp/"+j):
    m=re.match(r"(\w+Leg)(|Thigh)(_[LR]_[MF])\.json$",f)
    if m: G.trim("out/lp/%s/%s"%(j,f),"out/lp/%s/%s%sHemL%s.json"%(o,*m.groups()),G.HEM["L"])
P
python blender_to_x.py $L/$2 "$W\\$3" | tail -n1; cp $L/$3/models_X/Prosthesis/*HemL*.X "../stage/$4/42/media/models_X/Prosthesis/"; }
h jLall jHv media TheOnlyCurePlus & h jLtomb jHt media_tomb TheOnlyCurePlusTombBody & wait
python slim_models.py "$A" "$B" 2>&1 | grep modelos & (TOC_MEDIA="$A" python make_leg_wear.py | tail -n1) & (TOC_MEDIA="$A" SUB_MEDIA="$B" python make_leg_wear.py --tomb | tail -n1) & wait
