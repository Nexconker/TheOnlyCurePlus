# bash ws_art/final.sh A|B : media tanda de renders finales
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; N=96
r(){ o=$1; shift; "$BL" -b -P ws_art/render_ws36.py -- out/ws36/$o.png 1920 $N "$@" 2>&1 | grep -E "^Error|Traceback|LISTO"; }
if [ $1 = C ]; then for e in hero saw paint legs eat; do r $e escena=$e; done; N=64; "$BL" -b -P ws_art/render_ws36.py -- out/ws36/ins_eat.png 1360 64 escena=inse 2>&1 | grep LISTO; r ban_kofi escena=saw h=.3333 dist=12.5 tz=8.6 tx=-3.4 el=-3; echo fin; exit; fi
if [ $1 = D ]; then for e in cyber merle crawl noise bench; do r $e escena=$e; done; "$BL" -b -P ws_art/render_ws36.py -- out/ws36/ins_paint.png 1360 64 escena=insp 2>&1 | grep LISTO; r ban_guide escena=bench h=.3492 dist=15 tz=6.4 tx=-1.6; echo fin; exit; fi
if [ $1 = E ]; then for e in tomb snow wear; do r $e escena=$e; done; r ban_tomb escena=tomb h=.35 dist=33 tz=5.0 tx=-6 lens=46; echo fin; exit; fi
if [ $1 = A ]; then r hero escena=hero; r arms escena=arms; r mod escena=mod; r legs escena=legs; r wear escena=wear; r paint escena=paint; r bench escena=bench; r cyber escena=cyber; r ban_kofi escena=saw h=.3333 dist=12.5 tz=8.6 tx=-3.4 el=-3
else for e in saw merle noise crawl snow items tomb; do r $e escena=$e; done
"$BL" -b -P hero_art/render_ctx.py -- out/ws36/surgery.png 1920 $N escena=amp h=.5625 lens=36 dist=12.4 tx=-1.6 tz=7.6 2>&1 | grep -E "^Error|LISTO"
r ban_guide escena=bench h=.3492 dist=15 tz=6.4 tx=-1.6; r ban_tomb escena=tomb h=.35 dist=33 tz=5.0 tx=-6 lens=46; fi
echo fin
