# plazo

Run a command on Windows with a time limit, like GNU `timeout`, without killing an unrelated process by mistake.

## Why

Git Bash's `kill` and `timeout` find the children of a process by looking only at the parent process ID.
Windows reuses process IDs. When a program's parent has already exited and a new process receives that old ID,
killing the "tree" of the new process also kills the unrelated program. A typical victim is a browser that a
short-lived launcher started hours ago. Nothing logs an error: the program simply disappears.

`taskkill /PID n /T /F` does not have this problem: it also checks which process was created first. `plazo.py`
starts the command and, when the time runs out, stops it and its whole tree with `taskkill /T`.

The demonstration test (`prueba_plazo.py --falso-hijo`) reproduces both behaviours with `ping` processes whose
parent has exited: Git Bash's `kill` takes the unrelated `ping` down, `taskkill /T` leaves it alone.

## Requirements

- Windows 10 or 11.
- Python 3.8 or newer (tested with 3.12). Standard library only.
- Git for Windows, only for the optional `--falso-hijo` demonstration.

## Installation

Copy `plazo.py` anywhere. There is nothing to install.

## Usage

```
python -I plazo.py 60 python long_job.py         stop the command after 60 seconds
python -I plazo.py 5m some-command arg1 arg2      units: s, m, h, d
python -I plazo.py -k 5 --foreground 2m cmd /c x  GNU timeout options are accepted and ignored
python -I plazo.py 0 some-command                 0 means no limit, as in timeout
python -I plazo.py --abre http://127.0.0.1:8000/  open a URL or a file in the default browser
```

Exit codes follow GNU `timeout`: the command's own code, `124` when the time ran out, `125` for bad usage and
`127` when the command cannot be started.

`--abre` opens the URL or file through Explorer's `ShellExecute`. The browser's parent is then Explorer, which is
always running, and not a short-lived process whose ID could be reused later.

## Tests

Run them from this folder:

```
python -X utf8 -I prueba_plazo.py                about 10 seconds
python -X utf8 -I prueba_plazo.py --falso-hijo   adds the ID-reuse demonstration: up to 2 minutes,
                                                 creates thousands of short-lived processes
```

`--falso-hijo` looks for Git Bash's `kill` on the `PATH`. If it is somewhere else, set `PLAZO_KILL` to its full
path. The tests only stop processes they started themselves, always by process ID.

## Limits

- Windows only: it relies on `taskkill`, and `--abre` relies on PowerShell and Explorer.
- There is no graceful stop. The command and its tree are always force-killed (`/F`); the signal options of
  GNU `timeout` are ignored.
- Processes that the command starts outside its own tree are not stopped. Examples: programs launched through
  Explorer, a service or a scheduled task.
- The tests do not cover `--abre`, because it opens a window.

## En español

`plazo.py` hace lo mismo que `timeout`: lanza una orden y la corta cuando se le acaba el tiempo. La corta con
`taskkill /T`, que no cierra por error un programa ajeno cuando Windows reutiliza el número de un proceso. El `kill`
y el `timeout` de Git Bash sí lo hacen, y la prueba `prueba_plazo.py --falso-hijo` lo demuestra con pings.

Uso: `python -I plazo.py 60 orden argumentos`. Pruebas: `python -X utf8 -I prueba_plazo.py`, desde esta carpeta.
Solo funciona en Windows.
