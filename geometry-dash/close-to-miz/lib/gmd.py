"""Lectura/escritura de archivos .gmd (Geometry Dash)."""
import base64, gzip, zlib, re, sys

def b64d(s):
    s = s.strip().replace('-', '+').replace('_', '/')
    s += '=' * (-len(s) % 4)
    return base64.b64decode(s)

def read_gmd(path):
    raw = open(path, 'rb').read().decode('utf-8', 'replace')
    return raw

def parse_plist(raw):
    # claves y valores planos (sin anidar)
    out = []
    for m in re.finditer(r'<k>([^<]+)</k>\s*(?:<(s|i|r|string|integer|real)>([^<]*)</\2>|<(t|true|false)\s*/>)', raw):
        k, t, v, b = m.groups()
        out.append((k, t or b, v if t else True))
    return out

def decode_level(s):
    d = b64d(s)
    try:
        return gzip.decompress(d).decode('utf-8', 'replace')
    except Exception:
        try:
            return zlib.decompress(d, -15).decode('utf-8', 'replace')
        except Exception:
            return zlib.decompress(d).decode('utf-8', 'replace')

def load(path):
    raw = read_gmd(path)
    kv = parse_plist(raw)
    d = {k: v for k, t, v in kv}
    lvl = decode_level(d['k4']) if 'k4' in d else None
    return raw, kv, lvl

def parse_objs(lvl):
    parts = lvl.split(';')
    head = parts[0]
    objs = []
    for p in parts[1:]:
        if not p:
            continue
        f = p.split(',')
        objs.append({f[i]: f[i + 1] for i in range(0, len(f) - 1, 2)})
    return head, objs
