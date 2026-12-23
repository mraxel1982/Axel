"""Dibujos del final: los dos pilotos junto a sus coches, el paseo hasta encontrarse (4 cuadros) y el abrazo (3 cuadros)."""
from hace_s3 import *
LZ = dict(rim=(-.85, .5, .12), rim2=(.85, .5, .12), key=(.10, .45, -1), amb=.05, kd=.30, k1=1.0, k2=1.0)
KP = dict(res=6, tol=1.1, amin=12, umbral=(.18, .50), tonos=(.24, .52, .88))
def paso(f, fem):
    """andar de perfil: 0 y 2 apoyo con un pie delante; 1 y 3 el otro pie pasa."""
    s = 1 if f < 2 else -1; a = dict(armL=((-.16, -1, .40), (-.05, -.80, .60)), armR=((.16, -1, -.42), (.08, -1, -.02))) if s > 0 else dict(armL=((-.16, -1, -.42), (-.08, -1, -.02)), armR=((.16, -1, .40), (.05, -.80, .60)))
    k = .86 if fem else 1.0
    if f % 2 == 0:
        F, B = ((.03, -1, .36 * k), (.0, -1, .08)), ((.03, -1, -.20 * k), (.0, -1, -.52 * k)); q = dict(pelvis=(0, .905, 0))
        q.update(dict(legR=F, legL=((-B[0][0], *B[0][1:]), B[1]), footR=(0, .22, 1), footL=(0, -.75, 1)) if s > 0 else dict(legL=((-F[0][0], *F[0][1:]), F[1]), legR=B, footL=(0, .22, 1), footR=(0, -.75, 1)))
    else:
        S, P = ((.03, -1, .03), (.0, -1, -.05)), ((.03, -1, .34 * k), (.0, -1, -.72 * k)); q = dict(pelvis=(0, .935, 0)); a = {n: tuple(tuple(c * (.45 if i == 2 else 1) for i, c in enumerate(v)) for v in w) for n, w in a.items()}
        q.update(dict(legR=S, legL=((-P[0][0], *P[0][1:]), P[1]), footL=(0, -.35, 1)) if s > 0 else dict(legL=((-S[0][0], *S[0][1:]), S[1]), legR=P, footR=(0, -.35, 1)))
    w = ((.0, .0, -.05), (.0, .03, -.10), (.0, .01, -.13), (.0, .04, -.08))[f]
    M = paso.M = fig(dict(q, **a, lean=(4, 0), head=(0, 2)), **(dict(fem=True, hair='largo', wind=(w[2] * -1, w[1], 0), h=1.68) if fem else dict(coat='capucha', hair='gorra', h=1.80))); return M.moved(yaw=-82 if fem else 82)
def quieto(f, fem):
    """de pie junto al coche, mirando la luna."""
    if fem: w = ((.05, .02, 0), (.11, .05, 0))[f]; return fig(POSES['cadera'], fem=True, hair='largo', wind=w, head=(-12, -12), h=1.68).moved(yaw=-14)
    return fig(dict(armL=((-.30, -1, -.08), (.35, -1, .35)), armR=((.30, -1, -.08), (-.35, -1, .35)), legL=((-.12, -1, 0), (-.05, -1, -.03)), legR=((.14, -1, .02), (.05, -1, -.03)), head=(12, -12)), coat='capucha', hair='gorra', h=1.80).moved(yaw=16)
def abrazo(f):
    """ella le rodea el cuello, el la cintura; se mecen."""
    sw = (-1.5, 0, 1.5)[f]; pe, pa = (-.140, 0, 0), (.112, 0, 0); ye, ya = 78, -84; w = ((.06, .01, -.02), (.12, .04, -.02), (.18, .03, -.02))[f]
    H = fig(dict(lean=(2, sw), legL=((-.10, -1, .04), (-.05, -1, -.04)), legR=((.12, -1, -.06), (.05, -1, -.06)), ikL=(loc((.215, 1.10, .10), pe, ye), (-.4, -1, .1)), ikR=(loc((.205, 1.02, -.13), pe, ye), (.4, -1, .1)), head=(0, 12)), coat='capucha', hair='gorra', h=1.80).moved(yaw=ye, pos=pe)
    S = fig(dict(lean=(3, -sw), legL=((-.07, -1, .02), (-.03, -1, -.04)), legR=((.07, -1, .10), (.03, -1, -.42)), footR=(0, -.8, 1), ikL=(loc((-.235, 1.50, -.10), pa, ya), (-.5, -.6, .3)), ikR=(loc((-.235, 1.52, .09), pa, ya), (.5, -.6, .3)), head=(0, -16)), fem=True, hair='largo', wind=w, h=1.68).moved(yaw=ya, pos=pa); return H, S
def hace(q):
    n, f = q; cam = CAM_()
    if n == 'abr':
        H, S = abrazo(f); D = Dib(); X = Mesh(); X.merge(H); X.merge(S); win = caja(X.join()[0], cam); gente(H, cam, win=win, D=D, luz=LZ, **KP); gente(S, cam, win=win, D=D, luz=LZ, pre='a_', **KP); return guarda(f'abr{f}', D)
    M = dict(wel=lambda: paso(f, 0), wella=lambda: paso(f, 1), qel=lambda: quieto(f, 0), qella=lambda: quieto(f, 1))[n](); return guarda(f'{n}{f}', gente(M, cam, luz=LZ, **KP)[0])
if __name__ == '__main__':
    t = time.time(); J = [('wel', f) for f in range(4)] + [('wella', f) for f in range(4)] + [('qel', 0), ('qella', 0), ('qella', 1)] + [('abr', f) for f in range(3)]; q = sys.argv[1:]; J = [j for j in J if not q or j[0] in q]
    with ProcessPoolExecutor(4) as ex: print(list(ex.map(hace, J)), round(time.time() - t, 1), 's')
