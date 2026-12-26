A="dist=11.6 lens=38 el=-8 az=-36 tz=6.35 key=1700 fill=120"
B="dist=7.6 lens=52 el=-5 az=-36 tz=7.35 key=1700 fill=120"
S=$1; N=$2
for q in A B; do V="${!q}"; bash hero_art/r.sh out/hero/$q.png $S $N $V; bash hero_art/r.sh out/hero/${q}m.png $S 48 $V matte=1
python hero_art/compose.py $q out/hero/$q.png out/hero/${q}m.png out/hero/${q}c.png; python hero_art/compose.py $q out/hero/$q.png out/hero/${q}m.png out/hero/${q}mini.png mini; done
