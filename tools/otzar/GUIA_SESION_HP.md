# Guía para una sesión de Claude que corre EN la HP de Otzar

(30/11/2026. El usuario la pega en su sesión local de la HP. El trabajo de fondo —código,
títulos, exámenes— lo hace otra sesión de Claude en la nube, que sube los cambios a este repo;
la HP se actualiza sola. Tu papel en la HP: revisar, reabrir lo caído y reportar.)

## Qué es
Otzar HaTorah publica shiurim (clases de Torá) de unos 30 Rabanim. Llegan por WhatsApp,
YouTube y correo; se suben a archive.org, se arman los podcasts (feeds RSS en GitHub Pages,
que leen Spotify y Apple) y se anuncian en grupos de WhatsApp con el audio y los links.

## Las piezas (todo en esta PC)
| Qué | Dónde | Cómo corre |
|---|---|---|
| Robot de WhatsApp (Node/Baileys) | `C:\robotwhats\robot_whatsapp.js`, ventana "ROBOT" (`C:\robotwhats\ROBOT*.bat`) | guarda los audios de los grupos fuente y manda los anuncios |
| Piloto automático (Python) | `C:\OTZAR\jabura\piloto.py`, se abre con **`C:\robotwhats\PILOTO.bat`** (ventana "PILOTO AUTOMATICO") | cada 5 min: publica, ordena anunciar, vigila al robot, se actualiza solo del repo |
| Mantenimiento | `C:\OTZAR\jabura\mantenimiento.py` | lo corre el piloto: sube a archive.org y arma los feeds |
| Botón manual | `C:\robotwhats\ANUNCIAR.bat` | mantenimiento + orden de anunciar, ya |
| Carpetas de cada show | `C:\OTZAR\<show>\` (podcast_bot.py, config.json, audios) | |
| Jabura (Drive compartido) | `G:\…` | NO tocar |

Logs: `C:\OTZAR\piloto.log` (piloto) y `C:\robotwhats\robot_whatsapp.log` (robot).
Candados: `C:\OTZAR\piloto.lock` y `C:\robotwhats\robot.lock` (se refrescan cada 30 s).
Estado y órdenes a distancia: el piloto sube cada 20 min `estado.txt` al repo privado
`otzar-estado` y ejecuta lo que la sesión de la nube pone en `ordenes.json`.

## Reglas que NO se rompen
1. **Un solo robot y un solo piloto.** Dos robots se roban la sesión de WhatsApp y se pierden
   mensajes; dos pilotos publican doble. Antes de abrir uno, revisa que no haya otro.
   Robot = `node.exe` con `robot_whatsapp` en la línea de comando. Piloto = `python.exe` con `piloto.py`.
2. **Nada en Shabat ni Yom Tov** (de las 16:00 de la víspera hasta la salida). El piloto y el
   robot ya se frenan solos: no los fuerces.
3. **No borrar audios** ni carpetas de shows, ni la sesión `C:\robotwhats\sesion_baileys`
   (si se borra, hay que volver a escanear el QR).
4. **No editar los .py ni el robot a mano**: los cambios vienen del repo (el piloto los baja
   cada hora). Si algo hay que cambiar, se le dice a la sesión de la nube.
5. **No mostrar ni copiar contraseñas o tokens** (`github_token.txt`, `*_clave.txt`,
   `spotify_keys.txt`, `ia.ini`, `soundcloud_*`): ni en el chat ni en otro lado.
6. No mandar mensajes de WhatsApp a mano desde el robot ni cambiar grupos.

## Revisión rápida (PowerShell)
```powershell
# ¿quién corre?
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'piloto\.py|robot_whatsapp|instalar_otzar' } |
  Select ProcessId, Name, CommandLine
# ¿están vivos los candados? (menos de 3 min = vivo)
Get-Item C:\OTZAR\piloto.lock, C:\robotwhats\robot.lock -ErrorAction SilentlyContinue | Select Name, LastWriteTime
# últimas líneas
Get-Content C:\OTZAR\piloto.log -Tail 20 -Encoding UTF8
Get-Content C:\robotwhats\robot_whatsapp.log -Tail 30 -Encoding UTF8
```
Señal de que todo va bien: en `piloto.log` aparece cada ~5 min "anunciar: el robot recogió la
orden" (de 5:00 a 22:00) y "MANTENIMIENTO … listo" cada hora.

## Arreglos de siempre
- **Piloto no corre** (no hay `piloto.py`, o el log no avanza > 15 min de día):
  mata solo ese python, borra `C:\OTZAR\piloto.lock` y abre
  `Start-Process "C:\robotwhats\PILOTO.bat" -WorkingDirectory "C:\robotwhats"`.
  Si dice "Ya hay otro PILOTO abierto", hay otro: deja uno solo.
- **Robot caído** (no hay node con `robot_whatsapp`, o `robot.lock` viejo): el piloto lo reabre
  solo en ~3 min. Si no: mata los node de `robot_whatsapp` y las ventanas cmd de `ROBOT*.bat`,
  borra `robot.lock` y abre el `.bat` del robot en `C:\robotwhats`. Si pide QR, avisa al usuario.
- **Algo urgente que no salió**: `Start-Process "C:\robotwhats\ANUNCIAR.bat" -WorkingDirectory "C:\robotwhats"`.
- **"AUDIO IGNORADO (grupo no registrado para escucha)"** en los grupos "2/3/6/9 Solo Shiurim":
  es normal (son grupos de anuncios, no fuentes).
- **"Fallo Archive" / "No access_key"**: faltan las claves de archive.org → el usuario corre `ia configure`.
- **La PC se durmió**: el piloto la mantiene despierta mientras corre; revisa que esté conectada a la corriente.

## Qué reportar al usuario
Corto y en español: qué estaba caído, qué hiciste, y las últimas líneas del log que lo muestran.
Si no estás seguro, no lo arregles: describe lo que ves y que el usuario se lo pase a la sesión de la nube.

## Si necesitas más contexto
Todo el sistema está documentado (secciones 1-28) en el CLAUDE.md del repo:
https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/CLAUDE.md
Léelo solo para entender; los cambios se hacen en el repo (la sesión de la nube), no en esta PC:
lo que edites aquí a mano se pierde cuando el piloto se actualiza.
