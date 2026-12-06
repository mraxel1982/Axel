#!/usr/bin/env python3
"""Prueba de integración en el servidor oficial de Minecraft Bedrock (BDS para Linux).

Uso: python3 tools/bds_test.py /ruta/a/bedrock-server

Copia los paquetes a un mundo plano nuevo, arranca el servidor, ejecuta los comandos de prueba
(fases de la tormenta, granizo, rayos, Núcleo de Tormenta, centella, tornados, oleada, escombros y el
Apagón), reinicia el servidor a media tormenta, a medio tornado y a medio apagón, y revisa que no haya
errores de contenido ni de scripts. Sale con código 1 si algo falla.
"""
from __future__ import annotations

import json
import os
import queue
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVEL = "desastres_prueba"
# La versión que deben anunciar los scripts al cargar (la de package.json, que el build les pone).
VERSION = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
LOG_FILE = ROOT / "build" / "bds_test.log"
# Avisos del servidor que no tienen que ver con el add-on.
BENIGN = (
    "telemetry",
    "No CA certificates",
    "Network port occupied",
    "IPv6 not supported",
    "No targets matched selector",  # comandos de sintaxis lanzados sin jugadores
)


class Server:
    def __init__(self, bds: Path, log) -> None:
        self.bds = bds
        self.log = log
        self.lines: list[str] = []
        self.proc: subprocess.Popen[str] | None = None
        self.new_lines: queue.Queue[str] = queue.Queue()

    def start(self) -> None:
        env = dict(os.environ, LD_LIBRARY_PATH=str(self.bds))
        self.proc = subprocess.Popen(
            ["./bedrock_server"], cwd=self.bds, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, bufsize=1, env=env,
        )
        threading.Thread(target=self._read, daemon=True).start()
        self.wait_for(r"Server started", 180)

    def _read(self) -> None:
        assert self.proc and self.proc.stdout
        for raw in self.proc.stdout:
            line = raw.rstrip("\n")
            self.lines.append(line)
            self.log.write(line + "\n")
            self.log.flush()

    def mark(self) -> int:
        return len(self.lines)

    def send(self, command: str) -> int:
        assert self.proc and self.proc.stdin
        mark = self.mark()
        self.log.write(f">>> {command}\n")
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()
        return mark

    def wait_for(self, pattern: str, timeout: float, since: int = 0) -> str:
        rx = re.compile(pattern)
        end = time.time() + timeout
        while time.time() < end:
            for line in self.lines[since:]:
                if rx.search(line):
                    return line
            if self.proc and self.proc.poll() is not None:
                break
            time.sleep(0.2)
        raise AssertionError(f"no apareció /{pattern}/ en {timeout:.0f} s")

    def expect(self, command: str, pattern: str, timeout: float = 15) -> str:
        line = self.wait_for(pattern, timeout, self.send(command))
        print(f"  ok  {command}  →  {line.split('[Desastres]')[-1].strip()[:90]}")
        return line

    def stop(self) -> None:
        if not self.proc or self.proc.poll() is not None:
            return
        self.send("stop")
        try:
            self.proc.wait(90)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def set_properties(bds: Path) -> None:
    props = bds / "server.properties"
    wanted = {
        "level-name": LEVEL,
        "level-type": "FLAT",
        "gamemode": "creative",
        "allow-cheats": "true",
        "content-log-console-output-enabled": "true",
        "content-log-file-enabled": "false",
        "content-log-level": "info",
        "online-mode": "false",
        "allow-list": "false",
    }
    lines, seen = [], set()
    for line in props.read_text().splitlines():
        key = line.split("=", 1)[0].strip()
        if key in wanted:
            lines.append(f"{key}={wanted[key]}")
            seen.add(key)
        else:
            lines.append(line)
    lines += [f"{k}={v}" for k, v in wanted.items() if k not in seen]
    props.write_text("\n".join(lines) + "\n")


def install_packs(bds: Path) -> None:
    for kind, src, folder in (("behavior", ROOT / "packs/BP", "desastres_bp"), ("resource", ROOT / "packs/RP", "desastres_rp")):
        dst = bds / f"{kind}_packs" / folder
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
    world = bds / "worlds" / LEVEL
    shutil.rmtree(world, ignore_errors=True)
    world.mkdir(parents=True)
    for kind, pack in (("behavior", "BP"), ("resource", "RP")):
        header = json.loads((ROOT / "packs" / pack / "manifest.json").read_text())["header"]
        (world / f"world_{kind}_packs.json").write_text(
            json.dumps([{"pack_id": header["uuid"], "version": header["version"]}], indent=2)
        )


# --------------------------------------------------------------------------- NBT (level.dat)
# Bedrock guarda level.dat como NBT little-endian con una cabecera de 8 bytes (versión, largo).
# Solo hace falta para activar "Beta APIs" en el mundo de prueba (los jugadores simulados lo piden).

_SCALARS = {1: "<b", 2: "<h", 3: "<i", 4: "<q", 5: "<f", 6: "<d"}


def _read_str(b: bytes, i: int) -> tuple[str, int]:
    (n,) = struct.unpack_from("<H", b, i)
    return b[i + 2 : i + 2 + n].decode("utf-8"), i + 2 + n


def _read_payload(t: int, b: bytes, i: int):
    if t in _SCALARS:
        fmt = _SCALARS[t]
        return struct.unpack_from(fmt, b, i)[0], i + struct.calcsize(fmt)
    if t == 8:
        return _read_str(b, i)
    if t in (7, 11, 12):
        (n,) = struct.unpack_from("<i", b, i)
        size = {7: 1, 11: 4, 12: 8}[t]
        return (t, b[i + 4 : i + 4 + n * size]), i + 4 + n * size
    if t == 9:
        et, n = b[i], struct.unpack_from("<i", b, i + 1)[0]
        i += 5
        items = []
        for _ in range(n):
            v, i = _read_payload(et, b, i)
            items.append(v)
        return ("list", et, items), i
    if t == 10:
        out: dict = {}
        while True:
            ct = b[i]
            i += 1
            if ct == 0:
                return out, i
            name, i = _read_str(b, i)
            v, i = _read_payload(ct, b, i)
            out[name] = (ct, v)
    raise ValueError(f"tipo NBT desconocido {t}")


def _write_str(s: str) -> bytes:
    raw = s.encode("utf-8")
    return struct.pack("<H", len(raw)) + raw


def _write_payload(t: int, v) -> bytes:
    if t in _SCALARS:
        return struct.pack(_SCALARS[t], v)
    if t == 8:
        return _write_str(v)
    if t in (7, 11, 12):
        size = {7: 1, 11: 4, 12: 8}[t]
        return struct.pack("<i", len(v[1]) // size) + v[1]
    if t == 9:
        _, et, items = v
        return bytes([et]) + struct.pack("<i", len(items)) + b"".join(_write_payload(et, x) for x in items)
    if t == 10:
        return b"".join(bytes([ct]) + _write_str(k) + _write_payload(ct, cv) for k, (ct, cv) in v.items()) + b"\x00"
    raise ValueError(t)


def enable_beta_apis(level_dat: Path) -> None:
    data = level_dat.read_bytes()
    version = struct.unpack_from("<i", data, 0)[0]
    assert data[8] == 10, "level.dat no empieza con un compound"
    _, i = _read_str(data, 9)
    root, _ = _read_payload(10, data, i)
    exp = root.get("experiments", (10, {}))[1]
    exp["gametest"] = (1, 1)
    exp["experiments_ever_used"] = (1, 1)
    exp["saved_with_toggled_experiments"] = (1, 1)
    root["experiments"] = (10, exp)
    body = bytes([10]) + _write_str("") + _write_payload(10, root)
    level_dat.write_bytes(struct.pack("<ii", version, len(body)) + body)


def add_test_pack(bds: Path) -> None:
    src = ROOT / "tools" / "bds_testpack"
    dst = bds / "behavior_packs" / "desastres_prueba_bp"
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)
    header = json.loads((src / "manifest.json").read_text())["header"]
    lst = bds / "worlds" / LEVEL / "world_behavior_packs.json"
    packs = json.loads(lst.read_text())
    packs.append({"pack_id": header["uuid"], "version": header["version"]})
    lst.write_text(json.dumps(packs, indent=2))


def problems(lines: list[str]) -> list[str]:
    bad = []
    for line in lines:
        low = line.lower()
        is_problem = (
            re.search(r"\b(ERROR|WARN(ING)?)\b", line)
            or "[desastres] error" in low
            or ("[scripting]" in low and "error" in low)
        )
        if is_problem and not any(b.lower() in low for b in BENIGN):
            bad.append(line)
    return bad


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    bds = Path(sys.argv[1]).resolve()
    if not (bds / "bedrock_server").exists():
        print(f"no encuentro bedrock_server en {bds}")
        return 2
    if not (ROOT / "packs/BP/scripts/main.js").exists():
        print("falta packs/BP/scripts/main.js: corre npm run build")
        return 2
    set_properties(bds)
    install_packs(bds)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    all_lines: list[str] = []
    with LOG_FILE.open("w") as log:
        # ----------------------------------------------------------- primera sesión
        print("1) servidor nuevo, mundo plano: fases, granizo, Núcleo")
        s = Server(bds, log)
        try:
            s.start()
            s.wait_for(rf"\[Desastres\] cargado v{re.escape(VERSION)}", 30)
            print(f"  ok  scripts cargados (v{VERSION})")
            # Sin mobs naturales: los zombis que salen con la lluvia o la noche del Apagón matarían a los
            # jugadores simulados (que no se mueven) antes de que la prueba vea lo que busca.
            s.expect("gamerule domobspawning false", r"(?i)domobspawning")
            # Área siempre cargada que cubre todo el recorrido de los tornados (correa de 64 bloques).
            s.send("tickingarea add -64 -64 -64 63 0 63 prueba")
            time.sleep(5)
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: sin tormenta")
            mark = s.mark()
            s.expect("scriptevent desastres:tormenta fuerte", r"\[Desastres\] tormenta iniciada: fuerte \(debug\), granizo 1, tornados [12]\+[23]$")
            try:
                # Una tormenta nueva se anuncia con su título ("Se nubla el cielo"), no como reanudada.
                s.wait_for(r"\[Desastres\] fase nubes$", 5, mark)
                print("  ok  la tormenta nueva se anuncia desde las nubes")
            except AssertionError as e:
                failures.append(f"sesión 1: anuncio de la tormenta nueva: {e}")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: fuerte · nubes")
            s.expect("scriptevent desastres:rayo 4 -60 4", r"\[Desastres\] rayo en 4\.0 -60\.0 4\.0")
            s.expect("setblock 8 -60 8 desastres:nucleo_tormenta", r"\[Desastres\] núcleo colocado en 8 -60 8")
            s.wait_for(r"\[Desastres\] núcleo: rayo gigante en 8 -60 8", 10)
            print("  ok  el núcleo se cargó (con su aura) y recibió el rayo gigante")
            s.expect("scriptevent desastres:centella 20 -58 20", r"\[Desastres\] centella en 20\.0 -58\.0 20\.0")
            mark = s.mark()
            s.expect("scriptevent desastres:tormenta adelantar", r"\[Desastres\] fase adelantada: Llovizna")
            s.wait_for(r"\[Desastres\] fase llovizna$", 5, mark)
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: fuerte · llovizna")
            s.expect("scriptevent desastres:tormenta adelantar", r"\[Desastres\] fase adelantada: Tormenta")
            s.wait_for(r"\[Desastres\] rayo al núcleo en 8 -60 8", 20, s.mark())
            print("  ok  en plena tormenta el núcleo atrae rayos")
            s.expect("scriptevent desastres:granizo", r"\[Desastres\] granizo por 30 s")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: fuerte · tormenta .* granizo 1\.00")
            s.expect("scriptevent desastres:tornado", r"\[Desastres\] tornado: no hay dónde")
            s.expect("scriptevent desastres:tormenta extrema", r"\[Desastres\] tormenta cambiada a extrema \(debug\)")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · tormenta")
            s.expect("scriptevent desastres:rayo", r"\[Desastres\] rayo: no hay dónde")
            time.sleep(7)  # el estado se guarda cada 5 s
            s.wait_for(r"próxima tormenta natural en", 30)
            print("  ok  tormentas naturales programadas")
        except AssertionError as e:
            failures.append(f"sesión 1: {e}")
        finally:
            s.stop()
            all_lines += s.lines
        # ----------------------------------------------------------- reinicio + jugadores simulados + tornados
        print("2) reinicio a media tormenta, jugadores simulados, tornados y escombros")
        enable_beta_apis(bds / "worlds" / LEVEL / "level.dat")
        add_test_pack(bds)
        s = Server(bds, log)
        try:
            s.start()
            s.wait_for(r"\[Desastres\] tormenta reanudada: extrema en el tick \d+", 30)
            s.wait_for(r"\[Desastres\] fase tormenta \(reanudada\)$", 10)
            print("  ok  la tormenta se reanudó (y se avisa como reanudada)")
            time.sleep(3)
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · tormenta")
            # Comandos que el script usa con jugadores: que la sintaxis sea válida.
            for cmd in ("fog @a push desastres:tormenta_2 desastres_tormenta", "fog @a push desastres:tornado desastres_tormenta",
                        "fog @a push desastres:polvo_3_2 desastres_tormenta",
                        "fog @a remove desastres_tormenta", "camerashake add @a 0.60 0.45 positional"):
                line = s.wait_for(r"No targets matched|Syntax error|Unknown command|\S", 10, s.send(cmd))
                if "Syntax error" in line or "Unknown command" in line:
                    raise AssertionError(f"comando inválido: {cmd} → {line}")
            print("  ok  sintaxis de fog y camerashake")
            s.expect("scriptevent prueba:jugador supervivencia 0 -60 0", r"\[Prueba\] jugador simulado Prueba1")
            s.expect("scriptevent prueba:jugador creativo 40 -60 40", r"\[Prueba\] jugador simulado Prueba2")
            s.expect("setblock 24 -60 0 lightning_rod", r"")
            s.expect("scriptevent desastres:rayo 26 -60 2", r"\[Desastres\] rayo desviado al pararrayos en 24 -60 0")
            s.wait_for(r"\[Desastres\] pararrayos reconocidos: [1-8]", 5)
            print("  ok  pararrayos reconocidos y desvían el rayo")
            s.expect("scriptevent desastres:centella", r"\[Desastres\] centella en")
            s.expect("scriptevent desastres:tornado 20 -60 -10", r"\[Desastres\] tornado en 20\.0 -10\.0")
            time.sleep(3)
            for _ in range(5):
                # Rayos justo encima del tornado (5 × 5 de daño > 20 de vida): no debe recibir daño ni morir.
                s.expect("scriptevent prueba:rayo_tornado", r"\[Prueba\] rayo a [1-9]\d* tornados")
                time.sleep(1.5)
            s.expect("scriptevent prueba:donde", r"\[Prueba\] Prueba1 en")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · tormenta .* tornados 1 ")
            mark = s.mark()
            s.expect("scriptevent desastres:tormenta oleada", r"\[Desastres\] oleada de [1-5] tornados en 6 s")
            s.wait_for(r"\[Desastres\] aviso de tornado: [1-5]", 5, mark)
            s.wait_for(r"\[Desastres\] tornado en -?\d+ -?\d+ -?\d+ \(escala", 15, s.mark())
            print("  ok  calma tensa y luego bajan los tornados de la oleada")
            for _ in range(4):
                time.sleep(6)
                s.expect("scriptevent prueba:donde", r"\[Prueba\] Prueba1 en")
            # Dificultad mortal: el jugador en survival tiene que haber perdido vida (menos de 20).
            s.expect("scriptevent prueba:vida", r"\[Prueba\] Prueba1 vida 1?\d(\.\d+)?$")
            print("  ok  el jugador en survival pierde vida con los tornados")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · tormenta .* tornados [2-9] .* escombros \d+/[1-9]\d*")
            print("  ok  los tornados arrancan bloques y avientan escombros")
            # Efectos de la v3.1: que corran sin errores de script (los colores y formas se ven en el juego).
            s.expect("scriptevent desastres:efecto transformador", r"\[Desastres\] destellos en [1-9]\d* tornados")
            s.expect("scriptevent desastres:efecto pared", r"\[Desastres\] pared de lluvia enfrente")
            s.expect("scriptevent desastres:efecto arcoiris", r"\[Desastres\] (arcoíris y rayos de sol|arcoíris: solo de día)")
            time.sleep(2)
            print("  ok  destellos de transformador, pared de lluvia y arcoíris")
            # Se apaga con los tornados en el suelo: al volver deben borrarse.
        except AssertionError as e:
            failures.append(f"sesión 2: {e}")
        finally:
            s.stop()
            all_lines += s.lines
        # ----------------------------------------------------------- reinicio a medio tornado
        print("3) reinicio a medio tornado: se borran los que quedaron, la tormenta termina y se va la luz")
        daytime_before: int | None = None
        s = Server(bds, log)
        try:
            s.start()
            s.wait_for(r"\[Desastres\] tormenta reanudada: extrema en el tick \d+", 30)
            time.sleep(6)
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · tormenta .* tornados 0 .* huérfanos borrados [1-9]\d*")
            print("  ok  no quedó ningún tornado viejo")
            # En creativo: el tornado de al lado no lo mata antes de que empiece la persecución.
            s.expect("scriptevent prueba:jugador creativo 0 -60 0", r"\[Prueba\] jugador simulado Prueba1")
            s.expect("scriptevent desastres:tornado -15 -60 5", r"\[Desastres\] tornado en -15\.0 5\.0")
            time.sleep(3)
            s.expect("scriptevent desastres:tormenta adelantar", r"\[Desastres\] fase adelantada: Se aleja")
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: extrema · alejandose")
            mark = s.mark()
            s.expect("scriptevent desastres:tormenta adelantar", r"\[Desastres\] fase adelantada: fin")
            s.wait_for(r"\[Desastres\] tormenta terminada: extrema \(fin\)", 5, mark)
            # Al terminar sola, se va la luz (el Apagón empieza 3 s después, ya leído el título).
            s.wait_for(r"\[Desastres\] apagón empieza: (normal|enojado) \(tormenta\)$", 5, mark)
            line = s.expect("time query daytime", r"Daytime is \d+")
            daytime_before = int(re.search(r"Daytime is (\d+)", line).group(1))
            print(f"  ok  al terminar la tormenta empieza el Apagón (hora {daytime_before})")
            time.sleep(7)  # los tornados se recogen en cuerda (4.5 s) y se quitan
            s.expect("scriptevent desastres:tormenta estado", r"\[Desastres\] estado: sin tormenta · tornados 0")
            print("  ok  al terminar, los tornados se recogen en cuerda y desaparecen")
            s.wait_for(r"\[Desastres\] apagón: persecución$", 20, mark)
            s.expect("scriptevent desastres:apagon estado", r"\[Desastres\] estado: apagón (normal|enojado) · persecución · ")
            line = s.expect("time query daytime", r"Daytime is \d+")
            if not 18000 <= int(re.search(r"Daytime is (\d+)", line).group(1)) < 21000:
                raise AssertionError(f"durante el Apagón no es de noche: {line}")
            print("  ok  persecución a medianoche; se apaga el servidor a la mitad")
            time.sleep(2)
        except AssertionError as e:
            failures.append(f"sesión 3: {e}")
        finally:
            s.stop()
            all_lines += s.lines
        # ----------------------------------------------------------- reinicio a medio apagón
        print("4) reinicio a medio apagón: vuelve la hora; atrapa, se detiene y una tormenta lo corta")
        s = Server(bds, log)
        try:
            s.start()
            s.wait_for(r"\[Desastres\] apagón: se limpió lo que quedó de antes$", 30)
            time.sleep(3)
            line = s.expect("time query daytime", r"Daytime is \d+")
            daytime = int(re.search(r"Daytime is (\d+)", line).group(1))
            if daytime_before is None or not 0 <= (daytime - daytime_before) % 24000 < 1200:
                raise AssertionError(f"no volvió la hora de antes del Apagón ({daytime_before} → {daytime})")
            s.expect("scriptevent prueba:contar desastres:apagon", r"\[Prueba\] desastres:apagon: 0$")
            s.expect("scriptevent desastres:apagon estado", r"\[Desastres\] apagón: no hay$")
            print(f"  ok  al cargar volvió la hora ({daytime}) y no quedó la criatura")
            s.expect("scriptevent prueba:jugador supervivencia 0 -60 0", r"\[Prueba\] jugador simulado Prueba1")
            mark = s.mark()
            s.expect("scriptevent desastres:apagon enojado", r"\[Desastres\] apagón enojado: empieza$")
            s.wait_for(r"\[Desastres\] apagón empieza: enojado \(comando\)$", 5, mark)
            s.wait_for(r"\[Desastres\] apagón: persecución$", 20, mark)
            s.expect("scriptevent prueba:contar desastres:apagon", r"\[Prueba\] desastres:apagon: 1$")
            s.wait_for(r"\[Desastres\] apagón: atrapó a Prueba1$", 60, mark)
            s.wait_for(r"\[Prueba\] jugador muere Prueba1", 5, mark)
            s.wait_for(r"\[Desastres\] apagón terminó: atrapó$", 10, mark)
            s.expect("scriptevent prueba:contar desastres:apagon", r"\[Prueba\] desastres:apagon: 0$")
            print("  ok  la enojada atrapa al jugador en survival, muere y todo vuelve")
            s.expect("scriptevent desastres:apagon normal", r"\[Desastres\] apagón normal: empieza$")
            s.expect("scriptevent desastres:apagon normal", r"\[Desastres\] apagón: ya hay uno$")
            s.expect("scriptevent desastres:apagon estado", r"\[Desastres\] estado: apagón normal · intro · ")
            s.expect("scriptevent desastres:apagon parar", r"\[Desastres\] apagón detenido$")
            s.wait_for(r"\[Desastres\] apagón terminó: detenido \(comando\)$", 5)
            s.expect("scriptevent desastres:apagon parar", r"\[Desastres\] apagón: no hay$")
            print("  ok  el comando lo inicia, dice el estado y lo detiene")
            mark = s.mark()
            s.expect("scriptevent desastres:apagon normal", r"\[Desastres\] apagón normal: empieza$")
            time.sleep(2)
            s.expect("scriptevent desastres:tormenta debil", r"\[Desastres\] tormenta iniciada: debil \(debug\)")
            s.wait_for(r"\[Desastres\] apagón terminó: detenido \(tormenta\)$", 5, mark)
            s.expect("scriptevent desastres:apagon normal", r"\[Desastres\] apagón: hay una tormenta \(detenla primero\)$")
            s.expect("scriptevent desastres:tormenta detener", r"\[Desastres\] tormenta detenida")
            print("  ok  una tormenta nueva detiene el Apagón, y no empieza durante una tormenta")
        except AssertionError as e:
            failures.append(f"sesión 4: {e}")
        finally:
            s.stop()
            all_lines += s.lines
    deaths = [l for l in all_lines if "[Prueba] MUERE desastres:" in l]
    if deaths:
        failures.append("entidades del add-on que murieron como mobs:\n    " + "\n    ".join(d.split("[Prueba]")[-1].strip() for d in deaths[:20]))
    bad = problems(all_lines)
    if bad:
        failures.append("errores o avisos en el registro:\n    " + "\n    ".join(bad[:40]))
    if failures:
        print("FALLÓ:")
        for f in failures:
            print(" -", f)
        print(f"registro completo: {LOG_FILE.relative_to(ROOT)}")
        return 1
    print(f"OK: sin errores de contenido ni de scripts ({len(all_lines)} líneas, registro en {LOG_FILE.relative_to(ROOT)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
