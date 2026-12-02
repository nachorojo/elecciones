# Web electoral del 29N (Onda Cero)

- Qué es, en una frase: la web interna con la que la redacción siguió las generales del 29 de noviembre de 2026 (resultados 1996–2026, simulador, proyección, gráficos para OBS, piezas para redes y módulos incrustados en ondacero.es), hecha con Claude.
- Página a abrir: `index.html` (el menú superior lleva a todas las demás; todas las rutas son relativas)
- Publicada en: interna (`elecciones2030.netlify.app`, con llave). Los módulos de `embed/` sí están publicados en artículos de ondacero.es (ver «Material externo»).
- Selector que indica que ya ha cargado: depende de la página; va en cada bloque.
- Elementos a ocultar: `.insignia` (rótulo «Uso interno · no publicar» de la cabecera), si no se quiere en pantalla. No hay barras de prueba ni textos de relleno.
- Dependencias de red que quedan: **solo en `embed/mapa.html`**: las calles de fondo (teselas del IGN, `www.ign.es`) y el buscador de direcciones (CartoCiudad, `www.cartociudad.es`). Sin red el mapa funciona igual, con municipios y secciones de color sobre fondo liso, y el buscador solo encuentra municipios. Todo lo demás funciona sin red. No hay fuentes externas.
- Funciona en: los dos. Las páginas internas (`index.html`, `proyeccion.html`, `directo/galeria.html`, `directo/redes.html`, `embeds.html`) están pensadas para portátil; los módulos de `embed/` son los que se ven bien en móvil (375 px).
- Tema de color: las páginas que usan `estilo.css` (`index.html`, la galería de OBS, `embeds.html`) siguen el tema del sistema (`prefers-color-scheme`). Para que salgan siempre igual, fijar el tema al abrir el navegador (en oscuro es como salen en las capturas de referencia; en claro también funcionan).
- Datos: recuento provisional real del 29N (último envío de Interior, 99,99 % escrutado, 03:12). Estado inicial fijo: no depende de la fecha ni de `localStorage`. Las páginas vuelven a leer sus datos cada 15–120 s, pero leen siempre el mismo fichero: no cambia nada.

## Desplegables: no son pulsables, hay una función

Casi todos los controles de las páginas internas son `<select>` nativos. En todas las páginas existe:

```js
VIDEO.elegir("#eleccion", "2019b")   // por value o por texto visible; devuelve true si lo ha encontrado
VIDEO.opciones("#eleccion")          // lista [value, texto]
```

Cambia el valor y avisa a la página, como si se eligiera a mano. El desplegable no se ve abierto: se ve cambiar el texto del control y toda la página.

## Secuencia pedida por Nacho (vídeo de fondo, sin límite de duración)

Es un vídeo de fondo: dura lo que haga falta y se corta cuando el presentador pasa página. Conviene que pueda volver a empezar sin salto (termina donde empieza, o en un plano quieto). Orden pedido, con el bloque de esta ficha que lo detalla:

1. `index.html`: tres elecciones seguidas con `VIDEO.elegir("#eleccion", …)` → bloque 3.
2. Menú «Simulador de escaños» (mover un deslizador) y después menú «Proyección de la noche» → bloques 4 y 8.
3. Menú «Gráficos de directo (OBS)», un poco de scroll, un gráfico a pantalla completa → bloque 5. Después, grabación del directo de YouTube (material externo).
4. Menú «Piezas para redes», pasar varias piezas → bloque 6. Después, grabación del post de Instagram pasando las fotos (material externo).
5. Menú «Módulos para incrustar», scroll hasta el mapa (`#oc29n-mapa`); los gestos del mapa (Madrid y la calle Fuerteventura) se hacen en `embed/mapa.html` → bloques 7 y 1.
6. Los tres artículos de ondacero.es en móvil, a pantalla completa (material externo). En el móvil de la composición pueden ir mientras tanto `embed/mayorias.html` y `embed/mapa.html` (bloques 2 y 1).

Duración orientativa a ritmo legible: 8–10 s por paso de los cinco primeros, más las grabaciones externas.

## Qué enseñar (por orden de interés)

### 1. Mapa de resultados por municipio y por calle — `embed/mapa.html` (portátil y móvil) · NECESITA RED

Es lo más vistoso y lo que está publicado en ondacero.es. Cargado: `#cargando` deja de verse (queda `hidden`).

1. Plano inicial: España entera, cada municipio del color del partido más votado.
2. Escribir en el buscador: aparecen sugerencias al instante.
   - Elemento: `#q`
   - Texto: «Madrid»
3. Clic en la primera sugerencia: el mapa encuadra Madrid, el municipio se parte en secciones censales y sale la ficha con el resultado.
   - Elemento: `#sug li:not(.rotulo)` (el primero, «Madrid Madrid»)
   - Esperar unos 3 s: baja los datos de secciones y las calles del IGN.
4. Borrar y escribir una dirección: tras medio segundo aparece el grupo «Direcciones».
   - Elemento: `#q`
   - Texto: «calle fuerteventura, san sebastian de los reyes»
5. Clic en la dirección: salta a nivel de calle, con un punto en la dirección y la ficha de su sección censal (distrito, sección, mesas, votos).
   - Elemento: `#sug li:not(.rotulo)` (el único: «Calle Fuerteventura San Sebastián de los Reyes (Madrid)»)
   - Esperar 3–4 s a que carguen las calles.
6. (Opcional) Cerrar la ficha: `#cerrar`. Volver a España: botón «Península» (`#atajos button[data-v="pen"]`).

El salto al municipio usa la animación de Leaflet cuando el destino está cerca y un salto seco cuando está lejos; el salto a la calle es siempre seco. Si la animación sale a tirones en la captura, avisar y se quita. Mover el mapa con el ratón o pellizcar no hace falta para nada de lo anterior.
En móvil la ficha sale abajo y ocupa media pantalla. Solo hay datos por sección de la provincia de Madrid en esta copia; fuera de Madrid el mapa se queda en municipios.

### 2. Suma tu mayoría — `embed/mayorias.html` (ideal en móvil)

Cargado: `#partidos button`.

1. Plano inicial: marcador «0 de 350», botones de partidos con sus escaños.
2. Clic en «PP» (`#partidos button`, el que dice «PP»): la barra crece en azul, marcador 134, «Faltan 42 para la mayoría absoluta».
3. Clic en «Vox»: marcador 186, la barra cruza la raya de 176 y la frase pasa a verde: «Mayoría absoluta: 10 más de los necesarios».
4. (Para alargar) «Borrar la selección» (`#borrar`) y sumar PSOE, Frente Amplio, ERC, EH Bildu…: no llega a 176.

### 3. Resultados históricos — `index.html` (portátil)

Cargado: `#partidos > *`.

1. Plano inicial: 29 de noviembre de 2026, mapa de provincias y hemiciclo (fuera 2026, dentro 2023).
2. Tres elecciones seguidas: cambian mapa, hemiciclo y cifras.
   - `VIDEO.elegir("#eleccion", "2023")`, `"2019b"`, `"2008"` (valores: 1996, 2000, 2004, 2008, 2011, 2015, 2016, 2019a, 2019b, 2023, 2026)
3. Clic en una provincia del mapa: el panel derecho pasa a esa provincia. Volver: `#volver`.
   - Elemento: `#mapa path` (las provincias no llevan id estable: usar la posición, o saltarse este gesto)
4. Scroll hacia abajo: lista de partidos e historia de ganadores (`#historia`).

### 4. Simulador de escaños — `index.html?simulador` (portátil)

Se llega con clic en el menú: `nav.menu a` que dice «Simulador de escaños». Cargado: `#sim-controles input`.

1. Arrastrar el deslizador del PP: el reparto de escaños de la derecha y el mapa de abajo se recalculan al momento.
   - Elemento: el `input[type="range"]` de la fila del PP (el primero de `#sim-controles`; el segundo es PSOE, el tercero Vox, el cuarto Frente Amplio). Alternativa: escribir en `#sim-PP`, `#sim-PSOE`, `#sim-VOX`.
   - Valor: PP de 33,3 a 36; después PSOE de 31,7 a 28.
2. «Volver al voto de 2023»: `#sim-reiniciar`.

Punto de partida: el voto de julio de 2023 (no el resultado del 29N). Es una calculadora, no un pronóstico: lo dice la propia página.

### 5. Gráficos de directo para OBS — `directo/galeria.html` (portátil)

Menú: «Gráficos de directo (OBS)». Cargado: `.mini iframe` (dar 2 s a las miniaturas).

1. Plano inicial: galería de miniaturas vivas (hemiciclo, participación, faldón, ticker, columna, provincia), cada una con su dirección para OBS.
2. `VIDEO.elegir("#fondo", "blanco")`: todas las miniaturas pasan a módulos claros (así salió en YouTube).
3. Un poco de scroll hasta la segunda fila (`.mini` cuarto).
4. Gráfico a pantalla completa: abrir `directo/index.html?vista=arco&fondo=blanco` (el clic en la miniatura abre pestaña nueva: mejor navegar a la dirección). Hemiciclo 2026 fuera / 2023 dentro y tabla de partidos. Está pensado para 1920 × 1080; a 1440 × 854 se corta por la derecha: capturar esta vista a 1920 × 1080 y reducir.
   - Otras vistas: `?vista=participacion`, `?vista=provincia&provincia=28`, `?vista=faldon`, `?vista=columna`, `?vista=ticker` (añadir `&fondo=oscuro` o `&fondo=solido&tema=claro` para que el lienzo no sea transparente).

### 6. Piezas para redes — `directo/redes.html` (portátil)

Menú: «Piezas para redes». Cargado: `#lienzo` (dar 1 s).

1. Plano inicial: publicación 1080 × 1350 con el resultado nacional, logos del 29N y de Onda Cero.
2. Pasar piezas: `VIDEO.elegir("#tema", "mapa")`, `"pactometro"`, `"participacion"`, `"provincia"`, `"municipio"`.
3. Cambiar de formato: `VIDEO.elegir("#formato", "historia")` (1080 × 1920).

### 7. Módulos para incrustar — `embeds.html` (portátil)

Menú: «Módulos para incrustar». Cargado: `#oc29n-proyeccion`.

1. Scroll por los cinco módulos con su vista previa viva: `#oc29n-proyeccion`, `#oc29n-disputados`, `#oc29n-mayorias`, `#oc29n-mapa`, `#oc29n-mapa-municipios`.
2. Clic en «Ver los códigos» (`details summary`, uno por módulo): se despliega el código que se pegó en el CMS.
3. Los gestos dentro del mapa hay que hacerlos en `embed/mapa.html` (bloque 1): aquí va dentro de un marco.

### 8. Proyección de la noche — `proyeccion.html` (portátil)

Menú: «Proyección de la noche». Cargado: `table tbody tr`.

Con el recuento final (100 %) la proyección coincide con el recuento y la tabla no dice nada. Para ver la proyección trabajando hay dos opciones: `proyeccion.html?datos=ejemplo` (56,8 % escrutado, recuento frente a proyección con diferencias) **lleva el rótulo «DATOS DE PRUEBA»** porque es una noche ficticia; o usar la versión pública `embed/proyeccion.html`. No hay en esta copia un envío real a media noche.

## Zooms

- `#ficha` en `embed/mapa.html` tras buscar la calle — se lee «San Sebastián de los Reyes · Distrito 01, sección 042 · 3 mesas» y los votos de esa sección: el detalle llega hasta la calle.
- `.marcador` y `#pista` en `embed/mayorias.html` — el contador y la barra cruzando la raya de 176.
- `#hemiciclo` en `index.html` — dos arcos: la elección elegida fuera y la anterior dentro.
- `#sim-controles` en el simulador — los deslizadores mientras se mueven.
- Primera miniatura de `directo/galeria.html` (`.mini`) — el gráfico vivo con su dirección para OBS debajo.
- `#lienzo` en `directo/redes.html` — la pieza lista para descargar.

## Textos para cajas

- Sobre `embed/mapa.html`: «Resultados calle a calle»
- Sobre `embed/mayorias.html`: «¿Quién suma 176?»
- Sobre `index.html`: «Diez elecciones, 8.000 municipios»
- Sobre el simulador: «Mueve el voto, cambia el Congreso»
- Sobre la galería de OBS: «Gráficos en directo para YouTube»
- Sobre piezas para redes: «De los datos a Instagram»

## Cifras documentadas

- 10 elecciones generales (1996–2023) más el 29N — desplegable `#eleccion` de `index.html`.
- 8.136 municipios con resultados históricos — `pipeline/export_municipios.py` (`web/data/mun/`).
- 36.669 secciones censales en el mapa del 29N — cartografía del INE de 2026, commit «Cartografía de secciones censales de 2026».
- 520 repartos de escaños oficiales (52 circunscripciones × 10 elecciones) reproducidos sin ninguna diferencia por el motor d'Hondt — `python -m pipeline.escanos`.
- Resultado del 29N que se ve en pantalla (recuento provisional, 99,99 %): PP 134, PSOE 116, Vox 52, ERC 11, Frente Amplio 10; participación 79,52 % — `web/data/vivo_29n.json`.
- 131 envíos de Interior capturados en el simulacro del 18 de noviembre, uno cada 3 minutos aprox. — `CLAUDE.md`, «Simulacro de Interior».
- Sin cifras de tiempo ahorrado ni de audiencia: no están medidas en este proyecto.

## Qué NO enseñar

- `pantallas.html` y `curiosidades.html` (también en el menú): son tablas de trabajo, sin interés visual.
- `?datos=simulacro`, `?simulacro`, `?demo` y `?datos=ejemplo`: datos ficticios (simulacro de Interior o noche inventada). Si se usa alguno, que se vea su rótulo.
- `directo/sondeo.html`: lee un sondeo de un tercero; no enseñarlo sin comprobar qué fichero carga.
- Pie de `index.html`: lleva nombres propios (créditos del TFM y del desarrollo). No bajar hasta el final de esa página, o recortar.
- Vista «Secciones» de `index.html` fuera de Madrid: esta copia solo lleva las secciones de la provincia 28; en otra provincia da error de carga.
- El simulador parte de 2023 y la proyección es un cálculo propio: no rotularlos como resultado ni como pronóstico.

## Material externo (no está en esta carpeta: grabación de pantalla)

- YouTube: el directo de Onda Cero con el gráfico incrustado.
- Instagram: `https://www.instagram.com/p/DgXTGplDUi8/`, pasando las fotos.
- ondacero.es en móvil, los tres artículos con los módulos:
  - `https://www.ondacero.es/elecciones/generales/como-votado-ciudad-pueblo-resultados-elecciones-generales-29n-municipio-municipio_202611306b0d4aa3c0d5c85b96cb09f8.html`
  - `https://www.ondacero.es/elecciones/generales/escanos-aire-elecciones-generales-donde-juega-resultado-final-29n_202611296b0c929cf6da642efefe0f86.html`
  - `https://www.ondacero.es/elecciones/generales/proyeccion-resultados-29n-quien-ganara-elecciones-segun-recuento-actual_202611296b0c8f5c50b7057c6d199a80.html`

## Cómo se ha generado y probado

`python herramientas/empaquetar_video.py CARPETA` en la repo `nachorojo/elecciones`. Probado con Chromium sin ventana abriendo los ficheros desde disco (`file://`), a 1440 × 854 y 375 × 763: todas las páginas cargan y los gestos de los bloques 1 a 7 funcionan. No se ha probado con Edge ni con el capturador del vídeo.
