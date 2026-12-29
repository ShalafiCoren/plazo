# -*- coding: utf-8 -*-
"""Lo mismo que `timeout`, sin llevarse por delante otros programas.

    python -I plazo.py SEGUNDOS orden argumentos...        también 5m o 1h, y admite las opciones de `timeout`
    python -I plazo.py --abre http://... | C:/ruta/pagina.html      abre algo en el navegador predeterminado

El `kill` y el `timeout` de Git Bash cierran «los hijos» de un proceso mirando solo el número del padre. Windows
reutiliza esos números: si el padre de un programa ya ha terminado y otro proceso coge su número, ese programa cae
con él. `taskkill /T` comprueba además quién nació antes. Medido con pings en `prueba_plazo.py --falso-hijo`: con el
`kill` de Git Bash cae el proceso ajeno, con `taskkill /T` no.

Sale con el código de la orden, o con 124 si se acaba el plazo, como `timeout`.
"""
import re
import shutil
import subprocess
import sys

SIN_VENTANA = 0x08000000
UNIDAD = {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}


def segundos(t):
    m = re.fullmatch(r"(\d+\.?\d*|\.\d+)([smhd]?)", t)
    return float(m[1]) * UNIDAD[m[2]] if m else None


def abre(que):
    """Lo abre el Explorador, que está siempre en pie: así el navegador tiene un padre vivo y nadie hereda su número."""
    g = "$h=0; $e=(New-Object -ComObject Shell.Application).Windows().FindWindowSW(0,$null,8,[ref]$h,1); $e.Document.Application.ShellExecute('%s')" % que.replace("'", "''")
    return subprocess.run(["powershell", "-NoProfile", "-Command", g], creationflags=SIN_VENTANA).returncode


def main(a):
    if len(a) == 2 and a[0] == "--abre":
        return abre(a[1])
    while a and a[0].startswith("-"):                        # las opciones de `timeout` no hacen falta: taskkill corta siempre
        a = a[2:] if a[0] in ("-k", "-s", "--kill-after", "--signal") else a[1:]
    s = segundos(a[0]) if len(a) > 1 else None
    if s is None:
        print(__doc__)
        return 125
    try:
        p = subprocess.Popen([shutil.which(a[1]) or a[1]] + a[2:])
    except OSError as e:
        print("plazo.py: no puedo lanzar «%s»: %s" % (a[1], e), file=sys.stderr)
        return 127
    try:
        return p.wait(s or None)                             # con 0, sin plazo, como `timeout`
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=SIN_VENTANA)
        p.wait()
        print("plazo.py: %g segundos y no ha acabado; lo he cortado." % s, file=sys.stderr)
        return 124


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
