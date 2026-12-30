"""tonemap comun: lineal -> pantalla (0..1). Curva suave que protege las altas luces y conserva el azul."""
import numpy as np
def tm(L, k=1.0, white=6.0, sat=1.0):
    L=np.maximum(0,L*k); Y=L.max(-1,keepdims=True)+1e-9
    y=Y*(1+Y/white**2)/(1+Y)            # Reinhard extendido sobre el canal maximo: no lava el color
    c=L/Y; d=np.clip((Y-1.2)/12,0,1)**.7*.75; c=c*(1-d)+d     # lo muy brillante tiende a blanco
    r=np.clip(y*c,0,1)
    r=np.where(r<=.0031308,12.92*r,1.055*r**(1/2.4)-.055)
    if sat!=1: g=r.mean(-1,keepdims=True); r=np.clip(g+(r-g)*sat,0,1)
    return r.astype(np.float32)
