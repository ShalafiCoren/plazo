# Notas de la copia: plazo

Original: `tools\plazo` (3 ficheros). El original no se ha modificado.

## Ficheros

| fichero | estado | motivo |
|---|---|---|
| `plazo.py` | copiado y limpio | el programa |
| `prueba_plazo.py` | copiado, limpio y corregido | las pruebas; los arreglos, abajo |
| `README.md` | nuevo | sustituye a `LEEME.md` |
| `LICENSE` | nuevo | MIT, con el titular pedido |
| `.gitignore` | nuevo | deja fuera `__pycache__` y `*.pyc`, que salen al pasar las pruebas |
| `NOTAS.md` | nuevo | este fichero |
| `LEEME.md` | fuera | contaba el caso concreto que originó la herramienta, con fecha y nombres; el README explica el fallo sin el caso |

## Qué ha cambiado

`plazo.py`:
- El docstring ya no lleva nombres, fechas ni el caso del navegador. Explica el fallo de Git Bash y por qué
  `taskkill /T` no lo tiene.
- Los ejemplos de uso no llevan rutas de la máquina.
- El código no cambia.

`prueba_plazo.py`:
1. La ruta del `kill` de Git Bash sale del `PATH` o de la variable `PLAZO_KILL`. La ruta de instalación de serie
   queda como último recurso.
2. El caso «y corta también lo que había abierto» buscaba el ping con PowerShell. Buscaba un `PING.EXE` con
   `-n 88` en su línea de órdenes. Ahora mira en la foto de procesos el número de ese ping, que la orden escribe.
   Así no puede confundir el ping de otro programa.
3. `--falso-hijo` recogía todos los `ping.exe` de la máquina con el padre muerto. Al acabar los cerraba todos,
   aunque fueran de otro programa. Ahora solo cuenta y cierra los pings que lanza la prueba: cada lanzador escribe
   el número de su ping. Al acabar cierra todos los suyos, también los que no entraron en el caso.
4. `--falso-hijo` lanza 4 procesos a la vez en vez de 6, para no pasar de cuatro hilos. Hace 15 tandas de 4 en vez
   de 10 de 6: los mismos 60 pings.
5. El primer caso usa `cmd /c "echo hola& exit 3"` en vez de `python`. Así no depende de que `python` esté en el
   `PATH`.

## Pruebas

Todas dentro de la carpeta de la copia, con `python -I`, prioridad baja y afinidad de 4 CPUs.

| prueba | resultado |
|---|---|
| `python -X utf8 -I prueba_plazo.py`, pasada 1 | 7 de 7, 2,6 s |
| `python -X utf8 -I prueba_plazo.py`, pasada 2 | 7 de 7, 2,6 s |
| `python -X utf8 -I prueba_plazo.py --falso-hijo`, pasada 1 | 9 de 9, 12,7 s |
| `python -X utf8 -I prueba_plazo.py --falso-hijo`, pasada 2 | 9 de 9, 12,5 s |
| control positivo de la foto de procesos | un ping vivo aparece; terminado, ya no |
| procesos `ping.exe` en la máquina al acabar | 0 |

En las dos pasadas de `--falso-hijo` se dieron los dos casos. El `kill` de Git Bash cerró el ping ajeno, y
`taskkill /T` no lo cerró. Python 3.12.10, Windows 11.

Verificador: `verifica.py` dice LIMPIA. Se pasó otra vez con su versión nueva, que lee todos los ficheros,
también `LICENSE` y los binarios: LIMPIA.

## Dudas abiertas

- `--abre` no se ha probado, porque abre una ventana del navegador.
- Solo se ha probado con Python 3.12.10. El README pide 3.8 o más por las funciones que usa, no por una prueba.
- `--falso-hijo` crea miles de procesos de vida corta durante unos segundos. En una máquina lenta puede tardar
  hasta 45 s por caso, que es su tope. Si el caso no se da, la prueba lo dice: «no se ha dado el caso».
