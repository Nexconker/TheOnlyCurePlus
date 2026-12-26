# genera todas las piernas (normal y Tomb), las pasa a la copia de trabajo y las aligera. bash legs_gen.sh
L=out/lp; W="$(cygpath -w "$PWD/$L")"; S="$(cygpath -w "$PWD/../stage")"; rm -rf $L/jLall $L/jLtomb
(python lowpoly_legs.py $L/jLall > $L/l_all.log 2>&1; python blender_to_x.py $L/jLall "$W\\media" | tail -n1) & (TOMB=1 python lowpoly_legs.py $L/jLtomb > $L/l_tomb.log 2>&1; python blender_to_x.py $L/jLtomb "$W\\media_tomb" | tail -n1) & wait; grep -h Error $L/l_all.log $L/l_tomb.log
cp $L/media/models_X/Prosthesis/*Leg*.X ../stage/TheOnlyCurePlus/42/media/models_X/Prosthesis/; cp $L/media_tomb/models_X/Prosthesis/*Leg*.X ../stage/TheOnlyCurePlusTombBody/42/media/models_X/Prosthesis/
python slim_models.py "$S\\TheOnlyCurePlus\\42\\media" "$S\\TheOnlyCurePlusTombBody\\42\\media" 2>&1 | tail -2; du -sm ../stage/*/42/media/models_X/Prosthesis
