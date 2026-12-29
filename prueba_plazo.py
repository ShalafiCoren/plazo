# -*- coding: utf-8 -*-
"""python -X utf8 -I prueba_plazo.py                 lo que hace plazo.py (unos 10 s)
python -X utf8 -I prueba_plazo.py --falso-hijo    además repite la prueba que explica por qué existe (hasta 2 min, crea miles de procesos)

`--falso-hijo` necesita el `kill` de Git Bash: lo busca en el PATH, y si no está ahí, usa la ruta de PLAZO_KILL.
La prueba solo cierra procesos que ha lanzado ella, y siempre por su número."""
import ctypes
import os
import shutil
import subprocess
import sys
import time
from ctypes import wintypes as w

AQUI = os.path.dirname(os.path.abspath(__file__))
NADA, PY = 0x08000000, sys.executable
KILL = os.environ.get("PLAZO_KILL") or shutil.which("kill") or r"C:\Program Files\Git\usr\bin\kill.exe"
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.CreateToolhelp32Snapshot.restype = w.HANDLE
k.OpenProcess.restype = w.HANDLE
mal = []


def bien(que, si, mas=""):
    print("  %s %s%s" % ("bien" if si else "MAL ", que, "  ->  %s" % (mas,) if mas != "" else ""))
    if not si:
        mal.append(que)


class E(ctypes.Structure):
    _fields_ = [("n", w.DWORD), ("u", w.DWORD), ("pid", w.DWORD), ("h", ctypes.c_void_p), ("m", w.DWORD), ("t", w.DWORD), ("p", w.DWORD), ("b", w.LONG), ("f", w.DWORD), ("exe", w.WCHAR * 260)]


def padres():
    """{pid: (pid del padre, nombre del ejecutable)} de todos los procesos, en una foto."""
    s, e, r = w.HANDLE(k.CreateToolhelp32Snapshot(2, 0)), E(), {}
    e.n = ctypes.sizeof(e)
    q = k.Process32FirstW(s, ctypes.byref(e))
    while q:
        r[e.pid] = (e.p, e.exe.lower())
        q = k.Process32NextW(s, ctypes.byref(e))
    k.CloseHandle(s)
    return r


def cierra(pid):
    h = w.HANDLE(k.OpenProcess(1, False, pid))
    k.TerminateProcess(h, 0)
    k.CloseHandle(h)


def plazo(*a, entra=None):
    t = time.time()
    r = subprocess.run([PY, "-I", os.path.join(AQUI, "plazo.py"), *a], input=entra, capture_output=True, encoding="utf-8", errors="replace", creationflags=NADA)
    return r.returncode, r.stdout, r.stderr, time.time() - t


def falso_hijo(como):
    """Pings con el padre muerto; un proceso nuevo coge el número de uno de esos padres; se corta el nuevo con `como`. ¿Sigue vivo el ping?

    Solo cuentan los pings de esta prueba: cada lanzador escribe el número del suyo. Se lanzan de cuatro en cuatro."""
    crea = "import subprocess; print(subprocess.Popen(['ping', '-n', '100', '127.0.0.1'], stdout=subprocess.DEVNULL, creationflags=0x08000000).pid)"
    mios = set()
    for _ in range(15):
        for p in [subprocess.Popen([PY, "-I", "-S", "-c", crea], stdout=subprocess.PIPE, creationflags=NADA) for _ in range(4)]:
            n = p.communicate()[0].strip()
            if n.isdigit():
                mios.add(int(n))
    t = padres()
    hijos = {pid: q for pid, (q, exe) in t.items() if pid in mios and exe == "ping.exe" and q not in t}
    de, tope, r = {q: pid for pid, q in hijos.items()}, time.time() + 45, None
    while time.time() < tope and r is None:
        p = subprocess.Popen(["cmd.exe", "/c", "pause"], creationflags=NADA | 4, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)      # 4: nace parado
        if p.pid in de and [x for x, (q, _) in padres().items() if q == p.pid] == [de[p.pid]]:      # solo si el único que caería es mi ping
            subprocess.run(como(p.pid), capture_output=True, creationflags=NADA)
            time.sleep(.5)
            r = de[p.pid] in padres()
        if p.poll() is None:
            p.kill()
        p.wait()
    for pid in mios:
        if padres().get(pid, (0, ""))[1] == "ping.exe":
            cierra(pid)
    return r


if __name__ == "__main__":
    c, s, _, _ = plazo("10", "cmd", "/c", "echo hola& exit 3")
    bien("devuelve lo que dice la orden y su código", (c, s.strip()) == (3, "hola"), (c, s.strip()))
    bien("lee lo que le entra", plazo("10", PY, "-c", "print(input()[::-1])", entra="abc\n")[1].strip() == "cba")
    c, s, e, t = plazo("1.5", PY, "-c", "import subprocess, time; print(subprocess.Popen(['ping', '-n', '88', '127.0.0.1'], stdout=-3).pid, flush=True); time.sleep(60)")
    bien("corta a su hora, con 124 y diciéndolo", c == 124 and t < 6 and "cortado" in e, "%d en %.1f s" % (c, t))
    time.sleep(.3)
    ping = int(s.split()[0]) if s.split() and s.split()[0].isdigit() else None
    bien("y corta también lo que había abierto", ping is not None and padres().get(ping, (0, ""))[1] != "ping.exe", "el ping %s" % ping)
    bien("entiende minutos y las opciones de timeout", plazo("-k", "5", "--foreground", "2m", PY, "-c", "print(7)")[1].strip() == "7")
    bien("sin plazo no hace nada", plazo("python")[0] == 125)
    bien("una orden que no existe da 127", plazo("5", "no-existe-esto")[0] == 127)
    if "--falso-hijo" in sys.argv:
        if not os.path.exists(KILL):
            bien("hace falta el kill de Git Bash (PATH o PLAZO_KILL)", False, KILL)
        else:
            r = falso_hijo(lambda n: [KILL, "-f", "-W", str(n)])
            bien("control: el kill de Git Bash cierra a uno ajeno", r is False, "no se ha dado el caso" if r is None else "")
            r = falso_hijo(lambda n: ["taskkill", "/PID", str(n), "/T", "/F"])
            bien("taskkill no", r is True, "no se ha dado el caso" if r is None else "")
    print("\n%s" % ("todo bien" if not mal else "MAL: " + "; ".join(mal)))
    sys.exit(bool(mal))
