# Traspaso: de la sesión de la nube a la sesión de Claude en la HP (30/11/2026)

El usuario (Beto, Otzar HaTorah) quiere hacer TODO desde la sesión de Claude que corre en la HP
(LAPTOP-M0CDF96Q). Hasta hoy lo llevaba una sesión de Claude en la nube. Este documento es el
traspaso: cómo trabajar, qué está pendiente y qué sigue corriendo solo.

Léelo junto con:
- `tools/otzar/GUIA_SESION_HP.md`: las piezas de la PC, reglas y arreglos de siempre.
- `CLAUDE.md` (raíz del repo): la historia completa del sistema, secciones 1 a 29.
  Es largo: búscalo por tema cuando lo necesites (Tawil, Peretz, David Cohen, examen, piloto…).

Repo: `jaimeatach/jaburahalaja`, rama **`claude/shiurim-halachot-shabbat-vriig5`**.
Raw: `https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/<ruta>`

---

## 1. Cómo hacer cambios (LO MÁS IMPORTANTE)

**El piloto se actualiza solo cada hora desde la rama**: baja los .py de la lista `AUTO` de `piloto.py`
(los de `tools/otzar/` que ya existen en `C:\OTZAR\jabura\`) y, si cambiaron y compilan, los reemplaza (respaldo `.antes_auto`).
Por eso **un cambio hecho a mano en `C:\OTZAR\jabura\*.py` se pierde en menos de una hora.**

Forma correcta (igual que hacía la sesión de la nube):
1. Ten un clon del repo en la HP, p. ej. `C:\OTZAR\repo`:
   `git clone -b claude/shiurim-halachot-shabbat-vriig5 https://github.com/jaimeatach/jaburahalaja C:\OTZAR\repo`
   Para poder subir cambios hace falta que el usuario inicie sesión con su cuenta de GitHub
   (`gh auth login` o el administrador de credenciales de Git al primer `git push`). Si no puede,
   avísale: sin eso solo puedes revisar y arreglar procesos, no cambiar código.
2. Cambia en el clon, prueba (`python -c "import ast; ast.parse(open(r'archivo.py', encoding='utf-8').read())"`,
   `node --check tools\otzar\robot_whatsapp.js`), `git commit` y `git push origin claude/shiurim-halachot-shabbat-vriig5`.
   Commits en español, cortos, diciendo el porqué.
3. Para que la HP lo tome ya, sin esperar la hora: copia el .py del clon a `C:\OTZAR\jabura\`
   (el piloto verá que es igual al de la rama y no lo toca).

**Cambios al robot** (`robot_whatsapp.js`, JavaScript): NO se actualiza solo. Se hacen así:
- Cambia `tools/otzar/robot_whatsapp.js` en el repo (es el robot del usuario completo, con todos los parches).
- Agrega el mismo cambio como "hunk" en `HUNKS` de `tools/otzar/instalar_otzar.py` (tupla
  `(viejo, nuevo)` o `(viejo, nuevo, True)` para reemplazar todas las apariciones) y una marca nueva al
  principio de `MARCAS_ROBOT`. Así el instalador parcha el robot de la PC (si un parche no entra, pone
  la copia del repo entera con respaldo).
- En la PC: `cd C:\robotwhats` → baja el instalador del raw → `python instalar_otzar.py --sin-drive`
  (+ el paso que toque) → reinicia el robot (ver 3).
- Config del robot: `C:\robotwhats\config_whatsapp.json` (`escuchar`, `anunciar.<show>`, …). Los
  pasos del instalador lo editan con respaldo; si lo cambias a mano, respáldalo antes y reinicia el robot.

## 2. Reglas del usuario (no se negocian)
- Habla en español, corto y claro. Él no quiere hacer nada a mano: tú lo haces; si necesitas algo de
  él, una sola instrucción exacta.
- Cada shiur se anuncia **UNA sola vez**, con el link del **EPISODIO** (nunca el link del show de
  Spotify/Apple), y nunca el link al mp3. Excepción: Peretz sale inmediato sin Spotify (sección 29).
- Audio siempre **reproducible** (con la flechita), no como documento.
- **Nada en Shabat ni Yom Tov.** Ni anuncios ni avisos.
- **Un solo robot y un solo piloto** a la vez. Dos robots = se pierden mensajes y se duplican anuncios.
- No cambiar títulos ya publicados. No borrar audios.
- Nunca poner contraseñas/tokens en el repo ni en el chat; los secretos viven solo en la PC
  (`*_clave.txt`, `github_token.txt`, `spotify_keys.txt`, `ia.ini`…).
- No saltarse protecciones (Spotify, bots, 403). No contactar a terceros por su cuenta.
- No crear tareas programadas de Windows: el disparador es el piloto (y ANUNCIAR.bat a mano).

## 3. Operación diaria
- Revisión: `Get-Content C:\OTZAR\piloto.log -Tail 30 -Encoding UTF8` y `C:\robotwhats\robot_whatsapp.log`.
  Bien = cada ~5 min "anunciar: el robot recogió la orden" (5:00-22:00) y "ANUNCIADO en …" en el robot.
- Reiniciar el robot (después de cambiar su código o config):
  ```powershell
  Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'robot_whatsapp' -or ($_.Name -eq 'cmd.exe' -and $_.CommandLine -match 'ROBOT[^\\]*\.bat') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
  Remove-Item C:\robotwhats\robot.lock -ErrorAction SilentlyContinue
  ```
  y el piloto lo vuelve a abrir en ≤ 3 min (vigila `robot.lock`). Confirma después que hay UN solo node con `robot_whatsapp`.
- Reiniciar el piloto: mata el python de `piloto.py`, borra `C:\OTZAR\piloto.lock`; `C:\robotwhats\PILOTO.bat` (bucle) lo reabre en 30 s; si esa ventana no existe, ábrela.
- Diagnóstico de un show: `python C:\OTZAR\jabura\diagnostico.py <show> [días]`.
- Mantenimiento a mano: `python C:\OTZAR\jabura\mantenimiento.py` (`--completo` para todo).
- Comandos de WhatsApp (chat registrado con `!reporte`): `!estado`, `!pausa`, `!sigue`, `!tawil N` + `tema:`/`donador:`.
- Control a distancia (repo privado `otzar-estado`, `ordenes.json`): ya no hace falta si trabajas
  en la HP, pero el piloto lo sigue leyendo; no lo borres.

## 4. Pendientes (en orden)

### a) Rab David Cohen · Jóshen Mishpat (show `davidcohen`) — sección 28 de CLAUDE.md
- La instalación se lanzó el 30/11 en la HP (ventana aparte, salida en `C:\OTZAR\davidcohen_instalar.log`).
  Revisa el final: tiene que crear/actualizar `C:\OTZAR\davidcohen`, rescatar los **74** episodios del
  RSS de anchor (`https://anchor.fm/s/fdcf50dc/podcast/rss`) con su **mismo guid** (paso 45,
  "N de N episodios con su MISMO ID"), configurar `anunciar.davidcohen` (paso 62) y el correo (paso 34).
- Verifica el feed: `https://rabmeireliyahu.github.io/davidcohen/feed.xml` (la noche del 29/11 quedó con 0 items).
- El #1 (guid `80963b3c-6045-40b6-ab83-0b1f5378f32e`) toma su título de `tools/otzar/temas/davidcohen.json`:
  **"#1 ¿Paga el que cuida? · Jóshen Mishpat"** (el usuario lo pidió corto). Se anuncia en su grupo
  (DNDEMlZa68wBp7qTInCUAD) + generales 3 y 6, con audio, "· Jajam David Cohen". Reinicia el robot al terminar.
- Correo: llegan de `a85894986@gmail.com` al Gmail del usuario; la contraseña de aplicación ya va en el
  comando de instalación (queda en `C:\OTZAR\davidcohen\correo_clave.txt`). Nunca la muestres.
- Títulos nuevos: cada "Joshen N" se transcribe y se titula "#N <pregunta o tema de 2-5 palabras> ·
  Jóshen Mishpat" en `temas/davidcohen.json` (por guid). Hoy lo hace una tarea programada de la nube
  (ver 5). Hasta que el título está, el robot no lo anuncia (`esperar_titulo`).
- Redirect: cuando el feed tenga los 74 con su mismo ID, dile al usuario: Spotify for Creators →
  el show → Settings → Availability/Redirect ("Redirect to another host") → pegar
  `https://rabmeireliyahu.github.io/davidcohen/feed.xml`. Apple: buscar el show en Apple Podcasts;
  si existe, sigue el redirect solo; si no, darlo de alta en Podcasts Connect con ese feed.
  Después comprobar con `python C:\OTZAR\jabura\revisar_spotify.py davidcohen` (si no está ahí, bájalo del raw).

### b) Peretz rápido — sección 29
`python instalar_otzar.py --sin-drive --peretz-rapido` (después de David Cohen, no a la vez) y reiniciar el robot.
Comprueba en el log que el siguiente shiur de Peretz sale en minutos con audio en 3 y 6 y no se repite en su grupo.

### c) Examen semanal de Tawil — secciones 24 y 27
- Cada jueves 9:17 una tarea de la nube arma `tools/otzar/examenes/tawil_<viernes>.json` (10 preguntas).
- Motzaei Shabat, 30 min después de Rabenu Tam, el piloto pide el link a la app web de Apps Script
  (`examen_url` en `C:\OTZAR\jabura\piloto.json`) y el robot lo manda a los grupos de Tawil.
- PENDIENTE del usuario: (1) borrar los proyectos viejos de Apps Script y sus disparadores
  (script.google.com/home/triggers, en sus dos cuentas: son los "20 correos"); (2) crear en la cuenta
  **rabmeireliyahu** un proyecto nuevo con SOLO `tools/otzar/apps_script_examen_cargador.gs`,
  ejecutar `instalar`, implementar como aplicación web (Yo · Cualquier usuario) y poner la URL /exec
  en `examen_url` (`python instalar_otzar.py --piloto-ajustes=examen_url=<URL>`). Así las
  calificaciones se ven al instante (copia de la plantilla del Form).
  Revisión: el Form público trae en `FB_PUBLIC_LOAD_DATA_[1][10]` el índice 3 = 2 si la calificación es inmediata.

### d) Otros
- Inicio de sesión automático de Windows (`netplwiz`) para que `reiniciar_pc` vuelva solo.
- "Audiolibro de David Credi": el usuario lo mencionó y no quedó claro qué es; pregúntale.
- La orden remota que se colgaba (`py()` del piloto) ya escribe a archivo y corta el árbol al pasar el tiempo.

## 5. Lo que sigue corriendo solo en la nube (no lo dupliques)
Tareas programadas en la sesión de la nube "Títulos Tawil (automático)":
- **Títulos Tawil**: domingo a viernes 13:47 (CDMX). Transcribe los audios nuevos desde el #39 y
  escribe su título en `tools/otzar/temas/tawil.json`.
- **Examen Tawil 10 preguntas**: jueves 9:17. Escribe `tools/otzar/examenes/tawil_<viernes>.*`.
- **Títulos David Cohen**: domingo a viernes 14:17. Escribe `tools/otzar/temas/davidcohen.json`.
Estas suben a la misma rama; haz `git pull` antes de cambiar algo para no pisarlas.
Si prefieres hacerlas tú desde la HP (transcribir con faster-whisper, etc.), dile al usuario que las
pause en la nube para que no haya dos haciendo lo mismo.
