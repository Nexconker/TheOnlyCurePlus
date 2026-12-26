import sys; A=sys.argv[1:]
import json,numpy as np,sim_clothes as SC
src=json.load(open("out/sect_legs.json"))["Male/R"]; o=np.array(src["o"]); B=np.array([src["axis"],src["front"],src["down"]],float)
for m in A:
    v,f,u=SC.mesh("Skinned/Clothes/"+m); t=(v-o)@B.T*1000; k=v[:,0]*src["out"]>.01; hem=t[k,0].max(); h=t[k&(t[:,0]>hem-25)]
    print(m,"bajo de la pernera: t",h[:,0].min().round(),"a",hem.round(1),"ancho f/d",np.ptp(h[:,1]).round(),np.ptp(h[:,2]).round())
