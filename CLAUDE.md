# Jabura Halaja (חבורת הלכה)

App web para una jabura (grupo de estudio de halajá). Permite gestionar simanim, materiales de estudio, shiurim (audio), exámenes con entregas, mare mekomot, preguntas con comentarios y likes, noticias y archivos compartidos. Interfaz bilingüe (hebreo/español), RTL.

## Arquitectura

- **Un solo archivo**: toda la app vive en `index.html` (~3000 líneas: HTML + CSS + JS vanilla). No hay build, no hay framework, no hay dependencias locales.
- **Backend**: Supabase (base de datos + storage), vía `@supabase/supabase-js@2` cargado por CDN.
- **Deploy**: Netlify, publica la raíz del repo tal cual (ver `netlify.toml`). El HTML se sirve sin caché (`max-age=0, must-revalidate`) para que los cambios se vean al instante.
- **Flujo de deploy**: commit + push a GitHub (`jaimeatach/jaburahalaja`) → Netlify despliega automáticamente.

## Credenciales Supabase (en index.html, líneas ~347-349)

- `SUPABASE_URL`: `https://enkofkroxudsblewxxos.supabase.co`
- `SUPABASE_ANON_KEY`: `sb_publishable_nAsf0qU7fPUOZ5K7OgqwYw_hUPgzOrZ` (clave publishable/anon, pública por diseño)
- Bucket de storage: `jabura` (archivos: PDFs, audios, imágenes)

## Tablas Supabase (mapa `T` en index.html línea ~358)

| Clave JS   | Tabla         | Uso |
|------------|---------------|-----|
| users      | `usuarios`    | usuarios con id, name, salt, hash, role (`admin`/`member`), photo. El primer usuario registrado es admin. |
| simanim    | `simanim`     | simanim con number, title, saifim, pinned (siman "Estudiando ahora"), kind (`halaja` default o `musar`; los musar son "temas/sijot" con secciones y solo tienen Contenido, Shiurim y Mis notas) |
| mare       | `mare`        | mare mekomot por siman |
| materials  | `materiales`  | materiales de estudio (archivos) |
| shiurim    | `shiurim`     | shiurim (audio) por siman |
| exams      | `examenes`    | exámenes |
| subs       | `entregas`    | entregas de exámenes por usuario |
| notes      | `notas`       | notas |
| news       | `news`        | noticias |
| shared     | `compartido`  | archivos compartidos (campo `files` con storagePaths) |
| questions  | `preguntas`   | preguntas de usuarios |
| comments   | `comentarios` | comentarios (targetType/targetId, soporta respuestas vía parentId, visibilidad) |
| likes      | `likes`       | likes (targetType/targetId/userId) |
| marks      | `marcas`      | marcadores/clips en shiurim: shiurId, userId, userName, time (segundos), note |

## Convenciones

- Autenticación propia (no Supabase Auth): login por nombre, con salt+hash guardados en la tabla `usuarios`.
- Constante `BUILD` en index.html (~línea 351) indica la versión; actualizarla al hacer cambios relevantes.
- Al borrar registros con archivos, también se eliminan sus paths del bucket `jabura`.
- Textos de UI duplicados en hebreo y español (objetos de traducción dentro del mismo archivo).

## Catálogo del Drive y archive.org

El contenido de la jabura vive en un ítem de archive.org, no en Supabase Storage
(el audio son ~4 GB y no entra en el plan). En `index.html`:

- `CATALOG`: los módulos (12 de halajá + 3 de musar) con los títulos de sus
  shiurim en orden. El módulo del שכ״א sale de tres carpetas del Drive
  (מעבד, טוחן, לש) y usa `groups` para que la numeración de cada carpeta se
  resuelva dentro de su tramo.
- `CAT_SEFARIM`: los PDFs no son módulos. Cada sefer declara el rango de
  simanim que abarca y se referencia desde el Contenido de cada siman cubierto,
  con una sola copia del archivo. Los marcados con `p:1` nombran los simanim en
  su título (מ״ב, כף החיים, שלמי יהונתן, ש״ע) y van a TODOS los simanim del
  rango; los generales solo a los que tienen shiurim, para no saturar los 93.
- `CAT_SPOTIFY`: mapa título de shiur → enlace del episodio en Spotify. Sale del
  RSS del show (`tools/spotify_lista.py` lo lee y deja `spotify_episodios.json`);
  el show se subió directo en Spotify for Podcasters, no con el bot de los otros
  repos. 40 de los 53 episodios tienen shiur en el Drive; los 13 restantes son
  solo de Spotify. Para agregar episodios nuevos: correr el script y emparejar.
  `SPOTIFY_SHOW` es el canal.
- Botón **Importar de archive.org**: lee la metadata del ítem, descarta los
  derivados que genera archive.org y arma las filas apuntando a sus URLs (sin
  `storagePath`, porque el archivo no es nuestro).
- Botón **Reordenar**: borra lo creado desde el catálogo y lo rearma. Reconoce
  también los títulos viejos en `CAT_LEGACY`, y no toca los simanim propios.
- `tools/subir_a_archive.py`: sube la carpeta del Drive a archive.org
  conservando las subcarpetas, de donde sale el reparto. Deduce por contenido la
  extensión de los archivos que en el Drive no la tienen.

## Simanim de הלכות שבת

- `SA_SHABAT` en `index.html`: los 93 simanim רנ״ב–שד״מ (el חלק ג del משנה ברורה)
  con su título y su cantidad de סעיפים. **Cargado de memoria**: desde el entorno
  de desarrollo no se puede consultar Sefaria ni alhatorah, así que conviene
  repasarlo contra la fuente (ya se corrigieron של״ה y שמ״א). Volver a apretar
  **Abrir jelek ג** actualiza los títulos de los simanim que ya existen.
- Botón **Abrir jelek ג**: crea los que faltan y a los que ya existen les pone el
  título del שולחן ערוך y les completa los סעיפים, sin tocar su contenido.
- Cada shiur se ubica en su saif en tres pasos: `catSaifDe(titulo)` lee el saif
  del propio nombre ("סעיף ב־ג־ד" son tres, "סעיף א עד ג" es un rango); si no lo
  dice, `CAT_SAIF` lo ubica según el contenido del saif; y si tampoco, queda en
  el primero porque es un shiur de הקדמה, סיכום o חזרה.
- `CAT_SAIF` se armó con el catálogo temático del ש״ע con משנה ברורה que aportó
  el Rav. De 131 shiurim, 12 dicen el saif, 62 se ubicaron por contenido y 57
  quedan en el primer saif por no tratar de un saif concreto.
- Los módulos que comparten siman se unen: מעבד·טוחן·לש en שכ״א y
  גוזז·כותב ומוחק en ש״מ, cada uno con `groups` para resolver la numeración.
- ש״מ junta muchas melajot (texto del ש״ע, ya consultable en Sefaria: §1-2 גוזז · §3 מוחק ·
  §4 כותב · §5 רושם · §6-7 תופר · §8 מוכין · §9-10 מעמר · §11-12 לש · §13 קורע · §14 מדבק/מפרק)
  y el robot guarda todo en la carpeta `כותב ומוחק`. `CAT_TEMAS` (por siman) ubica un shiur de
  título libre en el saif de lo que trata, por palabras en hebreo/español/transliteradas
  (`catSaifPorTema`, después de `CAT_SAIF`); `arcSaifimPorTema` (admin, con el auto-import)
  mueve los ya importados que quedaron en el saif 1. En el feed, `titulo_de` pone adelante
  la melajá del título (`TEMAS_340`: "תופר · …") en vez de la carpeta.
- `הלכות מוקצה`: la carpeta "שיעורים מוקצה" que Saúl comparte aparte (31
  shiurim numerados al FINAL del nombre, `tail:true`). Sus ítems son objetos
  `{ t, s, saif }`: cada uno va a su propio siman (רע״ט, ש״ח–שי״ב) y a su saif
  (`catItemDestino`). Reemplaza al módulo viejo `מוקצה` de 3 shiurim, cuyos
  archivos se retiran al importar (`CAT_RETIRADOS`). En el publicador entra por
  `carpetas_extra` (config de la jabura), con `titulos.json` (los mismos títulos
  y simanim, los escribe el instalador en el paso [29]), `ignorar_carpetas`
  (la מוקצה vieja), `ignorar` (el הקדמה duplicado de 2024) y `al_fondo`: sus
  episodios toman fechas anteriores a todo, así en Spotify quedan hasta abajo y
  el robot no los anuncia como nuevos.

## WhatsApp → archive.org → Spotify (el flujo de Otzar, para la jabura)

Los shiurim nuevos llegan a un grupo de WhatsApp y terminan en la app, en
archive.org y en Spotify sin subir nada a mano. Todo corre en la PC de Otzar:

1. `robot_whatsapp.js` (Baileys, `C:\OTZAR`) escucha el grupo `escuchar.jabura`
   y guarda cada audio en `carpetaDestino`, que es la subcarpeta del siman que
   se estudia AHORA dentro del Drive de la jabura (`…\שיעורים בהלכה\<módulo>`).
   Los nombra numerados ("03 título.m4a") para conservar el orden. Al cambiar
   de siman se cambia esa línea del `config_whatsapp.json`
   (`tools/otzar/config_whatsapp_FRAGMENTO.json`). `tools/otzar/robot_whatsapp.js`
   es el robot del usuario con dos parches: JIDs `@lid` (busca el teléfono en
   `senderPn`/`participantPn`) y la numeración de la jabura.
2. `tools/jabura_publicar.py` (con `config.json` de `tools/otzar/`) sube a
   archive.org solo lo que falta, conservando las subcarpetas, NUNCA borra del
   Drive, arma `feed.xml` (título = "módulo · nombre", orden por fecha) y lo
   publica con la API de GitHub (`github_token.txt`) en el repo que diga
   `config.json`: para la jabura es ESTE repo (`jaimeatach/jaburahalaja`), así
   que `feed.xml`, `fechas.json` y `portada.jpg` viven en la raíz y los sirve
   Netlify. El RSS es `https://jaburahalajasaul.netlify.app/feed.xml`
   (`feed_url` en el config; sin él usaría GitHub Pages y crearía el repo).
   El primer feed se generó desde el entorno de desarrollo con `length="0"`;
   la primera corrida en la PC pone los tamaños reales. El show existente de
   Spotify (`SPOTIFY_SHOW`) se redirige a ese RSS desde Spotify for Creators
   ("redirect to a new host"); al hacerlo, los episodios pasan a ser los del
   feed. El publicador, con las llaves de la API (`spotify_keys.txt`, las del
   robot), publica `spotify_episodios.json` junto al feed y la app
   (`spotifyCargar`/`spotifyDe`) enlaza cada shiur con su episodio por título,
   con chequeo de ida y vuelta y de número final; `CAT_SPOTIFY` queda de respaldo.
   El feed va en el orden de la app (`ORDEN`): musar y חגים primero, luego los
   simanim por número, ש״מ al final; las fechas se reparten la primera vez y
   quedan fijas en `fechas.json` (junto al script), lo nuevo toma fecha de hoy.
3. La app, al entrar un admin, corre `arcAutoImport()`: lee el ítem de
   archive.org (una vez por hora) y agrega lo nuevo. Un archivo en una carpeta
   del `CATALOG` va a ese módulo; una carpeta nueva que nombra su siman
   ("סימן שמא") va a ese siman por número (`catSimanDeCarpeta`, lo crea con el
   título del ש״ע si falta); el título es el nombre sin el número
   (`catTituloLibre`). Sefarim se procesan al final y en modo automático no
   crean módulos.
4. `anunciar.jabura` en el config del robot manda el aviso al mismo grupo:
   "🎧 *título* / 📲 App / link directo / 🎵 Spotify", `sin_audio` (el audio
   ya está en el grupo), `sin_whatsapp`, y `sin_spotify` hasta que el show lea
   el feed nuevo. El link directo es el `<link>` de cada item del feed
   (`#/s/<siman>/<título>`), que la app resuelve en `resolveShiurTitulo`
   (por número y título; si el admin abre el link y el shiur aún no está,
   lo importa de archive.org al vuelo). Los flags son parches al robot
   (`sinAudio()`, `appLink`, `armarMensaje(..., app)`). `ANUNCIAR.bat` corre
   `tools/otzar/mantenimiento.py` antes de mandar la orden al robot: alinea la
   carpeta de cada bot con la del robot y marca lo ya publicado, publica la
   jabura y cada show con `modo_whatsapp` (Peretz, Nacach, Ofir, Tefila),
   espeja nacach y aplica `solo_ultimos` (por show en `anunciar`): memoriza
   todo el feed salvo los últimos N, así nunca se arrastra un rezago. Ese
   botón es el único disparador; el usuario no quiere tareas programadas.
   El robot lee el feed de la jabura de `anunciar.jabura.feed` (el raw de
   GitHub: netlify.app no siempre abre en esa PC); parche `feedDeShow()`.
   Nacach anuncia "título + link" a varios grupos (`invite` en lista) sin
   audio; sin show en Spotify va el link directo al mp3 (`link_audio`).
   Las notas de voz (.ogg) se convierten a mp3 (`convertidos\`) antes de subir.
5. `tools/otzar/instalar_otzar.py` (o `INSTALAR_OTZAR.bat`) hace todo en la PC
   de Otzar de un tirón: parcha el robot (con respaldo), agrega la jabura al
   `config_whatsapp.json`, arma `C:\OTZAR\jabura`, espeja el feed de Nacach
   al repo viejo `nacash` (el que lee Spotify) y deja listo el show `tefila`
   (Rab Tofi Cherem, grupo "Clases Tefila Habitat", estilo Peretz: el robot
   guarda en `C:\OTZAR\tefila\audios_whatsapp`, `podcast_bot.py` publica desde
   `ANUNCIAR.bat`; el grupo se registra mandando `!otzar tefila` en el grupo;
   `--tefila-spotify=LINK` activa el anuncio). `--ver` es prueba en seco.
6. Fuentes: cada show toma audios SOLO de su grupo fuente (`escuchar.<show>`,
   registrado como `escucha:<show>` en `grupos_registrados.json`); `reg[show]` a
   secas es el grupo de anuncios y lo que manden ahí no se sube. El robot ubica
   la fuente por el link de invitación al arrancar, si no por `nombre` del
   config (`NOMBRES_FUENTE` en el instalador: tefila = "Clases Tefila Habitat"),
   y si no, mandando `!otzar <show>` dentro del grupo. El paso [25] del
   instalador dice de qué grupo toma audios cada show y cuál falta ubicar.
   Nacach toma audios de su grupo "Shiurim jajam ezra nacach" (por nombre,
   `FUENTES_NUEVAS`) además del chat directo. Los grupos de ANUNCIO cuyo link
   da `bad-request` se ubican por nombre con `grupos_nombre` en el config
   (`GRUPOS_NOMBRE`: "3 Solo Shiurim", "Clases Tefila Habitat").
8. Shows nuevos: `--nuevo=clave --nuevo-nombre --nuevo-rss --nuevo-spotify
   --nuevo-grupo` (paso [18]) arma carpeta, repo + Pages, portada y canal del
   show que ya existe en Spotify (RSS de anchor), rescata sus episodios y
   configura el robot: fuente = grupo del Rab, anuncia en su grupo (con link
   del grupo) + los generales, sin audio. Así entraron hilu y credi (David
   Credi, "Halajot Generales"). El nombre del Rab al frente del título va en
   `PREFIJOS`; el título por defecto en `TITULOS_DEFECTO`; `SHOWS_REDIRECT`
   lista los que esperan el redirect. Shows sin fuente de WhatsApp (efshar,
   mishlei) llevan el nombre en el MENSAJE (`SUFIJOS_ANUNCIO` →
   `sufijo_anuncio`, `tituloAnuncio()` en el robot). `REGLAS_TITULO`
   (`quitar_lineas`, `unir_lineas`, `sufijo_titulo` en `escuchar.<show>`)
   arma el título al guardar: Isaac Credi manda "1151 Siman 639" + tema en
   1-2 líneas y sale "tema1, tema2 - Sr. Isaac Credi". Nunca se manda el
   link al mp3 (`link_audio` siempre False).
9. Parashá semanal: `tools/otzar/parasha_youtube.py` (el instalador lo deja en
   `C:\OTZAR\jabura\`, junto a `mantenimiento.py`, que lo corre en cada ANUNCIAR).
   Para los shows con `"parasha_semanal": true` en su `config.json`
   (`--parasha=chazaq`, paso [33]) calcula la parashá del Shabat que viene
   (diáspora, con `@hebcal/core` del robot vía `node`; si no, pyluach o la API de
   hebcal), busca en el canal de YouTube del show un video que la nombre con
   cualquier grafía (`PARASHIOT`: Ki Tavo/Ki Savo/כי תבוא), primero entre los
   últimos subidos y si no entre los más vistos de otros años, baja hasta
   `parasha_max` (2) de mínimo `parasha_min_minutos` (5), y publica con
   `podcast_bot.py apartar/subir/feed`; el robot lo anuncia en ese mismo
   ANUNCIAR. Candado semanal `parasha_ultimo.json` en la carpeta del show; sin
   resultados reintenta en el próximo ANUNCIAR (3 h de calma). En semana de jag
   no hace nada. El mismo paso pone `"parasha": {"auto": true, "dia": 0}` en el robot:
   las dos parashot salen con el ANUNCIAR del lunes (`dia` 0; si no se aprieta,
   con el primero de la semana hasta el viernes, nunca sábado ni domingo):
   `mantenimiento.py` corre el script y deja `parasha.ahora` para el módulo
   `parasha_semanal.js` del usuario (Rav Asher Weiss, con su propio candado).
   Audios por correo: `tools/otzar/correo_shiurim.py` (también en
   `C:\OTZAR\jabura\`, lo corre `mantenimiento.py` antes de publicar). Para los
   shows con `"correo"` en su `config.json` (`--correo=show:buzón:remitente`,
   paso [34]; contraseña de aplicación en `<show>\correo_clave.txt`, nunca en el
   repo) entra por IMAP al buzón, toma adjuntos de audio y links de Google Drive
   de esos remitentes, pone título (nombre del archivo, o el asunto si el nombre
   es genérico), descarta lo que ya está en el feed, ordena parashá → Tehilim →
   Rut → Ester → resto (`clasificar`) y los deja en `audios_whatsapp` con fechas
   seguidas después de lo último del feed; `podcast_bot.py` los publica en ese
   orden. Candado `correo_procesados.json`. Así entró `taamim` (טעמי המקרא, חכם
   יצחק בטיש; show creado con `--nuevo ... --nuevo-sin-grupos`: solo Spotify).
   La PC de Otzar tiene el filtro Techloq, que intercepta imap.gmail.com y no
   deja entrar por IMAP: por eso `taamim` usa el MODO CARPETA
   (`--correo-carpeta=show:RUTA`): `tools/otzar/apps_script_correo.gs` (Apps
   Script en la cuenta del buzón, disparador cada 10 min) guarda los adjuntos y
   links de Drive del remitente en `Mi unidad\OTZAR\taamim`, Drive lo baja a la
   PC y `correo_shiurim.py` los toma de ahí (mismo orden, mismos candados;
   `clave_titulo` iguala "פרשת בשלח" con "בשלח" al descartar repetidos).
   Robot de fiestas (`robot_fiestas.py`, `FIESTA_*.bat`): `apartar_no_fiesta`
   solo borra mp3 que bajaron las corridas de ESA fiesta (fecha de creación
   posterior al arranque de la corrida, leído de `fiestas.log`; los shows que
   terminaron en "(ya los tenia todos)" se saltan). Nunca toca material anterior.
   Cada fiesta en `FIESTAS` lleva `dias` (cuánto dura). `mantenimiento.py`
   (`fiestas_pasadas`) marca en `estado_anuncios.json` como ya anunciados los
   episodios de los últimos 45 días cuyo título nombra una fiesta que ya
   terminó: así un shiur de Sukot que Spotify tardó en tomar no sale cuando
   Sukot ya pasó. `--fiestas` lo corre solo; `--fiestas-rehacer` vuelve al
   respaldo y repite. Las palabras latinas se comparan como palabra entera y
   las comillas se quitan (ר״ה no pega en "מו״ר הרב").
   No repetir: el robot guarda en `estado_titulos.json` los títulos ya vistos
   de cada show (los aprende del propio feed) y no manda un shiur cuyo título
   ya salió aunque vuelva con otro guid; `permitir_repetidos: true` por show
   lo apaga. Parche del instalador (`normTitulo`, `titulosVistos`).
   Si en un grupo fuente llega un video, documento o link (SoundCloud, Drive…)
   en vez de audio, el robot lo escribe en el log ("SIN AUDIO en la fuente de
   <show>") en lugar de callarse. `tools/otzar/diagnostico.py <show> [días]`
   (en `C:\OTZAR\jabura\`) junta lo que vio el robot de ese show, su carpeta,
   lo que espera título y lo último del feed, sin tocar nada.
   Una sola ventana: dos robots abiertos se roban la sesión (código 440) y lo
   que llega en ese rato se pierde (así se perdió una clase de Hilu el viernes
   9/10). `robot.lock` (PID, refrescado cada 30 s) hace que una segunda
   ventana no se conecte (`otroRobotVivo`).
   Rescate: `--rescatar=hilu,jabura[:días]` (paso [41]) deja `rescatar.json`
   en el robot; éste le pide a WhatsApp los últimos mensajes del grupo fuente
   (`fetchMessageHistory`, anclado al último mensaje visto en ese grupo, que
   guarda en `anclas.json`) y procesa en `messaging-history.set` los audios
   posteriores al último audio de la carpeta del show (nunca duplica). Un audio
   que esperaba título y sobrevivía a un reinicio caía en la carpeta de Peretz;
   ahora va a la de su show.
   Plataformas: cada anuncio lleva, además de Spotify, el link del episodio en
   Apple Podcasts (API pública de iTunes por `apple_id`; si el episodio aún no
   aparece, el del show) y el del show en Amazon Music / SoundCloud.
   `tools/otzar/plataformas.py` (lo corre `mantenimiento.py` cada 3 h, solo pregunta por los que faltan;
   `--revisar` en el instalador da el reporte completo) busca cada show en Apple,
   dice cuál no tiene grupo o lleva >14 días sin nada y deja `plataformas.json`.
   Amazon y SoundCloud no tienen API: `--amazon=show:LINK`, `--soundcloud=show:LINK`.
   SoundCloud no lee RSS: `tools/otzar/soundcloud_subir.py` sube cada audio con la
   API oficial (llaves de una app registrada en `C:\OTZAR\jabura\soundcloud_app.txt`,
   nunca en el repo; `autorizar <show>` hace OAuth con PKCE y deja
   `<show>\soundcloud_token.json`). `mantenimiento.py` (`soundcloud`) corre `subir` en
   cada ANUNCIAR: la primera vez memoriza lo existente, luego sube lo nuevo (4 por vez)
   y deja `soundcloud_episodios.json` en el robot, que pone el link del episodio.
   Guía para el usuario: `tools/otzar/GUIA_PLATAFORMAS.pdf`.
   Link de Apple corto (oct/2026): `appleCorto` quita el nombre del episodio
   (`podcasts.apple.com/podcast/id…?i=…`) y `acortarLink` lo pasa por is.gd (sin publicidad;
   TinyURL NO: mete un redirect de viglink); caché en `links_cortos.json`, si is.gd falla va el
   normal; `"acortar_links": false` en el config lo apaga. Spotify ya va en su forma mínima.
   `spotify_espera_horas` (`--spotify-espera=show:H`): si Spotify no toma el
   episodio en H horas sale con el link del show (TorahAnytime se trababa).
   `plantilla` en anunciar.<show>: bloques con {fecha_hebrea} {fecha} {titulo}
   {spotify} {apple} {amazon} {soundcloud} {whatsapp} {dedicatoria}; el bloque
   cuyo dato falta no sale. `esperar_fecha`: no se anuncia antes de su pubDate.
10. Rab Yosef Tawil (`--tawil`, paso [42]): Yehuda Avi Ezri manda cada semana los
   audios con "Dia 21. Domingo" al grupo fuente (`escuchar.tawil`, link
   KE2AgbfPaGaElrVS8kwdJt; el robot tiene que ser miembro). Con
   `temas: true` el título sale del tema de la semana ("#21 Encendido de Velas (1)")
   y la fecha del archivo es la de ese día de la semana. Temas en
   `tools/otzar/temas/tawil.json` (los actualizo yo cuando el usuario avisa el
   domingo; el robot los relee cada 30 min) o "!tema tawil 27 Tema" por WhatsApp
   (`<show>\temas.json` en la PC, manda sobre el del repo). Se anuncia cada uno SU
   día (`esperar_fecha`) en los 2 grupos de Tawil y en los generales 3 y 6, con la
   plantilla: fecha hebrea / civil, título + "Rab Yosef Tawil", plataformas, L"N
   Moshe Ben Sara / Miriam Bat Lea Luisa, link del grupo.
   Calendario (paso [47]): `calendario` {"n": 21, "fecha": "2026-10-11"} en
   `anunciar.tawil` da la fecha de cada shiur por su número (uno por día, sin sábado
   ni Yom Tov de la diáspora: `@hebcal/core` del robot o la lista `_YOM_TOV`);
   `no_shabat` no manda nada ese día; lo de un día ya pasado se marca en silencio.
   Sale desde las 00:00 de su día (el usuario aprieta ANUNCIAR a las 5:30).
   En Spotify/Apple se ven YA: el robot no pone fecha futura al archivo y
   `mantenimiento.py` (`sin_fechas_futuras`) cambia por la de hoy cualquier pubDate futuro
   de los shows con `calendario` (en orden de número, mismo guid); solo el ANUNCIO espera su día.
   Orden por número (nov/2026; Spotify ponía #39 arriba de #40: llegaron juntos, 1 s de diferencia):
   `sin_fechas_futuras` deja cada "#N" al menos 1 h después del anterior, nunca en el futuro, y el feed
   del más nuevo al más viejo; no toca los rescatados de Spotify (`ids_spotify`). El robot ordena por fecha.
   Va con el audio (`sin_audio: false`). El título del anuncio sale del tema
   ("#22- Encendido de Velas (2)", `tituloDeTema`). La dedicatoria cambia cada semana:
   `{"desde": N, "dedicatoria": "..."}` en `temas/tawil.json` (`dedicatoriaDe`); sin
   ella va la del config (L"N Moshe Ben Sara...). El usuario avisa los domingos el
   tema y el donador. Lo puede mandar él mismo por WhatsApp (chat privado
   con el robot o dentro del grupo fuente "Shiurim rab yosi"; ahí el robot ignora
   sus propias respuestas ✅/❌ para que no se vuelvan título de un audio): "!tawil 27" (sin número: el shiur del domingo que viene) y abajo
   "tema: Kidush" / "donador: L\"N ..." (el donador puede ocupar varias líneas); se
   guarda en `C:\OTZAR\tawil\temas.json` (manda sobre el repo) y el robot contesta
   cómo va a salir. Si una semana se avisa el MISMO tema que venía, la cuenta sigue
   (`temasDe` junta temas iguales seguidos: #27 = Encendido de Velas (7), no (1)); si el
   título guardado quedó con otra cuenta, el robot busca en Spotify también con el
   título corregido. Spotify del show:
   1gVVXZw6fNyrcqadB5pmLC; para que lea nuestro feed sin perder #1-#26 hace falta
   su RSS de Spotify for Creators (`--tawil-rss=https://anchor.fm/s/1171db72c/podcast/rss`).
   Títulos por shiur (28/10/2026; el usuario no quiere "Encendido de Velas (20)"): desde el #39
   cada shiur lleva SU título, corto y sencillo como los #1-#20 que puso el usuario
   ("#41- Boi Kalá y la Neshamá Yeterá"). Van en `temas/tawil.json` como
   `{"n": 41, "titulo": ..., "archivo": "<guid del audio>"}`: el robot los usa en el anuncio
   (`titulosFijos`, manda sobre el tema de la semana) y `mantenimiento.py` (`titulos_fijos`)
   los pone en el feed sin cambiar el guid. `archivo` corrige el número: el robot empareja el
   mensaje "Dia N" con el audio equivocado (el 27/10 guardó dos "#39" y corrió 40-44 uno).
   El número verdadero es el que dice el Rab al principio ("Día 40, …"): se saca transcribiendo
   los primeros 75 s de cada mp3 de archive.org (ítem rab-tawil) con faster-whisper (modelo
   small, español) desde el entorno de desarrollo. Flujo: llegan audios → transcribo → propongo
   títulos al usuario → él confirma (una semana antes) → los escribo. Los títulos ya publicados
   no se tocan (el usuario lo pidió); #35-#38 tienen el archivo con otro número pero el título
   del feed ya es el correcto.
   Automático (28/10/2026, el usuario: "que se haga directo sin que yo meta mano"): la tarea
   programada "Títulos Tawil" (domingo a viernes UNA vez al día, 13:47 hora de CDMX, nunca en Shabat; así desde el 23/11 para gastar menos)
   despierta a la sesión fija "Títulos Tawil (automático)", que ya tiene el repo y hace todo
   esto sola: audios sin título desde el #39 → "Día N" → título → `temas/tawil.json` → push a
   esta rama. Si un título queda mal, el usuario lo dice y se corrige la línea del json.
   Shows nuevos con títulos revueltos (28/10/2026, Rab Grilak: mandaron los títulos y después
   los audios): se crean con `--nuevo=… --nuevo-grupo=… --rescatar=show:60 --pausar=show` (el
   rescate ya sirve aunque el grupo aún no esté registrado: el robot lo ubica por el link y pide
   200 mensajes). Cuando los audios están en archive.org, se escucha el principio de cada uno y
   se escribe `temas/<show>.json` con `{"archivo": guid, "titulo": ...}` (título exacto) y
   `{"anunciar": true}`: `titulos_fijos` corrige el feed y quita la pausa del anuncio solo.
   `{"silenciar": [guid, …]}` los marca como ya anunciados (lo viejo de un show nuevo no sale).
   `{"contiene": "20 de agosto de 2026", "titulo", "fecha"}` titula lo que aún no llega (sin guid);
   `{"quitar": [guid]}` y cualquier audio < 150 KB de un show con temas salen del feed y no se
   anuncian (la nota de voz "gracias" de Davidsohn). Grilak va en hebreo ("פרשת X · tema", por fecha).
   Davidsohn y Grilak llevan el nombre del Rab en el anuncio (`SUFIJOS_ANUNCIO`).
   `{"mensaje_rab": true}` (Grilak, nov/2026): el robot guarda el audio con el mensaje entero
   ("📢 Mensaje del Rab Grilak … 🗓️ Fecha Jueves 29 de octubre de 2026 … 📖 Tema חסד לאברהם — Jésed
   LeAbra"); `titulo_de_mensaje` lo deja "פרשת וירא · חסד לאברהם": solo hebreo (sin nikud ni fonética),
   la parashá del Shabat de esa fecha (`_parasha_heb`, con parasha_youtube.py) y esa fecha en el feed.
   Contra los 31 viejos: 20 iguales al título revisado, 2 con parashá doble, 9 sin "Tema" (no se tocan).
   Segundo grupo (paso [54], `--grupo-extra=show:LINK`, nov/2026): Grilak sube el shiur a veces
   al grupo del kollel Or Israel (9tm8c1qB6sG9zg7BzgN9ff) y a veces al suyo; los dos son fuente
   (`escuchar.grillak_extra`, copia con otro link y la misma carpeta; el robot tiene una fuente por
   show) y en los dos se anuncia con los links. El robot tiene que estar dentro del grupo.
   Grilak anuncia SOLO en su grupo y solo lo nuevo (los 37 rescatados, silenciados); Davidsohn
   solo en los generales 3 y 6, con el link de su grupo en el mensaje: `--quitar-grupo` del
   grupo del Rab deja `whatsapp_link` (el robot lo usa antes que el primer invite).
   Estadísticas: al rescatar, podcast_bot pone guids nuevos (nombre del archivo; así
   quedaron hilu y credi). `guids_originales` (paso [45], `--guids-originales=show`,
   automático con `--tawil-rss`) le devuelve a cada episodio rescatado el guid y la
   fecha que tiene en Spotify, y los guarda en `ids_spotify` del config.json del
   show; `mantenimiento.py` (`ids_spotify`) los vuelve a poner si un feed los pierde.
   Mismo guid = mismo episodio para Spotify: conserva reproducciones y horas.
   No hacer el redirect hasta que diga "N de N episodios con su MISMO ID".
   Encabezado igual al de Spotify (paso [50], `CANALES`): `tools/otzar/canales/tawil.json`
   (nombre "Harav Yosef Tawil Shlit”a", descripción "Shiurim Rab Yosi Tawil", autor
   "otzar hatorah", Religion & Spirituality › Judaism) + la foto ORIGINAL en base64
   (`tawil_portada.b64`, con sha256): la portada que bajó la PC salió con la cara tapada
   (filtro Techloq), así que nunca se baja como imagen en esa PC. Se sube con nombre
   fechado y queda en `config.json` → `canal`; `mantenimiento.py` (`canal_feed`) la vuelve a
   poner en el feed en cada corrida. `revisar_spotify.py <show>` dice si el redirect quedó
   (el RSS de anchor tiene que llevar a nuestro feed) y qué episodios le faltan a Spotify;
   el 18/10/2026 el redirect de Tawil NO estaba hecho (Spotify seguía en #26).
11. Mekorot y títulos de la jabura: con `guardar_documentos` en `escuchar.jabura`
   (paso [46], siempre) el robot guarda los PDF/Word del grupo como
   "מקורות · nombre.pdf" en la carpeta del siman (no se anuncian); el publicador
   los sube a archive.org, la app los importa como material y `renderMare` los
   muestra arriba de מראי מקומות. `--rescatar=jabura:N` trae también los
   documentos (`documentos: true`). Títulos corregidos: `tools/otzar/jabura_titulos.json`
   (nombre de archivo → {"t": título}); `mantenimiento.py` (`titulos_jabura`) lo
   suma a `jabura\titulos.json` (el publicador cambia el título en el feed sin
   cambiar el guid) y la app (`arcTitulosCurados`, admin) corrige el shiur ya importado.
   Emparejar con Spotify: si el parecido de letras no llega a 0.90, `elegirPorPalabras`
   compara solo las palabras que dicen de qué trata (sin relleno, sin nombre del Rab
   y sin las que salen en >30% de los episodios del show), con el mismo candado de
   números de serie, y no adivina si dos empatan.
12. Frenar un show (paso [48], `--frenar=show`): pausa su anuncio, aparta su
   `podcast_bot.py` (queda `podcast_bot.py.pausado` y en su lugar uno que no hace nada,
   así ni ACTUALIZAR ni ANUNCIAR publican), aparta sus `canales_youtube` (el robot de
   fiestas buscaba en TODOS los canales y metía otros rabinos) y, con
   `tools/otzar/limpieza_<show>.json`, quita esos episodios del feed en GitHub (los mp3
   quedan en archive.org; el feed de antes queda en la carpeta del show). `--reanudar=show`
   lo deshace; `--nuevo-host=show:RSS` (el show pasó a Spotify for Creators) pone
   `<itunes:new-feed-url>` en el feed viejo. Así se frenó `ravyitzchakyosef` (13/10/2026):
   de 170 episodios, 109 no eran del Rab Yitzjak Yosef (otros rabinos, Rab Ovadia zt"l,
   una descarga de otro canal del 9/8); el usuario lo sube a mano desde Creators.
   `--pausar=show` / `--despausar=show` (paso [49]) solo pausan el ANUNCIO del robot
   (`anunciar.<show>.pausado`), sin tocar feeds ni bots. Mishlei quedó en pausa el
   13/10/2026 (la gente se saturó; luego viene otro curso).
   `--quitar-del-robot=show` (paso [51]) lo saca de `config_whatsapp.json` (anunciar,
   escuchar, escuchar_directo) y de `grupos_registrados.json`, con respaldo, sin tocar
   archivos ni feed: así salió `ravyitzchakyosef` (18/10/2026). En los anuncios armados con
   `armarMensaje`, `conPlataformas` mete Apple/Amazon/SoundCloud DESPUÉS de Spotify y ANTES
   del grupo de WhatsApp (orden pedido: Spotify, Apple, WhatsApp).
   `--quitar-grupo=show:parte del nombre` (paso [53]) quita un grupo de los anuncios de un show
   (su link en `anunciar.<show>.invite` y el grupo en `grupos_registrados.json`): ofirmalka
   anunciaba también en el grupo de Pinto (23/10/2026). `plataformas.py` avisa al chat del
   "!reporte" si un grupo lo usan exactamente dos shows; `diagnostico.py` dice a qué grupos
   anuncia el show y quién más los usa.
   Amud Yomi (paso [52], siempre): `daf_diario.js` del usuario manda el amud de MAÑANA;
   `amud_cuando` le pone arriba "📅 Mañana · Tomorrow · מחר" (o "Hoy · Today · היום" si la
   fecha del renglón es hoy). Con respaldo y `node --check`; si el archivo cambió, no lo toca.
13. Piloto automático (oct/2026; el usuario pidió dejar de apretar botones):
   `tools/otzar/piloto.py` (en `C:\OTZAR\jabura\`, se abre con `PILOTO.bat` junto al robot).
   Cada 5 min: si el robot guardó un audio nuevo en cualquier carpeta fuente, corre
   `mantenimiento.py` (lo de ANUNCIAR.bat); si no, una vez por hora. Cada 30 min corre
   `podcast_bot.py` de los shows de YouTube (lo de ACTUALIZAR; salta pausados/manuales y
   los de `--frenar`). Después de publicar y cada 15 min escribe `comando.txt` = anunciar
   (solo de 5:30 a 22:00). Nada en Shabat/Yom Tov: desde las 16:00 de la víspera hasta la
   puesta del sol + 50 min del último día (`puestaSol`/`puesta_sol`, NOAA para CDMX, ±1 min de
   hebcal), así Motzaei Shabat ya se anuncia; el robot tiene el mismo candado
   (`bloqueoSagrado` en `anunciarInterno`, también para el botón y el vigilante). `PILOTO_PAUSA.txt`
   lo pausa; ajustes en `jabura\piloto.json`; log en `C:\OTZAR\piloto.log`. Necesita la PC
   prendida: para que funcione con la PC apagada hay que llevarlo a un servidor.
   Más rápido (4/11, el usuario: "que desde que mandan el shiur al grupo a que lo mando tarde muy poco"):
   `mantenimiento.py` sin argumentos es RÁPIDO si el completo corrió hace < 1 h (`jabura\.mantenimiento_completo`):
   solo publica los shows con audio nuevo desde su `.ultima_publicacion` (fuentes: audios_whatsapp, la
   carpetaDestino del robot, correo_carpeta) + alinear, títulos fijos, ids, fechas y `sin_atrasos` de esos shows
   (y de los nunca memorizados); lo demás (SoundCloud, Apple, parashá, fiestas, limpieza, encabezados) lo hace
   el completo cada hora. `--completo` / `--rapido` lo fuerzan. ANUNCIAR.bat lo aprovecha sin cambiar. El piloto
   corre YouTube en un hilo aparte (antes un audio de WhatsApp esperaba hasta que terminaran los ~20 shows de
   YouTube) y mientras tanto el mantenimiento va en rápido; da la orden de anunciar cada 5 min (antes 15). Lo que
   queda de espera es lo que tarde Spotify en tomar el episodio (el robot no anuncia sin su link exacto, salvo
   `spotify_espera_horas`).
14. Vigilancia y mudanza (oct/2026): el piloto vuelve a abrir el robot si `robot.lock` no
   se refresca en 3 min (máx. una vez cada 10 min), escribe `C:\OTZAR\piloto_reporte.txt`
   y deja avisos en `<robot>\avisos\*.txt` (reporte de las 7:00, disco < 5 GB, mantenimiento
   o anuncio que falla 3 veces); el robot los manda al chat que se registró con "!reporte"
   (privado; el primero que lo manda, después solo ese) y no los manda en Shabat/Yom Tov.
   Desde ese chat: "!estado", "!pausa" (crea `PILOTO_PAUSA.txt`), "!sigue". `PILOTO.bat` se
   reabre solo si el piloto se cae. `tools/otzar/mudanza.py empacar|desempacar|revisar` pasa
   `C:\robotwhats` (con `sesion_baileys`) y `C:\OTZAR` a la HP que queda prendida: copia sin
   borrar, inventario de Node/Python/ffmpeg/pip, instala lo que falte con winget/pip, pone
   `OTZAR_inicio.cmd` en la carpeta Inicio de Windows (robot y piloto al prender) y powercfg
   (sin suspender con corriente, tapa = nada, CPU 85% para menos calor).
15. Audios fuera de la PC (oct/2026; el usuario no quiere guardarlos, "no quiero perder shiurim"):
   `tools/otzar/espacio.py` (en `C:\OTZAR\jabura\`). Sin argumentos: cuánto ocupa cada show,
   cuántos ya están en archive.org con el mismo tamaño, y manda al repo (`tools/otzar/bots/`)
   cada `podcast_bot.py` distinto (revisando que no lleve llaves) y `espacio_reporte.txt`.
   El 20/10/2026: 70 GB en la PC, 66 GB ya en archive.org, disco con 703 GB libres.
   `limpiar` lista; `limpiar --si` aparta a `C:\OTZAR\_papelera\<fecha>` (14 días y se borra)
   solo lo que tiene en archive.org el MISMO md5 y ya está en el feed (shows frenados: sin
   feed), y los originales de WhatsApp ya en `procesados_whatsapp.txt` con su mp3 en archive.org;
   deja los de los últimos 7 días y los 3 más nuevos de cada carpeta; antes pone
   `solo_agregar: true` (sin eso `generar_feed` rearma el feed con la carpeta y perdería
   episodios). Los bots saben qué bajaron por `ya_descargados.txt`/`procesados_whatsapp.txt`
   (no por los mp3) y el robot baja el audio del anuncio de archive.org, así que no dependen
   de la carpeta. Nunca la jabura (G:, Drive compartido de Saúl) ni nada fuera de C:\OTZAR.
   Con `limpieza_auto.json` `mantenimiento.py` (`limpieza`) lo corre una vez al día.
16. Show nuevo de YouTube (paso [55], `--youtube-nuevo=clave`, nov/2026): todo sale de
   `tools/otzar/canales/<clave>.json` (title, description, author, idioma, categoria, portada en
   base64 + sha256 y `youtube`: url, prefijo, revisar_ultimos). Arma `C:\OTZAR\<clave>` con el
   podcast_bot de los shows de YouTube más 3 parches SOLO para ese show (`_parche_youtube`): el mp3
   toma la fecha en que se subió el video (`%(timestamp)s` → `os.utime`), así la carga inicial del
   más nuevo al más viejo sale en orden en Spotify; el feed entre lotes se lee de la API de GitHub
   (Pages cachea 10 min y un lote borraba el anterior); y `corriendo.lock` para que piloto y una
   ventana a mano no corran a la vez. config con `solo_agregar`, repo + Pages + portada + feed con
   encabezado. El piloto lo toma solo (15 min por vuelta). Así entró `biderman`: הרב ירחמיאל יוסף
   בידרמן שליט"א, @TheBeautyOfJudaism (היופי שביהדות), los últimos 300; el logo del canal mide
   98x98 en YouTube, la portada es esa imagen agrandada a 3000 con limpieza y enfoque. No se anuncia.
   Spotify del show: 1OjW9J8D1TQ4pvQ6pbhUvG (3/11/2026; el feed ya tenía 304 shiurim).
   Carga inicial sin parar (`tools/otzar/carga_youtube.py`, en `C:\OTZAR\jabura\`): el paso [55] la
   arranca en su ventana minimizada "CARGA <show>" y deja `OTZAR_carga_<show>.cmd` en Inicio de Windows
   (si se apaga la PC sigue al prender). Corre podcast_bot.py vuelta tras vuelta (nada en Shabat/Yom Tov,
   `bloqueo` del piloto) hasta "0 por bajar" (o 3 vueltas sin bajar nada); entonces se quita de Inicio,
   baja `revisar_ultimos` a 20 y deja `CARGA_TERMINADA.txt`. Avance en `<show>\carga.log`.
   archive.org rechaza nombres de más de 230 bytes (hebreo = 2 bytes por letra): el parche 4 baja con
   `%(title).170B` y `--replace-in-metadata` (`quitar_del_titulo`: el nombre del Rab al final de cada
   título); sin `prefijo`, porque el bot lo decidía con el título en INGLÉS que da la lista de YouTube
   (traducción automática) y lo repetía. `nombres_cortos` en la carga acorta los que ya bajaron largos.
   Más shows así (4/11): `chicurel` (Rabino Moisés Chicurel, español), `yitzchakcohen` (Rav Yitzchak Cohen,
   Shaarei Zohar / Matok MiDvash, hebreo; `quitar_del_titulo` quita "- שיעור תורה מפי הרב יצחק כהן…") y
   `pinchastaylor` (Jabad, inglés): su canal sube casi pura política, así que `youtube.urls` = solo sus listas de
   Torá (una entrada de `canales_youtube` por lista) y `youtube.excluir_titulo` con nombres de políticos. Portadas =
   la foto del canal a 1400 (yt3.googleusercontent.com `=s1400`).
   Y (4/11) `yechezkelozer` (su canal + Musayof @musayof-livestream filtrado por su nombre), `reuvenelbaz` (canal
   no oficial de Or HaJaim, solo shiurim), `lugasi` (solo los de 20+ min) y `kachlon` (sin política). Parche 7 de
   `_PARCHES_YT`: la lista plana trae la duración; por canal `min_minutos` (sin canciones ni clips), `filtro_titulo` y
   `sin_repetir` (no baja un video con la misma duración ±3 s que uno ya bajado o listado en el canal principal:
   Musayof sube los mismos shiurim que el canal de Rav Ozer; `duraciones.json` en la carpeta del show).
   `youtube.canales` en canales/<clave>.json: lista de {url, filtros} (uno por canal_youtube).
   `yarchi` (HaGaon HaDayan Rav Aharon Yarchi: su canal + Musayof) y `glazer` (Rav Lior Glazer: su canal @glazerland
   sube también a otros rabinos → filtro por su nombre en todos; + Musayof, "הגיע זמן הגאולה" y "כולל חזון עובדיה בן
   זכאי", con sin_repetir). El registro de duraciones del canal principal va DESPUÉS de los filtros (solo los de ese Rab).
17. Rab Itzjak Yosef (nov/2026): Benny Cattan manda el link de YouTube por WhatsApp y un módulo del
   usuario (no está en el repo) lo baja y lo agrega a NUESTRO feed (rabmeireliyahu.github.io/
   ravyitzchakyosef/feed.xml, 64 shiurim limpios, el 2/11). El 2/11 el show de Spotify
   3dNq8BgToKoChJjKw2XCkK (el de los seguidores) salía "no disponible" y el RSS de Creators
   (anchor 1186949fc) daba 404: el cambio de host a Creators quedó a medias. Hay que reclamar el MISMO
   show con nuestro RSS (cuenta del correo del feed, rabmeireliyahu@gmail.com) para no perder seguidores.
   Anuncio (paso [56], `--anunciar-en=show:LINK`): grupo L63l5BGRA0eCMSgpM7M2M1, título + Spotify,
   solo lo nuevo (`solo_ultimos` 1); queda en pausa (`esperando_spotify`) hasta que `--spotify=show:LINK`
   ponga el link, y entonces se prende solo.
18. Shalom Bait (Efshar Letaken, Rab Igal Snertz; nov/2026): el curso (8 semanas, 1 clase por semana) lo
   programó otra sesión en el repo rabmeireliyahu/efshar (rama claude/peaceful-maxwell-a9zajy,
   herramientas/): shalom_bait.py (revisar/preparar/semana; las clases salen de G:\…\Tikun - Shalom Bait) y
   whatsapp/shalom_bait_whatsapp_setup.py (parches SB:excl/SB:semana/SB:apple* al robot + entrada
   "shalombait": curso, filtro_titulo, dia_semana 1, dias_gracia 3). Su robot_whatsapp.js ES el robot del
   usuario completo (lo nuestro + Mishlei + "subir por link" de Benny + Shalom Bait): desde el 2/11 es la
   copia de tools/otzar (antes la nuestra no tenía esos parches y el reemplazo de emergencia los borraba).
   Paso [57] `--shalom-bait`: baja los scripts, corre el setup (si falta SB:semana; si no entra, pone la
   copia del repo), grupos POR NOMBRE (los de efshar/mishlei que no son de nacach = Rab Snertz, exactamente
   2, + el "3 …" y el "6 …"; si no cuadra, la entrada queda en pausa), Spotify de efshar, apple_esperar
   false (que salga hoy), spotify_espera_horas 2; preparar si hace falta; semana --forzar --sin-portada si el
   feed no tiene ninguna; espera a ver "Shalom Bait 1" en el feed publicado; reinicia el robot (node con
   robot_whatsapp.js; no abre otro si su ventana lo relanza) y escribe comando.txt. Cada semana:
   mantenimiento.py (`shalom_bait_semanal`) corre `semana auto --sin-portada` (domingo a miércoles, 1 por
   semana) y, si aparece C:\OTZAR\efshar\portadas\portada_shalombait.jpeg, la sube y la pone en las
   clases ya publicadas (<itunes:image> por item). El audio solo existe en G: (no en archive.org): la subida
   solo puede correr en la PC.
19. Series fuera de un show (paso [58], `--sacar-series=musar`, nov/2026): `SERIES_FUERA` en el
   instalador (musar: "עמוד היומי" de Rab Elimelej Biderman y "שער הביטחון" de Rab Igal Cohen). Quita del
   feed lo que ya estaba (54 el 4/11; los mp3 quedan en archive.org), pone `excluir_titulo` en el canal de
   ese Rab (con las grafías en inglés: la lista plana de YouTube trae títulos traducidos), `excluir_titulo`
   en anunciar.<show> (el robot no las manda) y `quitar_del_feed` [[rab, regex]] en el config del show:
   mantenimiento.py (`quitar_del_feed`) las vuelve a sacar si se cuelan y las marca como anunciadas.
   Portadas para Apple (paso [59], siempre): Apple no publica sin portada cuadrada 1400-3000. El 4/11:
   ahavatjesed, golan, krohn y meital tenían portada.jpg en 404 y ravmeir era 1280x720.
   `canales/portadas_fijas.json` (base64 + sha256 en canales/portadas/): se sube como portada.jpg y como
   portada_<fecha>.jpg con el feed apuntando ahí (`portada_fechada`); `portada_sha256` en el config evita
   repetir. Hechas: ravmeir (recorte al centro), meital (foto del canal @harabanitmeital) y ahavatjesed
   (el Jafetz Jaim, foto de 1923 coloreada, Wikimedia CC BY-SA 4.0; 4/11).
20. Drive para Sammy (paso [60], `--drive-sammy[=RUTA]`, nov/2026): todos los shiurim de todos los shows
   (menos dafyomi = Daf Yomi de Vaserman/Jabrutouch y shawat, ya ordenados por masejet; y sin las series sacadas de musar) en un Google Drive por tema, como el de Rab
   Shweke: `1. Parashá/<libro>/<NN parashá>`, `2. Jaguim/<fiesta>`, `3. Halajá/<Óraj Jaim|Yoré Deá|Even
   HaEzer|Jóshen Mishpat|Varios temas>/<tema por siman del ש״ע>` (Mishná Berurá y Yalkut Yosef enteros en
   `00.`), `4. Musar y Emuná/<Rab>`, `5. Tanaj`, `6. Shmirat HaLashon y Ahavat Jésed`. El 4/11: 9,911 shiurim,
   184 GB. El plan (carpeta + nombre de cada uno) es `tools/otzar/drive_sammy_plan.json.gz`, armado aquí con
   `tools/otzar/drive_sammy_armar/` (`juntar.py` lee los feeds → `clasificar.py` + `rabs.py`, nombres de los
   Rabanim; luego gzip de plan_drive.json). En la PC `drive_sammy.py` copia de C:\OTZAR lo que ya está (mismo
   nombre y tamaño) y baja lo demás de archive.org a `C:\PARA SAMMY\Shiurim Otzar HaTorah` (carpeta normal: el usuario no
   tiene Drive en la PC; Sammy la sube a SU Google Drive; `=RUTA` para disco externo), sin Shabat, con candado, reanudable, Inicio de Windows hasta terminar, ÍNDICE.txt arriba.
   Para lo nuevo: volver a armar el plan y correr el paso otra vez (salta lo que ya está).
   MEJOR (4/11, el usuario: "se va a tardar mil en meterlos a su Drive"): `tools/otzar/drive_sammy_colab.ipynb`,
   que Sammy abre en Google Colab con SU cuenta: monta su Drive y baja de archive.org directo a "Mi unidad\Shiurim
   Otzar HaTorah" desde los servidores de Google (sin la PC de Otzar ni su internet), 6 a la vez, reanudable
   (Ejecutar todo otra vez). Lee el plan del raw de esta rama. Van DENTRO de su carpeta de Kolelim
   (`CARPETA`, se busca por nombre sin acentos/mayúsculas, hasta 2 niveles, en Mi unidad y unidades compartidas)
   o la del link que pegue en la casilla `LINK_DE_TU_CARPETA` (API de Drive: sube de padre en padre hasta la raíz).
   Al final (4/11): van en `Kolelim…/Shiurim Otzar HaTorah` (`SUBCARPETA`; "Kolelim/Colelim/Kollelim" con o sin
   "Mexico") y SIN DUPLICAR lo que Sammy ya tiene: el plan lleva el md5 de archive.org (`m`, 9,706 de 9,911; los
   de anchor no) y el notebook lista con la API de Drive el md5Checksum de todos sus audios (todas sus unidades):
   lo que ya tiene no se baja («Ya los tenías (no se bajaron).csv»; sin md5 compara por tamaño > 200 KB).
   Deja también «MD5 de todos los shiurim.csv» (carpeta, archivo, md5, bytes, fecha).
   Subcarpetas (`afinar` en clasificar.py): Elul/Selijot · Rosh Hashaná · Aseret Yemé Teshuvá; Halajá de Shabat
   por tema (por número de siman si lo dice, si no por palabras); Moadim de halajá por jag; Yalkut Yosef de 100
   en 100; Musar por tema solo si ≥60% del Rab tiene tema claro (si no, por Rab). "מוצאי שבת"/"שבת שובה" no hacen
   al shiur de Shabat. 226 carpetas el 4/11. Al rearmar: juntar.py → clasificar.py → pasar `m`/`b` (md5 de
   archive.org) del plan anterior por url → gzip. El notebook lee el plan de la rama: no cambia su link.
21. Shas unido (5/11/2026): `tools/otzar/shas_unido.py` junta en UN feed (rabmeireliyahu.github.io/shas) los
   podcasts de una masejet cada uno de Rav Naftali Vasserman (מחוברים לתורה) sin tocarlos: busca en C:\OTZAR los
   shows cuyo config nombra a וסרמן/מחוברים לתורה y una masejet (o `--rss=archivo`), ordena masejet por masejet
   (orden del Shas) y daf por daf ("דף י"א ע"ב", "Daf 23b"; la הקדמה antes del daf ב), `itunes:type serial` con
   fechas seguidas desde 2015 (el primero, el más viejo), mismos mp3, guid "shas-<guid>". `--ver` = prueba en seco.
   Examen semanal de Tawil: cada JUEVES 9:17 (desde el 6/11; antes viernes) la tarea "Examen Tawil (jueves)" despierta a la sesión de Títulos Tawil, que transcribe
   las clases de la semana y escribe `tools/otzar/examenes/tawil_<viernes>.txt` (6 preguntas de opción múltiple:
   3 fáciles, 1 media, 1 medio difícil, 1 muy difícil) y `..._respuestas.txt`; en la PC `examen_tawil.py` lo muestra
   y lo copia para pegarlo en WhatsApp el Motzaei Shabat (`respuestas` da la clave).
   Cómo se hace el examen (8/11, lo pidió el usuario: "siempre hazlos difíciles así y bien escuchado"): 6 preguntas, TODAS
   de 1 punto y sin decir si son fáciles o difíciles; las 4 opciones se parecen (son cosas que de verdad salen en la clase o
   que suenan bien: otros momentos del rezo, otros minutos, otra regla cercana), nunca opciones obvias o de relleno; cada
   pregunta y su respuesta salen de lo que DIJO el Rab, transcribiendo el audio COMPLETO y comprobando la frase exacta. El
   modelo es tawil_2026-11-06.json (la versión difícil). El mensaje para el grupo es el del usuario ("Shavua Tov! Les
   compartimos la autoevaluación…", `mensajeGrupo_`); `rehacerExamen` en el Apps Script arma un Form nuevo si se corrige.
   El examen va en Google Forms (5/11): la tarea escribe también `tawil_<viernes>.json` (preguntas, 4 opciones, índice
   correcto, puntos 1/2/3/4 por dificultad, explicación) y `tools/otzar/apps_script_examen.gs` (Apps Script del usuario,
   `instalar` una vez; disparador DIARIO 13:00, nunca en Shabat, cada examen una sola vez; acepta la fecha del viernes o la
   del jueves) arma el Form tipo cuestionario con nombre, calificación y explicación, lo guarda en la carpeta "Exámenes Rab
   Yosef Tawil" y le manda por correo el MENSAJE PARA EL GRUPO ya armado ("Este es el examen…" + link, `mensajeGrupo_`). Shas: los podcasts de cada masejet
   están en Anchor (Spotify for Creators), no en C:\OTZAR: `shas_unido.py` pide pegar su RSS o su link de Apple
   (los guarda en `shas_rss.txt`). Los 37 RSS (5/11) están en `tools/otzar/shas_rss.txt`: 2,696 shiurim, las 37 masejtot
   con Guemará; faltan solo dapim sueltos que no están en sus feeds (ב״מ לא; ב״ב נ, קכה, קנו, קסא, קסח; סנהדרין טו, צא, קא;
   מכות ג; מעילה לג). Kachlon (5/11): solo títulos de Torá (`filtro_titulo`) y `quitar_del_feed`
   (lo pasa el paso [55] desde canales/kachlon.json) sacó lo de política/noticias que ya se había colado.
22. Videos como audio (9/11/2026): Peretz y Ofir Malka a veces mandan el shiur en VIDEO a su grupo fuente y
   el robot solo subía audio ("SIN AUDIO … llegó un VIDEO"). Ahora (`videoComoAudio`: peretz, ofirmalka o
   `"videos_como_audio": true` en escuchar.<show>) el robot baja el video, `videoAAudio` le saca el audio con
   ffmpeg (aac 96k mono, .m4a) y sigue como cualquier audio: el texto del video es el título. `--rescatar=peretz,ofirmalka`
   pide también los videos (`"videos": true` en rescatar.json) desde la fecha pedida. Parche del instalador (4 hunks,
   marcas "function videoComoAudio", "r.videos && contenido(m).videoMessage").
   Davidsohn (9/11): en 14 días el log no tiene NI UN mensaje de su grupo fuente aunque el robot está dentro y le
   mandaron audios; se pidió rescate (`--rescatar=davidsohn:14`). Tawil #45 (Día 45) no llegó al robot: se subió a
   mano a rabmeireliyahu/tawil/audios/dia45.mp3 (GitHub Pages, no archive.org), guid dia45.mp3, silenciado.
7. Tefila y Hilu anuncian con link del show + audio directo (`sin_spotify`,
   `link_audio`) hasta que el show de Spotify lea nuestro feed; el redirect
   lo hace el usuario en Spotify for Creators y luego corre
   `--redirigido=tefila,hilu` (paso [26]), que activa el link exacto.
   Si un parche del robot no entra, el instalador reemplaza el robot entero
   por `tools/otzar/robot_whatsapp.js` (que es el mismo robot parchado), con
   respaldo `.bak_<fecha>`.

23. Rab Beto Turquie (`turquie`, 9/11/2026): show nuevo con `--nuevo=turquie --nuevo-grupo=…KUkxqCaNubuCJUtWa5jGwc
   --anunciar-en=…` (anuncio en pausa hasta tener Spotify), portada genérica (Sefer con marco dorado, 3000x3000) en
   `canales/portadas/turquie.b64` (paso [59]). Los viejos (Zoom 2020-2021, Drive 1CXY6jZ5mJh8FUHujrGUJoOASDmXU_oxe) van en
   `tools/otzar/drive/turquie.json` (27, ordenados y titulados a mano, solo el audio de cada carpeta) y
   `drive_a_show.py turquie --lista` los baja del Drive con su fecha real: quedan abajo de los de WhatsApp.
   Pages de `turquie` y `shas` NO quedó prendido por la API (feed en el repo, 404 en github.io): se prende a mano en
   Settings → Pages (main, root). Sin Pages, podcast_bot no puede leer el feed y no publica.
   Estadísticas (`estadisticas_op3.py`): todos los feeds pasan por op3.dev; descargas y horas (descargas × duración)
   por show y rango, con robots aparte (indexadores/research) y "navegador" separado de "apps". Spotify no pasa por
   OP3 (guarda su copia): sus números salen de Creators. Shows nuevos no tienen datos hasta que estén en Podcast Index.
   El reporte de Jeshván 5787 está en el panel (artifact Cff7xbGBWcva1F1xKwtKeZ).
24. Examen de Tawil automático (20/11/2026): 10 preguntas (tarea "Examen Tawil 10 preguntas (jueves)", 9:17, en la
   sesión de Títulos Tawil; la vieja de 6 quedó apagada). El Motzaei Shabat, 30 min después de Rabenu Tam (puesta del sol
   + 72 + `examen_despues_min` 30; 19:39 el 21/11), el piloto (`examen_tawil`) pide el link a la aplicación web del Apps
   Script (`examen_url` en jabura\piloto.json, `--piloto-ajustes=examen_url=…/exec`): el script arma el Form si falta (uno
   nuevo si el .json cambió: clave = nombre + md5) y devuelve {link, dias, resultados}; el piloto deja el mensaje en
   `<robot>\salida\examen_tawil_<sábado>.json` ("Shavua Tov… Examen de los días A al B… autoevaluación; el examen con premio
   es mensual… link", `mensaje_examen`) y el robot (MENSAJES PROGRAMADOS) lo manda a los grupos de Tawil que no usa otro
   show (sin los generales 3 y 6); al pasar a salida\enviados, el piloto llama `?enviado=1` y el script manda UN correo
   con el link y la hoja de resultados. Sin disparadores ni correos diarios (eran los "100 mails").
   Piloto (20/11): la HP se dormía con la pantalla apagada (Modern Standby corta internet): `mantener_despierta`
   (SetThreadExecutionState), `sin_quickedit`, `matar_robot_colgado` antes de reabrir y aviso si la PC estuvo dormida.
   mantenimiento: no sella un show si podcast_bot dijo "Fallo Archive" (antes el modo rápido ya no lo reintentaba).
   En la HP faltaban las claves de archive.org (`ia configure`; las guarda en el usuario de Windows, no en C:\OTZAR).
   Se actualiza solo (20/11): cada hora el piloto (`actualizarse`, lista `AUTO`) baja de ESTA rama los .py que ya
   tiene C:\OTZAR\jabura; si cambiaron y compilan, los pone (respaldo .antes_auto) y si cambió piloto.py se reinicia
   (PILOTO.bat lo reabre). Los cambios al robot (JS) siguen necesitando el instalador. `"auto_actualizar": false` lo apaga.
25. Control a distancia (23/11/2026; el usuario: "reporte de errores y poderlo arreglar a distancia"): el piloto
   (`distancia`) crea con el github_token.txt de la PC el repo PRIVADO `<usuario del token>/otzar-estado` y cada 20 min
   sube `estado.txt` (procesos node/python, robot vivo, unidades y espacio, claves de archive.org, ajustes, estado del
   piloto, últimas 200 líneas de piloto.log y 250 del log del robot). Órdenes: `ordenes.json` en ese repo, lista de
   {"id", "accion", "args"}; cada id corre UNA vez (cada 2 min se revisa) y su salida queda en `resultados/<id>.txt`.
   Acciones: `instalar` (baja instalar_otzar.py de esta rama y lo corre con args, p. ej. ["--sin-drive","--rescatar=hilu:2"]),
   `mantenimiento` (args, p. ej. ["--completo"]), `script` ({"script": "diagnostico.py", "args": ["hilu","2"]}, de
   tools/otzar), `py` ({"archivo": "C:\\OTZAR\\efshar\\shalom_bait.py", "args": [...]}: un .py que ya está en C:\OTZAR o
   C:\robotwhats), `reiniciar_robot`, `reiniciar_piloto`, `reiniciar_pc` (shutdown /r en 1 min; necesita inicio de sesión
   automático para que al volver se abran robot y piloto). Nada en Shabat/Yom Tov. Para leerlo desde aquí: add_repo del repo.
   Arreglado así el 23/11: Shalom Bait 4 no salía porque `shalom_bait_listo\` (las clases ya convertidas) no pasó en la
   mudanza y shalom_bait.py creía el curso completo → `shalom_bait_remoto.py` (preparar desde G: + semana auto); el curso
   tiene 11 clases. YouTube no bajaba desde el 17-18/11: yt-dlp 2026.10.26 sin runtime de JavaScript ("Requested format
   is not available") → `actualizar_ytdlp.py` pone `--js-runtimes node` en %APPDATA%\yt-dlp\config.txt (Node ya está).
26. Audio siempre reproducible (23/11/2026; se lo pidieron al usuario: "que se pueda reproducir en WhatsApp con la
   flechita", la gente no descarga archivos): el robot mandaba como DOCUMENTO todo audio de más de 16 MB (`MB_COMO_AUDIO`);
   ahora `preparaReproducible` / `compactarParaWhats` lo pasa a Opus mono (ffmpeg, `-vbr constrained`, 12-40 kbps según la
   duración de ffprobe, para quedar < 14.5 MB) y lo manda como audio (`audio/ogg; codecs=opus`, ptt false). Si no cabe
   (más de ~2.5 h) o ffmpeg falla, va como archivo como antes. Parche del instalador, marca "AUDIO REPRODUCIBLE (nov/2026)".
27. Examen Tawil sin volver a pegar código (26/11/2026; el usuario recibía ~20 correos de proyectos viejos y el Form de esta
   semana salió con «publicar calificación: más tarde» porque su proyecto tenía la versión sin plantilla): el proyecto de
   Apps Script lleva SOLO `tools/otzar/apps_script_examen_cargador.gs`, que en cada llamada baja `apps_script_examen.gs`
   del raw de esta rama, lo evalúa (`doGet`→`doGetReal_`, `instalar`→`instalarReal_`, `rehacerExamen`→`rehacerReal_`) y
   guarda copia en las propiedades. `permisos_` (nunca se llama) hace que Google pida los permisos. Así cualquier cambio al
   examen se hace en el repo. El Form nuevo sale copia de PLANTILLA (cuenta rabmeireliyahu): si el proyecto está en otra
   cuenta, la copia falla y vuelve a salir «más tarde». Para revisar desde aquí: el Form público trae en
   FB_PUBLIC_LOAD_DATA_[1][10] el índice 3 = 2 cuando la calificación es inmediata (None = más tarde).
28. Jajam David Cohen · Shiurim de Jóshen Mishpat (30/11/2026): show que ya existía en Spotify (6MPQin0VFqJxDOCef971RM,
   anchor fdcf50dc, 74 episodios, 0.54 GB). `--nuevo=davidcohen … --guids-originales=davidcohen --david-cohen` (paso [62],
   `DAVID_COHEN`): anuncia en su grupo (DNDEMlZa68wBp7qTInCUAD) + los generales 3 y 6 (los de Tawil que no son suyos), CON
   audio reproducible, plantilla título/Spotify/Apple/grupo y "· Jajam David Cohen". Los shiurim (1 por semana, ~15 min)
   llegan por CORREO de a85894986@gmail.com al buzón del usuario (la HP SÍ entra por IMAP: no tiene Techloq; falta la
   contraseña de aplicación → `--correo=davidcohen:<buzón>:a85894986@gmail.com --correo-clave=…`). Llegan como "Joshen N";
   el título bueno ("#N <tema corto que englobe los casos> · Jóshen Mishpat", como Tawil) va en `temas/davidcohen.json`
   por guid tras transcribir el audio, y `esperar_titulo` (regex `^(?!#\d+ )`, parche del robot "ESPERAR TITULO") hace que
   el robot no lo anuncie (ni lo marque) hasta que el feed trae ese título. El #1 se anuncia como primero.


29. Peretz rápido (30/11/2026; el usuario: "cuando llegue un shiur de Peretz que lo suba y lo mande ya, y en 3 y 6"):
   paso [63] `--peretz-rapido` pone en anunciar.peretz `"inmediato": true` (parche del robot "PERETZ RAPIDO": no busca
   el episodio en Spotify, sale en cuanto el feed lo trae, sin link de Spotify y NUNCA el del show), `sin_audio: false`
   (manda el audio reproducible; `gruposConAudio` no lo repite en su grupo fuente, donde ya está), plantilla título +
   grupo de WhatsApp, y suma los generales 3 y 6 (los invites de Tawil que no son suyos). El piloto ya reacciona al
   audio nuevo sin esperar los 5 min (mantenimiento rápido + anunciar): unos 3-5 min de punta a punta.
   Sesión de Claude EN la HP (30/11): el usuario abrió una sesión local en LAPTOP-M0CDF96Q; su guía es
   `tools/otzar/GUIA_SESION_HP.md` (revisar, reabrir, reportar; los cambios se hacen en el repo).
30. Error 405 (1/12/2026): desde las ~20:00 del 30/11 WhatsApp rechazaba con 405 la versión de WhatsApp Web que trae
   Baileys 7.0.0-rc14 (2.3000.1043857760; rc14 es la última en npm). Parche del robot "VERSION WA WEB (dic/2026)":
   `versionWaWeb()` pide la vigente con `fetchLatestWaWebVersion` (web.whatsapp.com/sw.js, client_revision; 1056643362 el
   1/12) y la pasa como `version` a makeWASocket; si no responde, `VERSION_WA_RESPALDO` [2, 3000, 1056633114] (la del
   arreglo de Baileys, PR #2944). Si vuelve un 405 que dura horas: subir VERSION_WA_RESPALDO o actualizar Baileys.
31. Rab Abraham Beto Turquie (1/12/2026): portada nueva (la que mandó el usuario, 1400x1400) en `canales/portadas/turquie.b64`
   (portadas_fijas, paso 59) y encabezado del feed en `canales/turquie.json` (nombre/autor "Rab Abraham Beto Turquie", paso 50,
   `CANALES`). Paso [64] `--turquie`: anuncia en su grupo nuevo DkUNRyxCU616nAmdoNN46O (otzar es admin) + generales 3 y 6, ya no
   en el grupo fuente "Shiurim Rab beto turquie" (de ahí se siguen tomando los audios); `inmediato` (todavía no tiene show en
   Spotify), con audio, `solo_ultimos` 2; prefijo de los títulos nuevos "Rab Abraham Beto Turquie ·" (los publicados no se tocan).
   Spotify del show (1/12, tarde): 3o3vmwUe7w235sAJVoZCUH (lo dio de alta con nuestro feed): el paso [64] ya no va `inmediato`,
   sale con el link del EPISODIO (+ Apple cuando lo tenga, + grupo). Apple: pendiente que el usuario mande el link.
32. David Cohen en GitHub (1/12/2026, plan B): archive.org rechazó las subidas de `rab-davidcohen` ("appears to be spam",
   503; el usuario escribió a info@archive.org). No se intenta otro ítem (podría bloquear la cuenta de todos los shows).
   Paso [65] `--github-hosting=davidcohen`: pone `tools/otzar/podcast_bot_github.py` como podcast_bot.py del show (el de
   archive.org queda en podcast_bot.py.archive; config `hosting: github`): audios nuevos (correo) → mp3 → `audios/` del repo
   del show (Pages) → feed.xml (op3 + github.io). Corre antes de `--guids-originales` (IDs de Spotify + los rescatados como
   ya anunciados) y de `--david-cohen` (el #1 se anuncia). Si archive.org lo desbloquea: volver a poner podcast_bot.py.archive.
33. Recibir en vivo (1/12/2026): con la versión nueva de WhatsApp Web el robot solo recibía al reconectar (`append`) y
   nada en vivo (`notify`: EVENTOS sin messages.upsert(notify), solo recibos). Parche "RECIBIR EN VIVO (dic/2026)":
   `markOnlineOnConnect` en true (`"en_linea": false` en el config lo apaga) y, si pasan `reconectar_min` (30) minutos
   conectado sin un mensaje en vivo, se reconecta (nunca a media corrida de anuncio): al volver, WhatsApp entrega lo pendiente.
34. Que se quede vivo (2/12/2026): `reconectar_min` por omisión 10 (hunk aparte; el de la sección 33 queda igual) y paso
   [66] `--vigia`: tarea de Windows "Otzar Vigia" cada 5 min con `tools/otzar/vigia_otzar.ps1` (en C:\OTZAR\jabura): si
   el piloto no corre o lleva > 60 min sin refrescar piloto.lock, lo cierra y lo reabre con PILOTO.bat (el piloto revive
   al robot); si hay dos pilotos cierra el más viejo. Log en C:\OTZAR\vigia.log. Lo instala el usuario desde la HP.
35. Audio en todos (2/12/2026; el usuario: "no estás mandando el audio en todos los grupos"): paso [67]
   `--audio-en-todos` pone `"sin_audio": false` en TODOS los shows de anunciar (audio reproducible, sección 26; no se
   repite en el grupo fuente). OJO: pasos viejos ponen `sin_audio: True` con setdefault solo a shows nuevos.
36. Examen con calificación al instante, sin depender de Google (4/12/2026; el usuario llevaba 5 semanas pidiéndolo): el
   proyecto de Apps Script del usuario sigue creando Forms con «publicar calificación: más tarde» (FB_PUBLIC_LOAD_DATA_[1][10][3]
   = None). Ahora el piloto (`pagina_examen`) arma una página PROPIA desde `tools/otzar/examen_pagina.html` + el JSON de la
   semana y la sube a rabmeireliyahu/tawil `examen/<viernes>.html` (GitHub Pages): califica al instante, marca cuáles tuvo
   mal, la correcta y la explicación; además manda las respuestas al Form de esa semana (formResponse, entry ids leídos del
   Form público) para que la hoja de resultados del usuario se siga llenando. Ese link va en la vista previa del viernes y en
   el mensaje del sábado; si algo falla, va el del Form. `examen_ahora.py` (orden `script`) la arma en el momento.
   (4/12, tarde) El usuario: no le gusta el link "rabmeireliyahu.github.io" y hay gente que no puede abrir github.io (filtros).
   La página propia queda APAGADA por omisión (`"examen_pagina": true` en jabura\piloto.json la prende): vuelve a ir el link
   del Google Form, que abre en todos. Lo de fondo es que el Form salga con «publicar calificación: inmediatamente»: hace falta
   que el proyecto de Apps Script sea el CARGADOR en la cuenta rabmeireliyahu (dueña de PLANTILLA), sección 27.
   (4/12, noche) El usuario: "que solo me llegue a mí un mensaje el viernes para confirmar que quedó y que ya lo hayas
   probado". La vista previa del viernes (`examen_revisar`) revisa el Form publicado (`calificacion_inmediata`:
   FB_PUBLIC_LOAD_DATA_[1][10][3] == 2) y dice "✅ Probado…" o "⚠️ salió con «más tarde»". El sábado ya no se pide
   `?enviado=1` (sin correo). Para dejarlo listo para siempre: instrucciones para una sesión de Claude con Chrome
   (instala el CARGADOR en rabmeireliyahu, borra proyectos/disparadores viejos, implementa y prueba).
   (4/12, noche) RESUELTO: una sesión de Claude con Chrome instaló en rabmeireliyahu el script COMPLETO (no el cargador: no
   quiso correr código bajado de GitHub con permisos de Drive/correo), con `form.setPublished(true)` (la copia de la plantilla
   salía sin publicar). URL /exec nueva: AKfycbyS-Lvk6ikScGVehuzNuQTVdnh-91gejqqTKoBEw4Ef9jgThlf1XaGvutj3kxTkW2sJoA (puesta en
   piloto.json `examen_url`). El Form de la semana 63-68 (forms.gle/5FJkG1Ru3HnZtK546) ya sale con calificación inmediata
   ([1][10][3] = 2). OJO: si se cambia el CÓDIGO de apps_script_examen.gs hay que volver a pegarlo en ese proyecto y hacer
   "Nueva versión"; las preguntas (JSON) sí salen solas del repo. En la otra cuenta del usuario quedan 4 activadores
   crearExamenTawil y 1 cerrarExamen viejos (los correos de más): hay que borrarlos.
37. Títulos de David Cohen automáticos (6/12/2026): la tarea vieja (sesión de Títulos Tawil, trig_01GiAB9Zgi5vBTyjVkixknJs)
   no tituló el #2 en 5 días; quedó APAGADA. La nueva "Títulos David Cohen (automático)" (trig_015MNgGYYkEeahMiTnyJYPH5,
   domingo a viernes 12:21 CDMX) despierta a la sesión principal: lee el feed de github.io, transcribe los "Joshen N" sin
   título, escribe `temas/davidcohen.json`, pide `mantenimiento --completo` a la HP (otzar-estado) para que el robot lo
   anuncie ya, y le avisa al usuario en una línea. #2 = "¿De quién es la ganancia?" (el aceite de Janucá a 500).
38. Audio en el grupo fuente (6/12/2026; el #2 de David Cohen salió sin audio en SU grupo): `gruposConAudio` no manda el
   audio al grupo fuente (ahí ya está cuando llega por WhatsApp), pero los de David Cohen llegan por correo. Parche del robot
   "AUDIO EN FUENTE (dic/2026)": con `"audio_en_fuente": true` en anunciar.<show> el audio va también al grupo fuente, y lo que
   el robot manda ahí (fromMe) no se vuelve a tomar como shiur. Paso [68] (`--audio-en-fuente=show`; davidcohen siempre).
