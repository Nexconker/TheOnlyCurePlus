one() { e=$1; mode=$2; shift 2; bash hero_art/rc.sh out/hero/x_$e.png $S $N escena=$e; bash hero_art/rc.sh out/hero/x_${e}_matte.png $S 48 escena=$e matte=1
python hero_art/compose.py $mode out/hero/x_$e.png out/hero/x_${e}_matte.png out/hero/x_${e}c.png "$@"; python hero_art/compose.py $mode out/hero/x_$e.png out/hero/x_${e}_matte.png out/hero/x_${e}mini.png "$@" mini; }
S=$1; N=$2; L=${3:-"amp mil saw snow"}
for w in $L; do case $w in
amp) one amp B "tag=ONE BITE  ·  ONE CHANCE" acc=255,150,96 sh=.62;;
mil) one mil A "tag=LOSE A LIMB  ·  KEEP FIGHTING" acc=214,226,130;;
saw) one saw B "tag=REPLACE IT WITH SOMETHING LOUDER" acc=120,190,255;;
snow) one snow A "tag=EVERY STEP COUNTS" acc=255,186,140;;
arm) one arm B "tag=AMPUTATE  ·  OPERATE  ·  REBUILD" sh=.58;;
armm) one armm B "tag=AMPUTATE  ·  OPERATE  ·  REBUILD" sh=.58;;
esac; done
