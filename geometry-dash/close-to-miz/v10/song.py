"""Mapa real de la cancion (126 BPM): que suena en cada semicorchea de cada compas, frases, acordes y huecos."""
from core import BEAT
Q = BEAT / 4
def tq(bar, s=0): return (bar * 16 + s) * Q
def kick(b):
    if b < 7 or b in (7, 39, 55) or 48 <= b < 55 or b >= 72: return []
    if 40 <= b < 48: return [0, 8]
    if b in (64, 65): return [0]
    return [0, 4, 8, 12]
def clap(b): return [4, 12] if (8 <= b < 39 or 56 <= b < 64 or 66 <= b < 72) else []
def hat(b):
    if 8 <= b < 39 or 56 <= b < 64 or 66 <= b < 72: return [2, 6, 10, 14]
    if b == 39: return [0, 2, 3, 4, 6]
    if b in (43, 47): return [2, 4, 6]
    if 40 <= b < 48: return [2, 4, 6, 8, 14]
    if b in (64, 65): return [0, 2, 4, 6, 8, 10, 11, 12, 14]
    return []
def stab(b): return [3, 9] if (8 <= b < 39 or 56 <= b < 64 or 66 <= b < 72) else []
def pluck(b): return [0, 3, 6, 8, 11, 14] if 72 <= b < 78 else [0, 6, 11] if b == 78 else []
def chord(b):
    """acorde del compas: D, F#, B y los giros"""
    if b in (7, 55): return 'F#'
    if b in (47,): return 'G#'
    if b < 64: return ('D', 'D', 'F#', 'B')[b % 4]
    return ('D', 'D', 'F#', 'B')[b % 4]
HUE = {'D': 0, 'F#': 6, 'B': -6, 'G#': 8}
