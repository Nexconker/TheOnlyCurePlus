cd "/c/Users/nexco/CODING PARCHEO/TOCPlus/tools"; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
r(){ o=$1; w=$2; n=$3; shift 3; "$BL" -b -P ws_art/render_ws36.py -- out/ws36/$o.png $w $n "$@" 2>&1 | grep -E "LISTO|Error:|Traceback"; }
if [ $1 = A ]; then r tomb 1920 64 escena=tomb; r ban_kofi 1400 48 escena=surgeon h=.3333; r wear 1920 64 escena=wear; r ban_guide 1400 48 escena=reader h=.3492
elif [ $1 = C ]; then r traits 1920 64 escena=traits; r ban_tomb 1400 48 escena=tomb h=.35 dist=37 tz=5.3 tx=-6.5 lens=46
elif [ $1 = D ]; then r rules 1920 64 escena=rules; r tomb 1920 64 escena=tomb
else r snow 1920 64 escena=snow; r noise 1920 64 escena=noise; r ins_snow 1360 48 escena=inss; r ban_tomb 1400 48 escena=tomb h=.35 dist=37 tz=5.3 tx=-6.5 lens=46; fi; echo fin $1
