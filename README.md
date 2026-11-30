# Nogaleras de La Laguna

Mapa en blanco y negro de las nogaleras de Torreón, Gómez Palacio, Lerdo y alrededores (toda la Comarca Lagunera). Para cada una muestra:

- cuánto mide (hectáreas, m², largo y ancho),
- cuánto podría costar el m² y la huerta completa, a ojo de buen cubero,
- dónde está, con botones para llegar con Google Maps o Waze.

También marca las huertas que tenían nogales en 2018–2020 y que en 2026 ya no los tienen, aparte las que ya se urbanizaron.

Sitio: **https://nogalera.capitaltorreon.com**

## Qué hay en el repositorio

```
public/                 el sitio (lo que se publica, tal cual)
  index.html            página
  style.css, app.js     estilo y mapa (Leaflet + OpenStreetMap en escala de grises)
  nogaleras.geojson     las nogaleras (polígonos y datos)
  nogaleras.csv         lo mismo en tabla, para Excel
  base.geojson          fondo de respaldo sin teselas (carreteras, ríos y pueblos); se usa con ?fondo=vector
  vendor/leaflet/       Leaflet 1.9.4
  _headers              cabeceras de Cloudflare
pipeline/               cómo se generaron los datos (ver pipeline/README.md)
wrangler.jsonc          configuración de Cloudflare
```

No tiene paso de build: es HTML, CSS y JavaScript sin dependencias. Para verlo en tu computadora:

```bash
cd public && python3 -m http.server 8000   # y abre http://localhost:8000
```

## Publicar en Cloudflare (una sola vez)

La zona `capitaltorreon.com` ya está en Cloudflare. Se publica como Worker de archivos estáticos conectado a este repositorio:

1. En Cloudflare, **Workers & Pages → Create → Import a repository** y elige `ricardolopezreyero/nogalera`.
2. Nombre del proyecto: `nogalera`. Así se llama en `wrangler.jsonc` y deben coincidir.
3. **Build command:** vacío. **Deploy command:** `npx wrangler deploy`. Rama de producción: `main`.
4. Pulsa **Deploy**.

**Página del cliente y prospectos.** `/inicio/` es la página de venta (la arma `pipeline/scripts/sitio_inicio.py`; sus imágenes salen de `node pipeline/scripts/renders.js --lista pipeline/scripts/renders_inicio.json` a `public/inicio/img/`). El llamado principal es «Descargar el brochure» (nombre, celular y correo; `tipo: brochure`), con una segunda parte opcional (primera o segunda casa, crédito, rapidez). Al que pide el brochure se le contesta en el momento por correo (Resend) diciéndole que se le manda en cuanto esté listo; para eso hacen falta los secretos `RESEND_API_KEY` y `AVISO_DESDE` (un remitente de un dominio verificado en Resend). Sin la llave, el prospecto se guarda igual y no se manda nada. El formulario manda a `POST /api/prospecto` y el Worker guarda cada registro en un Durable Object con SQLite (`Prospectos`, declarado en `wrangler.jsonc`: no hay que crear nada en Cloudflare, el primer deploy lo crea). Para descargarlos: `/api/prospectos?clave=…&formato=csv`. La clave es el secreto `ADMIN_CLAVE` (si no está, `RENDER_CLAVE`); mientras no haya ninguno, la clave provisional es `123` (igual para el creador de renders con IA). Para recibir un correo por cada prospecto, secretos `RESEND_API_KEY` y `AVISO_CORREO` (opcional `AVISO_DESDE`). Las instrucciones también están en `/datos/#prospectos`.

**Recorrido 3D (`/3d/`).** Entra directo al modelo completo: se abre con una toma aérea que gira sola y, al tocar una flecha, el control pasa al visitante (flechas o WASD para avanzar y girar, arrastrar para mirar, Q/E para subir y bajar, rueda para acercar; en el teléfono, una palanca). Botones de altura (a pie, 10 m, dron, toma aérea), lugares (entrada, bulevar, una casa, parque, club), hora (mañana a noche), calidad (automática por defecto: mide los cuadros por segundo y ajusta detalle y resolución), plano para saltar a cualquier punto y foto en alta. La base del modelo (calles, casas, nogales) carga primero y el detalle de los lotes llega después por partes.

**Cómo está hecho el modelo.** Las casas salen de la planta real (`pipeline/scripts/n6_casa_hd.py`: muros con sus vanos, losas, escalera, muebles, cristales remetidos con marco, puerta, lámparas, azotea con equipos y el detalle de cada una de las nueve fachadas; unas 750 a 900 piezas por casa y un cascarón de 17 para verla de lejos). Cada tipo de casa se guarda una vez en `public/datos/escenas/casas.json` y las escenas sólo llevan las instancias (`inst`: tipo, x, y, giro). Los nogales son variantes generadas por semilla (`nogales.json`) e instancias (`arboles`). El motor (`public/render/foto3d.js`) dibuja por instancias y cambia el nivel de detalle según la distancia a la cámara: casa completa o cascarón, hojas densas, hojas grandes o volumen de copa, objetos chicos sólo cerca. Las escenas grandes van en partes de 6 MB como máximo (`partes` es la base, `partes_det` el detalle): Cloudflare no publica archivos de más de 25 MiB, y así no hay límite de tamaño total.

**Modelo económico: colonia premium.** `pipeline/scripts/n6_fideicomiso.py` construye y vende todas las casas (`ADOPCION = 1.0`: no se vende el terreno solo) y saca la cuota de mantenimiento de una plantilla puesto por puesto (`PLANTILLA`: guardias a pie por cuadrante, animadores en los parques, instructores del gimnasio, jardineros, concierge…) más los servicios por casa (`VARIABLES`), el fondo de reserva y el margen de la operadora (`MARGEN_OPER`). `LUJOS` es lo que la cuota incluye y `oportunidades()` los espacios de rentabilidad que no están en el caso base (rentas, academias, reventas, cuota de equipamiento…). Todo se ve en Números → La operadora.

**El home (/) y el proyecto (/proyecto/).** La página del cliente es la raíz del sitio (la genera `pipeline/scripts/sitio_inicio.py`; `/inicio/` redirige a `/` con todo y la sección). Arriba, «Proyecto» lleva al tablero técnico, que vive en `/proyecto/`, y «Descargas» al brochure. Lleva las fotos de entrada que cambian solas, el recorrido 3D incrustado que se carga sólo al picar «Iniciar recorrido» y el formulario «¿Te interesa vivir en La Nogalera?» (comprar, más de $4 millones; rentar, desde $30,000 al mes; presupuesto, datos y para cuándo), armado en `sitio_portada.py`. El formulario manda `tipo: "interes"` a `/api/prospecto`; el Worker agrega solas las columnas `interes` y `presupuesto` a la base y contesta por correo. Estilos y comportamiento en `public/inicio/inicio.css` e `inicio.js`; las fotos de entrada reducidas en `public/portada/img/`.

**La tienda.** `pipeline/scripts/tienda_lista.py` es el surtido de la tienda interna (982 productos en 43 pasillos; cada renglón `producto | presentación | marcas`, con R = rotación alta, L = suma a la longevidad, M = con medida) y `sitio_tienda.py` hace la página `/tienda/`, con buscador y filtros, enlazada desde el pie de todas las páginas. También se escribe en `public/datos/tienda.json` y `tienda.csv`.

**Tercer parque y cajones de visitas.** `pipeline/scripts/n6_parque3.py` ajusta el diseño ya calculado: convierte en Parque Quetzal la manzana entre Olmo y Pino, de Perico a Quetzal (24 lotes), marca como frente a parque los lotes que lo rodean, y agrega bahías de visitas en batería en los costados de los tres parques. Se corre después de la cadena pesada y antes de `sitio.py`; si ya se aplicó no hace nada.

**Banquetas libres, pista continua, entrada y luz.** `pipeline/scripts/n6_paseo.py` es el segundo ajuste sobre el diseño ya calculado (se corre después de `n6_parque3.py` y antes de `sitio.py`; es idempotente). Cambia la sección de calle a 6 m de arroyo y banquetas de 2.47 m (guarnición de 15 cm, franja de servicio de 60 cm y 1.72 m libres), pasa los arbotantes de calle, los hidrantes y los transformadores fuera de la banqueta libre, mete el mini súper al terreno (se salía por el lindero poniente), agrega la luz que faltaba (Parque Quetzal, bahías de visitas, andadores y juegos, paseo de entrada, piernas de la pista) y traza la pista para que cruce el acceso por una mesa detrás de las plumas. Los números quedan en `resumen.paseo` de `confort.geojson`.

- `n6_luz2.py`: refuerzo del alumbrado de calle (después de `n6_paseo.py`, idempotente): mide los huecos sobre cada calle y agrega arbotantes para que ningún tramo quede con más de 31 m sin luminaria.
- `n6_marco.py`: el marco en metros alineado a las calles. `servicios.json` guarda el giro del diseño medido en UTM; con lon/lat planos las calles quedan 0.738° giradas (hasta 8 m de desfase en las orillas) y `GIRO_CALLES` lo corrige. También la sección de calle (`ARROYO`, `GUARN`, `FRANJA`), las cocheras por acera y el eje de la pista.
- `n6_urbano.py`: dibuja la calle para el modelo 3D a partir del plano: arroyos, banquetas con guarnición y franja de servicio, esquinas con radio y rampas, rampas de cochera, orejas alrededor de los nogales que quedan en el paso, bulevar con camellón, la pista, los jardines de todo lo que no es calle ni lote, y un macetón con el nombre de la calle en dos esquinas de cada cruce.
- La escena `completo` lleva además `rotulos` (letreros con texto: `[texto, x, y, z, ancho, alto, rumbo de la cara, estilo]`, con los estilos `calle`, `lugar`, `carril`, `pista`, `piso` y `letras`), `faros` (cada luminaria: `[x, y, z, tipo]`; de noche el motor les pone su charco de luz y su halo) y `calles` (ejes y tramos, para el letrero inferior del recorrido 3D, que dice por qué calle vas). `public/datos/urbano.json` guarda los conteos del modelo (macetones, esquinas, orejas).

**Creador de renders fotorrealistas (`/renders/foto/`).** Motor WebGL propio (`public/render/foto3d.js`, three.js vendido en `public/vendor/three/`) que lee las mismas escenas del modelo 3D (`public/datos/escenas/*.json`) y las dibuja con materiales con textura, nogales con hojas y nueces, pasto, sombras suaves, oclusión ambiental, bloom y mapeo tonal. El sol se calcula para Torreón según la hora y la fecha (`sol`, `luzSolar`, `horaPreset`); la barra de abajo mueve la hora de 0 a 24 con marcas de salida y puesta, presets relativos a la fecha, animación del día completo y fecha; los paneles controlan cámara, nubes (capa de cúmulos con cobertura, viento y velo de nublado), bruma, fuerza del sol, exposición, luces y calidad; de noche hay estrellas y se encienden luminarias y cristales. También hay modo caminar (`?caminar=1`) y mapas de control (profundidad, normales, líneas) para ControlNet. Los renders del concurso se generan sin abrir el navegador con `NODE_PATH=/opt/node-tools/node_modules node pipeline/scripts/fotos.js --control` (lista en `pipeline/scripts/fotos_lista.json`, salida en `public/renders/foto/img/` y `control/`), con un servidor local en el puerto 8787 (`cd public && python3 -m http.server 8787`).

**Secretos del Worker (render fotorrealista con IA).** El creador de renders (`/renders/#ia`) llama a `/api/render-ia`, que vive en `worker/index.js` y usa dos secretos del Worker `nogalera`: `OPENAI_API_KEY` (la llave de OpenAI) y `RENDER_CLAVE` (la contraseña que se escribe en la página para poder generar). Se ponen en Cloudflare → Workers & Pages → nogalera → Settings → Variables and Secrets (tipo *Secret*), o con `npx wrangler secret put OPENAI_API_KEY` y `npx wrangler secret put RENDER_CLAVE`. Con los dos puestos, el siguiente deploy los toma; la página avisa si falta alguno.

`wrangler.jsonc` ya trae el dominio `nogalera.capitaltorreon.com` («custom domain»): al publicar, Cloudflare crea solo el registro DNS y el certificado. Si marca error de zona (porque `capitaltorreon.com` está en otra cuenta), borra el bloque `routes` de `wrangler.jsonc` y agrega el dominio a mano en **nogalera → Settings → Domains & Routes → Add → Custom domain**.

Desde ese momento, cada cambio en `main` se publica solo en uno o dos minutos.

## Campos de los datos

| Campo | Qué es |
|---|---|
| `id` | Número de la nogalera (N1 es la más cercana a Real del Nogalar). |
| `estado` | `activa` (hay nogales en 2026), `desmontada` (había en 2018–2020; hoy no hay y tampoco hay casas) o `urbanizada` (hoy hay calles o casas). |
| `confianza` | `alta` o `media` (conviene verla en persona). |
| `area_m2`, `perimetro_m`, `largo_m`, `ancho_m` | Medidas de la arboleda vista desde el satélite (cuadros de 10 m; error típico de ±5 a 10 %). |
| `precio_m2`, `precio_m2_min`, `precio_m2_max` | Precio estimado por m² en pesos y su rango. |
| `valor`, `valor_min`, `valor_max` | Precio estimado de toda la huerta y su rango. |
| `municipio`, `cerca_de` | Municipio y localidad más cercana (OpenStreetMap). |
| `lat`, `lon` | Un punto dentro de la huerta (para navegar). |
| `dist_ref_km` | Distancia en línea recta a Real del Nogalar. |
| `d_ciudad_km` | Distancia a la mancha urbana de Torreón, Gómez Palacio y Lerdo. |
| `grupo`, `grupo_bloques`, `grupo_m2` | Si la huerta está partida en bloques pegados: cuántos son y cuánto suman. |

## Fuentes y licencias

- Altura de árboles a 1 m: Meta y World Resources Institute (CC BY 4.0).
- Sentinel-2 L2A: Copernicus (ESA), vía Earth Search de Element 84.
- ESA WorldCover 2021 (CC BY 4.0) y Copernicus DEM.
- OpenStreetMap, vía Overture Maps, para caminos, ríos, edificios, municipios y localidades. © colaboradores de OpenStreetMap ([ODbL](https://www.openstreetmap.org/copyright)). Los datos derivados de OSM en `nogaleras.geojson` (municipio y localidad cercana) quedan bajo la misma licencia.
- Mapa base: teselas de OpenStreetMap.

Los precios son una estimación, no un avalúo.
