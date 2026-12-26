# solo las comprobaciones de encaje, con los modelos ya generados (legs_gen.sh). bash legs_check.sh
L=out/lp; W="$(cygpath -w "$PWD/$L")"; (python shell_probe.py > $L/shell.txt) & (python shell_probe.py tomb > $L/shell_tomb.txt) & bash legfit.sh & wait
for a in "Male R" "Female R" "Male L" "Female L"; do TOMB=1 python check_leg_fit.py "$W\\media_tomb" $a > "$L/tombfit/new_${a/ /}.txt" 2>&1 & done; wait
echo "zapato normal/tomb"; tail -qn1 $L/shell.txt $L/shell_tomb.txt; echo "normal"; tail -qn1 $L/fit_*.txt; echo "tomb"; tail -qn1 $L/tombfit/new_*.txt; grep -h MAL $L/fit_*.txt $L/tombfit/new_*.txt | cut -c1-120; echo fin
