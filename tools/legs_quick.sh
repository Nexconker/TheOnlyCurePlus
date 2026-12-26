# prueba rapida: derecha, tobillo y pantorrilla. bash legs_quick.sh
L=out/lp; W="$(cygpath -w "$PWD/$L")"; rm -rf $L/jq; python lowpoly_legs.py $L/jq mechLeg_R,medicalLeg_R,cyberLeg_R,mechLegAnkle_R,medicalLegAnkle_R,cyberLegAnkle_R > $L/l_q.log 2>&1; cat $L/l_q.log; python blender_to_x.py $L/jq "$W\\media" | tail -n1; python shoe_demo2.py Male & python shoe_demo2.py Female & wait
