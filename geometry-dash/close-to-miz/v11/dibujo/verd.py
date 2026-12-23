"""verd.py salida.png nombre[,nombre...] ... : cada argumento es una vineta con uno o varios dibujos superpuestos"""
import sys, json; from PIL import Image, ImageDraw
RG = {'azul': ((0, (.002, .005, .018)), (.18, (.006, .018, .085)), (.42, (.018, .085, .40)), (.62, (.05, .23, .86)), (.80, (.26, .55, 1)), (1, (.86, .95, 1))), 'rosa': ((0, (.012, .002, .016)), (.18, (.075, .008, .060)), (.42, (.36, .022, .19)), (.62, (.86, .08, .36)), (.80, (1, .38, .60)), (1, (1, .90, .95))), 'gris': ((0, (.004, .006, .016)), (.18, (.016, .024, .062)), (.42, (.07, .11, .24)), (.62, (.22, .33, .58)), (.80, (.50, .66, .92)), (1, (.92, .97, 1)))}
def ramp(v, n):
    for (a, c), (b, d) in zip(RG[n], RG[n][1:]):
        if v <= b: k = (v - a) / (b - a); return tuple(x + (y - x) * k for x, y in zip(c, d))
    return RG[n][-1][1]
RG['piel'] = ((0, (.03, .010, .035)), (.18, (.16, .055, .13)), (.42, (.48, .20, .27)), (.62, (.84, .46, .44)), (.80, (1, .72, .62)), (1, (1, .94, .90))); RG['pelo'] = ((0, (.010, .004, .022)), (.18, (.040, .016, .085)), (.42, (.14, .06, .28)), (.62, (.36, .18, .62)), (.80, (.62, .46, .95)), (1, (.92, .86, 1)))
def col(t, v, n):
    if t in ('piel', 'pelo'): return ramp(v, t)
    if t == 'ojos': return (.02, .015, .06)
    if t == 'labios': return (.86, .16, .32)
    if t in ('piloto',): return (1, .15, .4)
    if t in ('faro', 'drl', 'matricula', 'objeto'): return (.75, .88, 1)
    if t == 'chapa': return ramp(v, 'rosa' if 'rosa' in n else 'azul')
    if t in ('gorra',): return ramp(v, 'rosa')
    if t == 'ropa': return ramp(v, 'rosa' if 'ella' in n else 'azul')
    return ramp(v, 'gris')
def pinta(names, x0, y0, x1, y1, W, bg=(12, 20, 62)):
    k = 2 * W / (x1 - x0); im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), bg); d = ImageDraw.Draw(im); P = lambda x, y: ((x - x0) * k, (y1 - y) * k)
    for n in names:
        for q in json.load(open('../arte/' + n + '.json')):
            c = tuple(int(255 * x) for x in col(q['tag'], q['v'], n))
            for t in q.get('T', ()): d.polygon([P(t[i], t[i + 1]) for i in (0, 2, 4)], fill=c)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
def main():
    I = [pinta(a.split(','), -356, -160, 356, 160, 712) for a in sys.argv[2:]]
    c = 3 if len(I) > 4 else 2; W = 640; H = 288; o = Image.new('RGB', (c * W, -(-len(I) // c) * H))
    for i, q in enumerate(I): o.paste(q.resize((W, H), Image.LANCZOS), ((i % c) * W, (i // c) * H))
    o.save(sys.argv[1])
if __name__ == '__main__': main()
