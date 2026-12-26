ST="$(cygpath -w "$PWD/out/lp/media")"; for a in "Male R" "Female R" "Male L" "Female L"; do python check_leg_fit.py "${1:-$ST}" $a > "out/lp/fit_${a/ /}.txt" 2>&1 & done; wait
