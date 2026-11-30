# Traspaso del proyecto — Atlas Electoral (elecciones generales, 29N)

Escrito el 2026-10-23 para retomar el trabajo desde otro PC **solo con GitHub** y sin acceso a la conversación
original. Léelo entero antes de tocar nada; después lee `CLAUDE.md` (hallazgos y decisiones, más largo).

## 00. PROYECTO DURMIENTE: cómo reutilizarlo en otras elecciones (escrito el 2026-11-30)
El 29N se hizo entero con esto (ver cabecera de `CLAUDE.md`). Queda parado, sin procesos en marcha. Lo de abajo es lo que
hay que saber para despertarlo en unas generales, europeas, municipales o autonómicas. Los apartados 0, 0a y 0b son el
detalle de la jornada del 29N y sirven de plantilla.

### Qué quedó hecho el 29 y el 30 de noviembre (no está en el cuerpo de CLAUDE.md)
- **Noche electoral real:** `captura_29n --publicar --cada-previa 10` desde las 17:44; recuento desde las 21:05 (Interior no dio
  nada entre las 20:00 y las 21:00); 99,99 % a las 03:12. De madrugada, `--cada 30` para no gastar despliegues. El `git push`
  falló tres veces por la red de la casa («Empty reply from server») y se recuperó solo en el envío siguiente.
- **Hecho sobre la marcha:** dos decimales en participación; `directo/sondeo.html` (sondeos para OBS, pantalla y faldón
  comparativo; los datos se escriben a mano en `web/data/sondeo_29n.json`); embed «Suma tu mayoría»; la pieza de bloques se
  llama «¿Quién suma 176?» (**«Pactómetro» es marca registrada de laSexta: no usarla**).
- **Después del recuento:** `--mesas` (ficheros por mesa de las 52 provincias); `pipeline.municipios_csv` (CSV por municipio
  para Redacción); `pipeline.export_municipios_29n` (el 29N en la vista municipal de la web); `pipeline.curiosidades_29n`
  (53 temas; corregidas tres reglas tras revisar los resultados); `pipeline.export_secciones_29n` (resultados por sección
  desde las mesas: cuadra al voto con el total nacional y coincide con el mapa de El País en la sección comprobada).
- **Embed público `embed/mapa.html`:** municipios y, al acercarse, secciones censales sobre el mapa de calles del IGN, con
  buscador de municipios y de direcciones (CartoCiudad). `?nivel=municipios` es la versión ligera. Datos compactos en
  `web/embed/datos/` (`pipeline.export_embed_mapa`; la cartografía de secciones se baja del INE **desde la nube** con
  `export_mapa.descargar_secciones(2026, …)` y `export_embed_mapa --secciones CARPETA`; necesita `shapely`).
- **Piezas para redes:** tema «Un municipio» con selector por nombre.
- **Puerta de las páginas internas** (`web/puerta.js`): sin la llave en la dirección (`?llave=…`, una vez por navegador)
  redirigen a ondacero.es. Es discreción, no seguridad. La llave no está en la repo (solo su huella); la tiene Nacho.
- **Voto exterior:** no llega por la API en vivo. Con el recuento provisional, solo Asturias estaba en el aire (al Frente
  Amplio le faltaban 121 votos para quitar un escaño al PSOE). El lector deja los campos del CERA a cero
  (`escrutinio_29n.py`): si un día la API los trae, hay que leerlos.

### Qué se reutiliza tal cual y qué hay que rehacer en cada convocatoria
| Pieza | Otras generales | Europeas / municipales (Interior) | Autonómicas |
|---|---|---|---|
| Captura y lector de la API de medios (`captura_29n`, `escrutinio_29n`) | Sí, si Interior mantiene el formato: comprobar con su manual y en sus simulacros | El formato es de la misma familia, pero cambia el tipo de elección (el «2» de las rutas) y el registro: revisar campos | **No**: las organiza cada comunidad, con otro proveedor y otro formato. Hay que escribir un lector nuevo que produzca el mismo `vivo_*.json` |
| Web, gráficos de OBS, redes, embeds (leen `vivo_29n.json`) | Sí | Sí, sin hemiciclo de 350 ni provincias en europeas (circunscripción única) | Sí, cambiando número de escaños, mayoría y circunscripciones |
| Motor de escaños (`escanos.py`, D'Hondt con barrera) | Sí | Europeas: sin barrera, circunscripción única. Municipales: 5 % por municipio | Sí, con la barrera y las circunscripciones de cada estatuto (3 % o 5 %, por provincia, isla o comunidad) |
| Proyección de la noche (`noche.py`, `proyeccion_29n.py`) | Sí; la base pasa a ser el 29N por municipio | Solo con una base por municipio de una elección comparable | Igual: base = las autonómicas anteriores por municipio |
| Mapa incrustable y secciones | Sí; la cartografía de secciones es por año | Sí | Sí, limitado a la comunidad |
| Clasificación de candidaturas en espacios (`AGRUPACION`, `convocatoria_29n.py`, colores) | **Rehacer**: sale del BOE y de los códigos de la API de esa convocatoria | Rehacer | Rehacer (partidos y coaliciones propios) |
| Constantes de 2023 en las páginas (`E2023`, `E2023_PROV`, avances de participación) | **Rehacer** con el 29N como elección anterior | Rehacer | Rehacer |

Los nombres de fichero y de módulo llevan «29n» incrustado. Para otra convocatoria lo razonable es copiar y renombrar
(`vivo_XX.json`, `captura_XX`), no parametrizar a toda prisa la víspera.

### Lista para despertarlo (unas seis semanas antes)
1. Leer este apartado, la cabecera de `CLAUDE.md` y `DOMINGO_29N.md`.
2. Pedir a quien organice la elección las credenciales y el manual de la API de medios, y las fechas de sus simulacros.
   Todo lo que funcionó el 29N se había probado antes en dos simulacros (18-N y 25-N): **no saltárselos**.
3. Candidaturas proclamadas (BOE o boletín autonómico) → clasificación en espacios → validarla con Redacción.
4. Rehacer las constantes de la elección anterior y la base de la proyección.
5. Netlify: mirar el saldo de créditos (cada `git push` son unos 15) y decidir la cadencia de subidas.
6. La víspera y la jornada: apartados 0 y 0b de este documento.
7. Al terminar: `--mesas`, CSV por municipio, exportadores de municipio y sección, curiosidades (revisar los temas raros
   antes de dárselos a Redacción: ver la nota de CLAUDE.md sobre Gáldar, Gallués y «vota como España»).

### Lecciones del 29N que no hay que volver a aprender
- La captura solo escribe cuando hay envío nuevo: el silencio no es un fallo. Interior manda avances que se corrigen varias
  veces y deja huecos de 40 minutos.
- Nunca empujar a la rama que publica el PC mientras la captura corre: se trabaja en otra rama y el PC hace
  `git pull --no-edit origin <rama>`; el cambio sube con el siguiente envío.
- En PowerShell un clic dentro de la ventana la congela («Seleccionar» en el título): Intro la libera.
- El atributo `hidden` no oculta un elemento con `display:flex` en su CSS: hace falta `[hidden]{display:none!important}`
  (pasó dos veces).
- El recuento provisional puede traer mesas mal grabadas (Gallués): los temas «curiosos» de municipios muy pequeños se
  comprueban antes de publicarlos.
- La proyección acertó el orden y la mayoría desde el 10 % escrutado (PP 135/134 al final; sobrestimó al PSOE en 4-5 y
  subestimó a Vox en 3). **Pendiente** medirla envío a envío con lo grabado en `datos/29n_envios`
  (`captura_29n --repetir CARPETA`, `analisis_prueba`).

### Costes mientras duerme
- **Nada corre**: ni captura, ni tareas programadas, ni peticiones a Interior. GitHub, INE, IGN y CartoCiudad son gratuitos.
- **Netlify es lo único que puede gastar**, y solo por visitas: 20 créditos por GB servido y 2 por cada 10.000 peticiones
  (cifras de noviembre de 2026; comprobar en el panel). No hay despliegues si no se hace `git push`.
  - Los módulos pequeños (proyección, escaños en el aire, suma tu mayoría) gastan poco y ya no se refrescan con el recuento cerrado.
  - **El mapa es el que pesa**: alrededor de 1 MB por visita, es decir, unos 20 créditos por cada 1.000 visitas.
    Mientras siga incrustado en artículos con tráfico, consume de la bolsa de 5.000 créditos que comparten todos los
    proyectos de la cuenta. Para coste cero de verdad hay que retirar los iframes de los artículos (o sustituirlos por una imagen).
- La cuota del plan Pro de Netlify es de la cuenta, no de este proyecto.

## 0b. Domingo 29N: horario (escrito el 2026-11-27)
Un solo PC capturando, el del trabajo (el probado el 18-N y el 25-N). Los pasos numerados son los del apartado 0.
**Guía paso a paso para delegar la jornada (sin conocer el proyecto): [DOMINGO_29N.md](DOMINGO_29N.md).**
Horas de Interior según el manual: avances a las 14:00 y a las 18:00, escrutinio desde las 20:00, publicación de resultados a las 21:00.
**No sabemos** a qué hora empieza Interior a servir la constitución de mesas ni si la API da recuento entre las 20:00 y las 21:00.

| Hora | Interior | Nacho |
|---|---|---|
| Viernes 27 o sábado 28 | — | Víspera en el PC del trabajo: pasos 1–5 (`git pull`, tests, página vacía, quitar la suspensión). Mirar el saldo de Netlify. |
| 9:00 | Abren los colegios | — |
| 13:00 | — | En el trabajo. Pasos 6–8 (variables, `curl` → 200, `git push --dry-run`). |
| 13:45 | — | Paso 9: `python -m pipeline.captura_29n --publicar --cada-previa 10` (SIN `--simulacro`). |
| 14:00 | Primer avance de participación | Comprobar `directo/?vista=participacion` y la pieza de redes de participación. |
| 18:00 | Segundo avance | Lo mismo. Última ocasión cómoda para arreglar algo antes del recuento. |
| 19:30 | — | Revisar ventana, galería de OBS y `redes.html`; saldo de Netlify. |
| 20:00 | Cierre de colegios (península); empieza el escrutinio | Mirar si llega recuento (quizá no hasta las 21:00). |
| 21:00 | Cierre en Canarias; publicación de resultados | Recuento en la web, gráficos y redes con cada envío (~3 min). Hasta que estén los 350 escaños asignados no hay comparación con 2023 ni conclusiones en el pactómetro. |
| 21:00–00:30 | Envíos continuos; el Senado va detrás | Vigilar la ventana («no se pudo publicar», 401/403). Descargar los PNG de redes cuando se necesiten. |
| Recuento parado cerca del 100 % | Fin del recuento provisional | Ctrl+C y `python -m pipeline.captura_29n --mesas` (si aún no existen los ficheros, repetir más tarde o el lunes). |

Si se llega más tarde: lanzando a las 17:30 se pierde solo enseñar el avance de las 14:00 entre las 14:00 y las 18:00 (el envío de las
18:00 trae los dos avances). No lanzar más tarde de las 17:30: quedaría sin margen para un 401, un fallo de `git push` o de Netlify.
Arrancar en casa y seguir en el trabajo solo si el PC de casa pasa el sábado los pasos 1–3 y 6–8 con un clon propio FUERA de OneDrive;
parar en casa con Ctrl+C, esperar al último «publicado», y en el trabajo hacer `git pull` antes del paso 9. Nunca dos capturas a la vez.

## 0a. Prueba de medios del miércoles 25 de noviembre (escrita el 2026-11-24)
Horario de Interior: 15:00 constitución, 15:30 primer avance, 16:00 segundo avance, 16:30 escrutinio del Congreso,
17:30 escrutinio del Senado. Es el ensayo general del domingo: mismos pasos que en el apartado 0, con `--simulacro`.

1. Antes de las 14:45, en PowerShell dentro de `repo`: `git pull origin claude/peaceful-dijkstra-9hbim8` (trae los cambios del 24-N),
   `pip install -r requirements.txt` y `python -m pytest tests/test_captura_29n.py tests/test_escrutinio_29n.py -q` → `25 passed`.
2. Pasos 6, 7 y 8 del apartado 0 (variables con comillas simples, `curl` → `200`, `git push --dry-run`).
3. A las 14:50: `python -m pipeline.captura_29n --simulacro --publicar`
4. Qué mirar (es la primera vez que se ve en vivo): de 15:00 a 16:30 la página y `directo/?vista=participacion` deben enseñar mesas
   constituidas y los dos avances (rotulados 14:00 y 18:00 aunque en la prueba lleguen a las 15:30 y 16:00); desde las 16:30, el recuento.
   Desde las 17:30 debe salir una línea «Senado, envío N: guardado…» (solo se guarda el fichero; la web no pinta el Senado).
5. Al acabar (recuento parado cerca del 100 %): Ctrl+C y, en la misma ventana, `python -m pipeline.captura_29n --mesas`.
   Baja los ficheros por mesa (novedad del manual final) a `datos\29n_envios\mesas_<fecha>\`. Si aún no existen, lo dice y no insiste;
   probar otra vez un rato después. Copiar aquí lo que imprima.
6. Dejar la página vacía: `python -m pipeline.escrutinio_29n --vacio`, `git add web/data`, `git commit -m "29N: página vacía"`, `git push`.
   (Si se olvida, la captura del domingo la vacía sola al arrancar sin `--simulacro`.)
7. Guardar `datos\29n_envios\registro.csv` y la salida de la ventana: con eso se revisa la prueba.

**Lo que se revisa desde la nube mientras corre la prueba** (no hace falta nada más en el PC; cada envío es un commit):
- Gráficos en cada fase: `git fetch origin claude/blissful-dirac-j8h7p9`, `git show FETCH_HEAD:web/data/vivo_29n.json > envio.json` y
  `node herramientas/capturas_directo.js envio.json CARPETA`.
- Piezas para redes: `directo/redes.html` (menú «Piezas para redes»).
- Recuento frente a proyección: `python -m pipeline.analisis_prueba FETCH_HEAD --desde 2026-11-25`.

Si sale «Interior rechaza la petición (401/403)»: la captura espacia los intentos sola (5, 10, 15 min). Con 401, revisar la clave;
con 403, escribir a soporte con IP pública, hora, URL y código (manual, apartado 4). El límite es de 3.000 peticiones por IP pública
cada cinco minutos **sumando todo lo que salga por esa IP**: si otros equipos de la casa descargan desde la misma red, cuentan juntos.
La captura hace unas 55 por envío.

## 0. Día 29 de noviembre: lista de comprobación (escrita el 2026-11-19)
Estado: todo lo necesario para la jornada está hecho y probado contra el servicio real de Interior (simulacro del 18-N y
pasada de comprobación del 19-N). Detalle en `CLAUDE.md`, secciones fechadas del 15 al 19 de noviembre.

**Qué hace falta ese día:** un PC con la repo, Python y `git push` sin contraseña, encendido y sin suspensión de las 14:00
hasta pasada la medianoche, y alguien que mire la ventana de vez en cuando. Un solo PC capturando: dos a la vez chocan al publicar.

### La víspera (sábado 28)
1. En PowerShell, dentro de la carpeta `repo` (no en la de arriba):
   `git pull`
2. `pip install -r requirements.txt`
3. `python -m pytest tests/test_captura_29n.py tests/test_escrutinio_29n.py -q` → debe acabar en `25 passed`.
4. Comprobar que la página del 29N está vacía (0 % escrutado, sin rótulo de simulacro). Si no lo está:
   `python -m pipeline.escrutinio_29n --vacio`, y después `git add web/data/vivo_29n.json`, `git commit -m "29N: página vacía"`, `git push`.
5. Quitar la suspensión automática del PC para el domingo.

### El domingo 29, a media mañana (antes de las 13:30)
6. Abrir PowerShell en `repo` y poner las tres variables, **con comillas simples** y con los datos del correo de Interior:
   `$env:ELECCIONES_API_URL='https://prensa.29neleccionesgenerales.es'`
   `$env:ELECCIONES_API_USER='...'`
   `$env:ELECCIONES_API_PASS='...'`
   Viven solo en esa ventana: todo lo demás hay que lanzarlo en ella. No escribirlas en ningún fichero.
7. Comprobar la identificación (copiar tal cual, sin sustituir nada; debe imprimir `200`):
   `curl.exe -s -o NUL -w "%{http_code}" -u "$($env:ELECCIONES_API_USER):$($env:ELECCIONES_API_PASS)" "$env:ELECCIONES_API_URL/descargas/csv/data/getEnvio/2"`
   Si sale `401`: reescribir usuario y clave (longitudes con `echo ($env:ELECCIONES_API_USER.Length) ($env:ELECCIONES_API_PASS.Length)`)
   y probar la misma clave en el navegador. Si tampoco entra ahí, llamar a Interior.
8. `git push --dry-run` → no debe pedir usuario ni contraseña.

### A las 13:45: lanzar la captura (SIN `--simulacro`)
9. `python -m pipeline.captura_29n --publicar --cada-previa 10`
   (`--cada-previa 10`: hasta las 20:00 sube a la web como mucho cada diez minutos, para no gastar despliegues de Netlify;
   con recuento, sube cada envío)
   Escribe una línea por cada envío nuevo. Hasta las 20:00 la página muestra mesas constituidas y los avances de participación
   (14:00 y 18:00); desde las 20:00, el escrutinio. La proyección sale en esa línea y se guarda en la carpeta de cada envío: no se publica.
10. No cerrar la ventana. No abrir `registro.csv` con Excel mientras esté en marcha (lo bloquea): usar el Bloc de notas o una copia.

### Si algo va mal
- **La ventana se ha cerrado o el programa se ha parado:** repetir los pasos 6 y 9. Retoma desde el envío que haya en ese momento.
- **Aparece «no se pudo publicar»:** la captura sigue guardando; la web se queda en el último envío publicado. Probar `git pull` en otra
  ventana y esperar al siguiente envío. Nadie más debe subir cambios a la rama `claude/blissful-dirac-j8h7p9` durante la jornada.
- **Aparece «el recuento retrocede»:** Interior ha mandado un envío incompleto; no se publica y se espera al siguiente. No hay que hacer nada.
- **La página no cambia aunque la captura sí escribe líneas:** mirar en el panel de Netlify si los despliegues fallan o hay un límite alcanzado.
- **El PC muere:** en otro equipo, `git clone`, pasos 1–3 y 6–9. Tenerlo preparado de antemano, pero sin lanzar la captura.

### Después
- Parar con Ctrl+C cuando el escrutinio esté cerca del 100 % y deje de cambiar. Después, en la misma ventana:
  `python -m pipeline.captura_29n --mesas` (ficheros por mesa de Interior; solo existen al terminar el recuento provisional).
- Los ficheros de Interior quedan en `datos\29n_envios\` (comprimidos, unos pocos MB por envío): con ellos se puede repetir la proyección
  envío a envío (`python -m pipeline.captura_29n --repetir CARPETA`) y, por primera vez, medirla contra un recuento real.
- El resultado de la noche no incluye el voto exterior (CERA), que se cuenta días después y puede mover algún escaño.

### Pendiente antes del 29 (no técnico)
- Jurídico: si el simulador y la proyección pueden enseñarse, y cuándo (LOREG 69.7; veda desde el 24 de noviembre). Desde el 19-N la web es de uso interno (no se publica) y todo está en el menú; ver CLAUDE.md, «Web de uso interno con menú».
- Redacción: validar la agrupación de candidaturas en espacios (`data/web/29n/candidaturas_congreso.csv` y `candidaturas_api_2026.csv`).
- Confirmar con Interior que la URL y la clave del simulacro son las del día 29.
- Si Netlify limita los despliegues: publicar como mucho uno cada cinco minutos, o pasar el fichero a un almacén externo (`web/config.js`).

## 1. Qué es el proyecto
Web para ondacero.es con datos de las elecciones generales 1996–2023 y, más adelante, simulador/predictor para el
**29 de noviembre de 2026** (29N). Tres capas:
1. **Consulta histórica** con buscador y mapa (hecha en gran parte: provincias, municipios, secciones 2019 y 2023).
2. **Simulador de escenarios** con reparto de escaños (el motor de escaños d'Hondt está hecho y validado; falta el simulador).
3. **Noche electoral** (actualización continua tras las 20:00; sin empezar; depende de un flujo de datos en vivo).

**Créditos:** la base de datos y el trabajo previo son de **Mikel Ibáñez González** (hijo de Nacho; TFM, Universidad
Autónoma de Madrid, tutor David Domínguez). Debe figurar con todos los créditos en lo que se publique. Desarrollo:
Nacho Rojo con Claude. Cartografía: INE (CC BY 4.0, hay que citarlo). Resultados: Ministerio del Interior.

## 2. Qué hay en GitHub y qué NO (importante)
Repo: `github.com/nachorojo/elecciones`, rama `claude/blissful-dirac-j8h7p9` (es la rama de trabajo; `main` no se usa).
**Sesión del 2026-11-15** (convocatoria del 29N y simulador): en la rama `claude/quirky-newton-eivw3d`, que parte de la anterior; hay que fusionarla en la de trabajo.

| En GitHub | NO está en GitHub (solo en el PC del trabajo, carpeta `Elecciones 2026\`) |
|---|---|
| Código (`pipeline/`, `web/`), tests, documentación | `datos\db_mesas.parquet` y los CSV de 1 GB (base de Mikel) |
| `web/data/**`: datos ya procesados que consume la web (≈75 MB) | `datos\infoelectoral\` (ficheros .DAT oficiales, 54 MB comprimidos) |
| `data/web/candidaturas_clasificadas_mikel.csv` (clasificación de partidos) | `datos\INE\Elecciones 2026\` (tablas del Censo Electoral) |
| | `datos\TFM\` (trabajo de Mikel completo, incluida su web `tfm_web`) |
| | Cartografía descargada del INE (se re-descarga) |

**Qué puedes hacer desde casa solo con GitHub:** editar la web (`web/*.html|js|css`), verla (`python -m http.server
--directory web` y abrir `http://127.0.0.1:8000`), desplegarla en Netlify, y tocar el código del pipeline. **Qué NO
puedes sin datos:** regenerar `web/data/` ni ejecutar la mayoría de los tests (se saltan solos si faltan los datos).
Para regenerar, recupera los datos como se explica en la sección 4.

## 3. Puesta en marcha en un PC nuevo
```bash
git clone https://github.com/nachorojo/elecciones.git repo
cd repo && git checkout claude/blissful-dirac-j8h7p9
python -m venv ~/venvs/elecciones          # FUERA de OneDrive (un .venv dentro se sincroniza con miles de ficheros)
~/venvs/elecciones/bin/pip install -r requirements.txt   # en Windows: ...\Scripts\pip.exe
python -m pytest                           # sin datos, la mayoría de tests se saltan: es normal
python -m http.server 8000 --directory web # ver la web
```
Clonar dentro de OneDrive es posible pero arriesgado (sincroniza `.git`). Si hay errores raros de git (`index.lock`),
pausa la sincronización de OneDrive. Haz push al terminar cada sesión.

## 4. Datos que faltan en un PC nuevo y cómo recuperarlos
- **Ficheros oficiales de Interior (los necesitan casi todos los exportadores):**
  `python -m pipeline.descargar_interior` → `..\datos\infoelectoral\congreso\02AAAAMM_MESA\` (10 elecciones, ~54 MB).
  Sin credenciales: las direcciones `…/estaticos/docxl/apliextr/02AAAAMM_MESA.zip` son públicas.
- **Cartografía del INE:** `pipeline/export_mapa.py` (`descargar_distritos`, `descargar_secciones`). Detalles en §6.
- **Base de Mikel (`db_mesas.parquet`, 109–130 MB):** solo hace falta para `pipeline.run` (Parquet limpio) y los tests de
  `test_problemas_conocidos.py`. **La web NO depende de ella** (usa los ficheros de Interior). Está en
  `datos\TFM\db_tfm\` y `datos\db_mesas.parquet` del PC del trabajo; no se puede subir a GitHub (límite de 100 MB por
  fichero). Variable `ELECCIONES_RAW` para cambiar su ruta.
- **Tablas del Censo Electoral del 29N:** `https://www.ine.es/oficina_censo/elecgen2026/Elecgral_2026_cc_tabN.xlsx`
  (N = 1…12; todas descargadas el 2026-10-23). Faltan por publicar: listas de votación definitivas, reclamaciones y voto
  por correo.

## 5. Mapa del repositorio
```
CLAUDE.md                    hallazgos, decisiones y avisos (LÉELO)
HANDOFF.md                   este documento
netlify.toml                 publish = "web", noindex
requirements.txt, pytest.ini
pipeline/
  config.py                  rutas y grupos de columnas (RAW, CLEAN_DIR)
  clean.py, dims.py, run.py  Parquet limpio de la base de Mikel: data/clean/ (ignorado por git)  [python -m pipeline.run]
  audit_interior.py          compara mesas.parquet con Interior mesa a mesa (573.617 idénticas)
  cera.py                    voto exterior (CERA) por provincia y candidatura → data/clean/
  escanos.py                 motor d'Hondt + backtest (520 repartos oficiales reproducidos)
  descargar_interior.py      baja los 10 zips de mesa de Interior
  export_web.py              web/data/resultados.{json,js}: España y provincias, escaños, CERA aparte
  export_municipios.py       web/data/mun/NN.json, partidos.json, indice.json: 8.136 municipios
  export_secciones.py        web/data/sec/NN.json, partidos_sec.json: secciones 2019a, 2019b, 2023
  export_mapa.py             descarga y simplifica cartografía INE → municipios.geojson y sec/g/AAAA/NN.geojson
web/                         sitio estático: index.html, estilo.css, app.js (provincias), municipios.js, secciones.js, data/
data/web/                    clasificación de candidaturas de Mikel (usada para colorear partidos)
  convocatoria_29n.py        BOE → escaños por circunscripción y candidaturas proclamadas del 29N
  captura_29n.py             bucle de captura de envíos de Interior (guarda, actualiza la web, proyecta)
  proyeccion_29n.py          base del 29N por municipio + proyección a partir del recuento municipal
  noche.py                   proyección del resultado final con recuento parcial + backtest con recuentos simulados
  escrutinio_29n.py          lee la API de descargas de Interior (noche electoral) → web/data/vivo_29n.json
  simulador.py               ajuste territorial (IPF) + d'Hondt, backtest y web/data/simulador.json
tests/                       114 tests (se saltan solos si faltan los datos; los del 29N y el simulador no)
```

## 6. Estado de la web (`web/`)
Tres vistas con el mismo selector de convocatoria:
- **Provincias:** mosaico de 52 casillas (no mapa geográfico), ficha con votos, %, escaños, CERA aparte, ganadores 1996–2023.
- **Municipios:** mapa real de 8.132 municipios (límites 2026 del INE), buscador sin tildes, ficha. Solo por HTTP.
- **Secciones (2019 abril, 2019 noviembre, 2023):** mapa por provincia cargado bajo demanda; modos "candidatura más
  votada" y "dónde cambió el ganador"; ficha con primer, segundo y tercer partido. Solo por HTTP.
Cifras: **oficiales de Interior**, % sobre votos válidos (candidaturas + blancos); participación = residentes (sin CERA).
No hay predicción en la web todavía (la insignia lo dice). El selector "colorear por participación" está **oculto**, no borrado.

**Cartografía INE** (API OGC del GeoServer `https://www.ine.es/geoserver/ogc/features/v1/collections/…`):
capas `WMS_INE_SECCIONES_G01:Secciones_AAAA` (2007–2025), `…Secciones_Censo_Poblacion_Viviendas_2001|2011` y la vigente
`…SU.VectorStatisticalUnit` (2026). Trampas aprendidas: (a) la paginación estándar `offset` se IGNORA, hay que usar
`startIndex`; (b) las secciones llevan `TIPO='SECCIONADO'` (no `SECCION`), filtrar con `CSEC<>'000'`; los distritos,
`TIPO='DISTRITO'`; (c) con desplazamientos grandes el servidor tarda 40 s por página: descargar **por provincia**
(`CUSEC LIKE 'NN%'`); (d) sin años 1996/2000/2004 a nivel de sección (solo hay 2001 censal).
Simplificación: municipios 0,003° (6 MB); secciones 0,0004° (≈36 MB por año). `shapely.coverage_simplify` conserva las
fronteras compartidas. Cada regeneración de geometrías añade ~36 MB por año a la historia de git: no la repitas sin motivo.

## 7. Decisiones tomadas (con Nacho)
- La web es **estática** (como Marcador, Cuadrante y KPIs): Netlify + datos precalculados, sin servidor ni IA en producción.
  El chatbot de Mikel (`datos\TFM\tfm_web`: Flask + Ollama) se reutiliza como diseño, pero no se despliega tal cual.
- **Cifras oficiales de Interior**, no las de la base de Mikel (que da PP 2023 = 33,33 % sobre candidaturas, con coaliciones
  asignadas al socio que encabeza las siglas y sin CERA; Interior: PP 8.160.837 votos, 33,06 % de válidos, 137 escaños).
- Predictor: escenario base de continuidad con intervalo ancho (no un pronóstico) + escenario del usuario ("el PSOE sube
  3 escaños, ¿qué pasa?"). Encuestas = entrada separada del "puro dato". Disclaimer con el error medido en el backtest.
- Hallazgo de arquitectura: en `tfm_web/motor/escenarios.py` los índices relativos por municipio no dependen del resultado
  nacional elegido (solo se multiplican y reescalan), así que el simulador puede ser **100 % estático en JavaScript**
  (precalcular `rel` por municipio una vez; d'Hondt en el navegador).
- Selector de participación fuera de la interfaz (Nacho: no lo entendía y no aportaba).
- La "calle" no existe en los datos de voto: la unidad mínima es la sección censal (las mesas se reparten por apellidos).
  Toda la web lo avisa.

## 8. Hallazgos sobre los datos (resumen; detalle en `CLAUDE.md`)
- La base de Mikel coincide con Interior en las 573.617 mesas (censo, votantes, candidaturas, avances). Su socioeconómica
  es **provincial** (comunitaria en internet y pobreza) y en 1996–2004 usa datos **posteriores** a la elección.
- `desfase_*` no tiene signo (solo |años|): en 2023 hay 1–2 años cuya dirección no se puede verificar.
- `datos_oficiales`: S = publicado por las Juntas Electorales; N = no oficial (1996–2004). `censo_cere` NO es el voto exterior:
  es el censo de extranjeros residentes (siempre 0 en Congreso). El voto exterior (CERA) no está en la base de Mikel pero sí en
  Interior (municipio 999): 203.254 votos (0,8 %) y 2,33 M de electores en 2023; se hunde en 2011 (voto rogado, sin verificar).
- Descuadre de bloques en 1996, 2000 y 2015 (fuente). Secciones con sufijo de letra en Zaragoza 1996–2004.
- Códigos de sección no comparables entre elecciones si el municipio cambia de distritos (Alcalá 8→5 en 2011).
- Municipios fusionados sin polígono: Darrical 04039, Cesuras 15026, Oza dos Ríos 15063, Cerdedo 36011, Cotobade 36012.
  **Municipio nuevo en 2026: Usansolo 48916** (segregado de Galdakao), sin historia propia.
- Defectos de la fuente de Interior (todos pequeños, documentados en tests): Toledo 2023 (municipios +175 votos sobre el
  provincial, sin explicar); censo de mesa ≠ censo municipal en 490/285 municipios en 2019 (Torres de Alcanadre 176 vs 88).
- Motor de escaños: d'Hondt con barrera del 3 % de **votos válidos** (candidaturas + blancos), inclusiva. Validado contra
  Interior; ningún sorteo en 10 elecciones (devuelve `empate=True` si lo hubiera).
- 2015: el CERA tiene ~600 candidaturas con códigos `9xxxxx` que no están en el fichero de candidaturas: sin siglas.

## 9. Pendiente (orden recomendado)
1. **Nivel de sección: HECHO** para abril 2019, noviembre 2019 y 2023 (límites INE de 2019 y 2023 en `web/data/sec/g/`). Pendiente
   solo probarlo en Netlify y, si se quiere, añadir años (las capas `Secciones_AAAA` del INE existen de 2007 a 2025; 1996–2004 no).
   Para otro año: `M.descargar_secciones(AAAA, carpeta)` y `M.construir_secciones(carpeta, AAAA)` (~30 min de descarga, sin datos locales).
2. **Simulador de escaños: HECHO a nivel provincial** (2026-11-15; `pipeline/simulador.py`, `web/simulador.js`, pestaña visible solo con
   `?simulador`). Escaños y candidaturas del 29N del BOE: hechos (`pipeline/convocatoria_29n.py`). Detalle y error medido en `CLAUDE.md`,
   sección «Convocatoria del 29N y simulador». Pendiente: validar con Redacción la agrupación de candidaturas, perfil territorial de SALF
   (Europeas 2024), decidir con Jurídico si se enseña, y enlazar escenarios por URL. Lo que sigue era el plan original (nivel municipal):
2b. **Simulador de escenarios estático** con escaños: exportar `rel` por municipio desde el modelo de Mikel
   (`datos\TFM\tfm_web\motor\escenarios.py`), reescalar al resultado nacional elegido, agregar por provincia, d'Hondt en JS.
   Hay que estimar el CERA por provincia (mantener proporción de la última elección) y tratar Usansolo.
3. **Listas del 29N: HECHO** (BOE; 534 candidaturas al Congreso, Madrid 38 y Cádiz 8 escaños).
4. Incorporar votos **posteriores a julio de 2023** (Europeas 2024, autonómicas) como señal de desplazamiento.
5. Mapear candidaturas a partidos/familias de forma única (mesas y CERA); validar con Redacción antes de publicar bloques.
6. Chatbot (reglas deterministas de Mikel portadas a JS; LLM opcional).
7. Noche electoral: ingestión en vivo (ver preguntas abiertas).
8. Más variables sociodemográficas por municipio/sección (ver §11).

## 10. Preguntas abiertas para Nacho
- ¿De dónde llegará el flujo de datos en vivo de la noche electoral y con qué granularidad? ¿Hay registros con hora del 23J 2023?
- **Jurídico:** LOREG art. 69.7 prohíbe difundir sondeos en los cinco días previos (desde el 24 de noviembre para el 29N). ¿Afecta
  a un simulador propio o alimentado con encuestas? Hasta saberlo, nada predictivo en abierto.
- URL de Netlify, dominio y si se incrusta en el CMS de ondacero.es (iframe) o es independiente. Contraseña/`noindex` actual.
- Guía de marca (tipografía y colores); hoy se usa la fuente del sistema.
- Acordar con Mikel la forma de crédito y qué se publica de su trabajo.

## 11. Fuentes
- **Interior (Infoelectoral):** https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/ — ficheros 01–10
  de ancho fijo; diseño en `FICHEROS.doc` (dentro de cada zip). Fichero 09 = mesas, 10 = votos por candidatura y mesa,
  05/06 = municipio, 07/08 = provincia/circunscripción (incluyen CERA), 03 = candidaturas.
- **INE, cartografía:** https://ine.es/dyngs/DAB/index.htm?cid=1389 y el GeoServer (arriba).
- **Censo Electoral 29N:** ver §4. tab4 = electores por municipio, tab11 = por provincia, sexo y edad.
- **Variables socioeconómicas de Mikel** (de su bitácora `datos\TFM\Prediccion-elecciones\pdf\llenarDB`): edad media
  t=3199; escolarización educ019.px; esperanza de vida t=1485; población t=2852; acceso a internet tpx=39494 (por
  comunidad); % mujeres 03002.px; inmigración 03005.px; pobreza t=9963 (por comunidad, desde 2008); paro t=3996 y t=5399;
  criminalidad t=49055; PIB `pr_cre.xlsx` (Contabilidad Regional). Todas **provinciales o autonómicas**. Lo que falta es
  renta por sección (Atlas de Distribución de Renta de los Hogares, desde 2015), Censo 2021 por sección y padrón por municipio.
- La tabla INE 56934 que bajó Nacho es **solo total nacional**: no sirve para completar la base.
- **Ley:** https://www.boe.es/buscar/act.php?id=BOE-A-1985-11672 (LOREG).

## 12. Trampas técnicas
- DuckDB 2.x: `con.execute(...).fetchone()`; las relaciones (`con.sql`) ya no tienen `fetchone`.
- Consola de Windows: los acentos salen como `�` aunque los datos estén bien (UTF-8). No es pérdida de datos.
- Ejecutar Python con `-I` ignora el directorio actual: usa `python -m pipeline.xxx` desde la raíz de la repo.
- `[hidden]` pierde frente a `display:flex`: el CSS lleva `[hidden]{display:none !important}`.
- Abrir `web/index.html` con doble clic funciona para provincias (datos en `resultados.js`), no para municipios ni secciones (fetch).
- Git avisa de LF→CRLF en Windows; es inofensivo.
- El panel del navegador de Claude muestra los ficheros locales como instantánea sin scripts: prueba siempre por HTTP.

## 13. Cómo retomar con Claude Code
Abre la carpeta de la repo y di, por ejemplo: «Lee HANDOFF.md y CLAUDE.md. Estado: revisa `git log` y dime qué quedó a medias.
Después continúa con el punto 2 de pendientes (simulador estático con escaños)». Pide siempre que haga commit y push al terminar.
