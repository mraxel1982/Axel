"""poco.py: modo de poco detalle del juego (Low Detail Mode). Lo que lleva la marca "High Detail" (clave 103) solo existe con el modo apagado: con el encendido el juego ni lo crea.
Se marca lo que mas pesa y menos cuenta: brillos suaves, lluvia, hojas sueltas, humo de mas, nubes, reflejos y motas. Nunca el camino, los pinchos, las monedas, los coches ni la camara,
ni la pieza que otras usan como centro. Con el modo apagado el nivel es identico."""
from collections import defaultdict
ENVUELVE = {'put', 'rect', 'lin', '_tri', '_c', 'tri', 'quad', 'poly', 'box', 'disc', 'line', 'path', 'glow', 'aff', 'trap', 'sub', '<lambda>', '<listcomp>', '<genexpr>', 'junta'}
# funciones de dibujo de la calle y de la cinematica que se van enteras
FUERA = set('luz hoja folla pasto rocio lluvia gotas salpica vapor estelas viento_ aves espejo refleja reflejos reflejos2 nubarron nube banderines papel vetas grua ropa lejos fuegos raya orilla'.split())
# de estas se queda la mitad (una de cada dos piezas, en el orden en que se pintan)
MITAD = {'humo_'}
# aqui no se quita nada por pequeno: son mallas de triangulos o letras y se notaria el hueco
MALLA = set('estampa coche3 dib mechon rueda2 llanta persona persona_ gente uno perro gato mono texto flecha numero nitro llama bandas velo t_frente t_vidrio esquirla pinchos anillo orbe pad hueso cadena pol rueda caja marshal juez banderillero cono_ s8 T_ cubo3d corona grafiti'.split())
BRILLO = {'1888': .42, '1886': .42, '1887': .42, '1011': .25, '1835': .25, '1836': .25, '3637': .20}                # resplandores, degradados y rayos: con menos brillo que esto se van en el resto del nivel. Son lo que mas pantalla llena
def quien(a):
    """(funcion que dibuja, toda la cadena) de una linea del registro de autores."""
    p = [q for q in a.split('<') if q and q.strip('>') not in ENVUELVE]; return (p[0] if p else '?'), p
def marca(ob, autor, V, SC, prohibido, adorno):
    """pone la marca. prohibido(o): piezas que hacen algo mas que verse. V: medida de cada pieza (brillo, area, cuadros, primera y ultima vez que se ve)."""
    n = defaultdict(int); par = defaultdict(int)
    for i, o in enumerate(ob):
        if o['1'] not in adorno or o.get('103') == '1' or o.get('135') == '1' or i not in V or prohibido(o): continue
        b, s, _, a, z = V[i]; fn, p = quien(autor[i]) if i < len(autor) else ('?', []); nuevo = a >= 0 and (83.85 < a < 107.3 or 131.3 < a < 133.4); por = None
        if fn in FUERA and nuevo:
            if fn != 'luz' or (b < .45 and 'espejo' not in p): por = fn                              # el brillo ancho de los reflejos del piso se queda: son pocas piezas y dan la noche mojada
        elif fn in MITAD:
            par[tuple(p[:3])] += 1
            if par[tuple(p[:3])] % 2: por = fn
        elif fn in MALLA: pass
        elif o['1'] in BRILLO:
            if b < (.30 if nuevo else BRILLO[o['1']]): por = 'brillo suave'
        elif s < (14 if nuevo else 8) and b < .6: por = 'mota'
        if por: o['103'] = '1'; n[por] += 1
    return dict(n)
def marca_triggers(ob, tr, groups, gi, refs):
    """los triggers que solo mueven piezas marcadas tampoco hacen falta en ese modo."""
    by = defaultdict(list)
    for o in ob:
        for g in groups(o): by[g].append(o)
    n = 0
    while True:
        m = 0
        for o in ob:
            if o.get('103') == '1' or o['1'] not in ('901', '1346', '2067', '1007', '1049', '1347', '1268', '3662') or o.get('11') == '1' or '51' not in o: continue
            B = by.get(gi(o, 51), ())
            if B and all(q.get('103') == '1' for q in B): o['103'] = '1'; m += 1
        n += m
        if not m: return n
