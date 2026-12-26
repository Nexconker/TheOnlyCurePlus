# genera las piernas (cuerpo normal y Tomb) y pasa todas las comprobaciones. bash legs_all.sh
L=out/lp; W="$(cygpath -w "$PWD/$L")"; rm -rf $L/jLall $L/jLtomb
python lowpoly_legs.py prep > /dev/null & TOMB=1 python lowpoly_legs.py prep > /dev/null & wait
bash legs_gen.sh
grep -h "Error" $L/l_all.log $L/l_tomb.log; (python shaft_probe.py > $L/shaft.txt) & (python shell_probe.py > $L/shell.txt) & (python shell_probe.py tomb > $L/shell_tomb.txt) & bash legfit.sh & wait; cat $L/shell.txt $L/shell_tomb.txt; python shoe_opts.py & python shoe_opts.py tomb & wait
for a in "Male R" "Female R" "Male L" "Female L"; do TOMB=1 python check_leg_fit.py "$W\\media_tomb" $a > "$L/tombfit/new_${a/ /}.txt" 2>&1 & done; wait
echo "normal"; tail -qn1 $L/fit_*.txt; echo "tomb"; tail -qn1 $L/tombfit/new_*.txt; grep -h MAL $L/fit_*.txt $L/tombfit/new_*.txt | cut -c1-120
