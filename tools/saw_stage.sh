# solo la motosierra, sin rehacer lo demas: bash saw_stage.sh
export TOC_MEDIA="$(cygpath -w "$PWD/out/lp/media")"; rm -rf out/lp/jS; python lowpoly_arms.py out/fit.json out/lp/jS headChainsaw && python make_lowpoly_tex.py "$TOC_MEDIA" && python blender_to_x.py out/lp/jS "$TOC_MEDIA" | tail -1 && { bash act_sheet.sh saw 3 660 & bash act_sheet.sh sawc 3 660 & wait; }
