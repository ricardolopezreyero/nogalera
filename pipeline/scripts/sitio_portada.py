# ======================= LA PORTADA: / (se ejecuta dentro de sitio.py) =======================
# Lo primero que ve cualquiera que entra: enamorar. Foto a pantalla completa que va cambiando, capítulos cortos con imagen grande,
# el recorrido 3D incrustado (se carga solo cuando le pican «Iniciar recorrido») y el formulario «¿Te interesa vivir en La Nogalera?»
# (comprar o rentar, con el presupuesto a la vista para que llegue gente filtrada). Todo lo técnico vive en /proyecto/.
PORTADA_DIR = os.path.join(PUB, "portada"); PORTADA_IMG = os.path.join(PORTADA_DIR, "img")
HERO_SLIDES = [("completo-entrada-noche", "La entrada, de noche"), ("completo-cuadra-dron", "Las cuadras entre los nogales"), ("fachada-atardecer", "La casa al atardecer"), ("completo-nombre", "El muro de la entrada")]
COMPRA_MIN, RENTA_MIN = 4_000_000, 30_000
PRESUPUESTO = {"comprar": [("4a6", "De $4 a $6 millones"), ("6a8", "De $6 a $8 millones"), ("8mas", "Más de $8 millones")],
               "rentar": [("30a40", "De $30,000 a $40,000 al mes"), ("40a60", "De $40,000 a $60,000 al mes"), ("60mas", "Más de $60,000 al mes")]}
CUANDO = [("ya", "Lo antes posible"), ("6m", "En los próximos 6 meses"), ("luego", "Más adelante")]

def img_portada(n, ancho):
    """Copia reducida del render para la portada: public/portada/img/<n>-<ancho>.jpg (se rehace si el render cambia)."""
    from PIL import Image
    src = os.path.join(PUB, "renders", "foto", "img", n + ".jpg"); dst = os.path.join(PORTADA_IMG, f"{n}-{ancho}.jpg")
    if not os.path.exists(src): return None
    os.makedirs(PORTADA_IMG, exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        im = Image.open(src).convert("RGB"); im.thumbnail((ancho, ancho)); im.save(dst, quality=78, optimize=True, progressive=True)
    return f"/portada/img/{n}-{ancho}.jpg"
def fondo(n, alt="", lazy=True, clase="fondo"):
    """Imagen de fondo con dos tamaños (el navegador escoge)."""
    a, b = img_portada(n, 1280), img_portada(n, 2400)
    if not a: return ""
    return f'<img class="{clase}" src="{a}" srcset="{a} 1280w, {b} 2400w" sizes="100vw" alt="{e(alt)}"{" loading=lazy decoding=async" if lazy else ""}>'

def portada():
    slides = "".join(f'<figure class="slide{" on" if k == 0 else ""}" data-pie="{e(t)}">{fondo(n, t, lazy=k > 0, clase="")}</figure>' for k, (n, t) in enumerate(HERO_SLIDES) if img_portada(n, 1280))
    hero0 = img_portada(HERO_SLIDES[0][0], 2400)
    lujos = "".join(f"<li><b>{e(a)}</b><span>{e(b)}.</span></li>" for a, b in FI.LUJOS)
    pres = "".join(f'<div class="presu" data-para="{k}"{" hidden" if k == "rentar" else ""}><p class="leyenda">¿De cuánto es tu presupuesto?</p><div class="opciones">'
                   + "".join(f'<label><input type="radio" name="presupuesto" value="{v}"> {e(t)}</label>' for v, t in ops) + "</div></div>" for k, ops in PRESUPUESTO.items())
    cuando = "".join(f'<label><input type="radio" name="cuando" value="{v}"> {e(t)}</label>' for v, t in CUANDO)
    m2 = f"{FI.M2_CASA:.0f}"; pista = f"{R['pista_km']:.1f}"
    capitulos = [
        ("cuadra-lejos", "La huerta", "La sombra ya está puesta.", f"Un fraccionamiento nuevo tarda veinte años en tener árboles. Aquí los nogales llevan cuarenta: {f0(QUEDAN)} se quedan donde están, y las calles se trazaron entre ellos. En verano, la calle está en sombra completa. En octubre, hay nuez.", "izq"),
        ("completo-casa", "La casa", "Te entregamos la casa, no un terreno.", f"{m2} m² en dos plantas, cuatro recámaras cada una con su baño, sala y comedor abiertos al portal y al jardín. Nueve fachadas distintas sobre la misma casa, para que la calle se vea rica y pareja. Llegas con tus maletas.", "der"),
        ("completo-juegos", "Los niños", "Todas las tardes, alguien organiza el parque.", "Tres parques dentro de la huerta, con juegos, sombra y gente que arma talleres, torneos y cine al aire libre. Los niños van en bici sin cruzar una sola avenida, y tú los ves desde el portal.", "izq"),
        ("completo-banqueta-noche", "Las noches", "De noche es cuando más se nota.", f"Los nogales se iluminan desde abajo, la luz es baja y cálida, y hay guardias que caminan las calles y te saludan por tu nombre. Sales a caminar después de cenar. La pista de {pista} km te espera bajo los árboles.", "der"),
    ]
    caps = "".join(f'''<section class="capitulo {lado}" aria-labelledby="cap{k}">{fondo(n, h)}
  <div class="tarjeta rev"><p class="ojo">{e(o)}</p><h2 id="cap{k}">{e(h)}</h2><p>{e(t)}</p></div>
</section>''' for k, (n, o, h, t, lado) in enumerate(capitulos))
    tira = "".join(f'<figure>{fondo(n, t)}<figcaption>{e(t)}</figcaption></figure>' for n, t in [("completo-club", "El club"), ("completo-pista", "La pista"), ("completo-paseo", "El paseo de entrada"), ("completo-parque", "Parque Garza")])
    poster = img_portada("completo-cuadra-dron", 2400)
    html = f"""<!doctype html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{NOMBRE} · Vivir entre nogales de cuarenta años</title>
<meta name="description" content="{NOMBRE}: casas entre {f0(QUEDAN)} nogales adultos al oriente de Torreón. Seguridad a pie las 24 horas, club, parques y pista bajo los árboles. ¿Te interesa vivir aquí?">
<meta property="og:title" content="{NOMBRE} · Vivir entre nogales de cuarenta años">
<meta property="og:description" content="Una huerta de nogales que se quedó como colonia. Casas terminadas, sombra desde el primer día y todo resuelto.">
<meta property="og:image" content="https://nogalera.capitaltorreon.com{hero0}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#0e120f">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/portada/portada.css">
<link rel="preload" as="image" href="{img_portada(HERO_SLIDES[0][0], 1280)}" imagesrcset="{img_portada(HERO_SLIDES[0][0], 1280)} 1280w, {hero0} 2400w" imagesizes="100vw">
</head>
<body>
<header class="barra" id="barra"><div class="ancho">
  <a class="marca" href="/">{NOMBRE}</a>
  <nav aria-label="Principal"><a href="#recorrido">Recorrido 3D</a><a href="/proyecto/">El proyecto</a><a class="boton chico" href="#interes">Quiero vivir aquí</a></nav>
</div></header>

<section class="hero" aria-label="{NOMBRE}">
  <div class="slides" aria-hidden="true">{slides}</div>
  <div class="velo"></div>
  <div class="ancho hero-texto">
    <p class="ojo">Al oriente de Torreón · Preventa</p>
    <h1>Vivir entre nogales<br>de cuarenta años.</h1>
    <p class="lede">Una huerta que se quedó como colonia. Casas terminadas bajo su sombra, calles que se caminan de noche y todo resuelto para que tú solo vivas.</p>
    <div class="acciones"><a class="boton" href="#interes">Quiero vivir aquí</a><a class="boton linea" href="#recorrido">Iniciar recorrido 3D</a></div>
  </div>
  <p class="pie-slide" id="pie-slide">{e(HERO_SLIDES[0][1])}</p>
  <a class="bajar" href="#manifiesto" aria-label="Seguir">↓</a>
</section>

<section class="manifiesto" id="manifiesto"><div class="ancho">
  <p class="grande rev">Aquí no se taló la huerta para hacer casas. <em>Se hicieron las casas para quedarse con la huerta.</em></p>
  <dl class="cifras rev">
    <div><dt>Nogales adultos que se quedan</dt><dd>{f0(QUEDAN)}</dd></div>
    <div><dt>Kilómetros de pista bajo los árboles</dt><dd>{pista}</dd></div>
    <div><dt>Guardias recorriendo las calles a pie</dt><dd>24 h</dd></div>
    <div><dt>Parques dentro de la huerta</dt><dd>3</dd></div>
  </dl>
</div></section>

{caps}

<section class="resuelto" aria-labelledby="t-resuelto"><div class="ancho">
  <p class="ojo rev">Colonia premium</p>
  <h2 class="rev" id="t-resuelto">Todo resuelto. Tú solo vives.</h2>
  <p class="lede rev">Una sola empresa cuida la colonia como si fuera un hotel: la seguridad, los jardines, el club, los niños y cada detalle. Cada mes ves en qué se gastó.</p>
  <ul class="lujos rev">{lujos}<li><b>La tienda en la entrada</b><span>despensa, farmacia y comida lista, con servicio a domicilio en 20 minutos.</span></li></ul>
  <div class="tira rev">{tira}</div>
</div></section>

<section class="recorrido" id="recorrido" aria-labelledby="t-recorrido"><div class="ancho">
  <div class="enc rev"><p class="ojo">Recorrido 3D</p><h2 id="t-recorrido">Entra y camínalo.</h2>
    <p class="lede">El modelo completo, casa por casa y nogal por nogal. Vuela sobre la huerta, baja a la calle y camina hasta tu puerta, de día o de noche.</p></div>
  <div class="visor3d rev" id="visor3d">
    <img src="{poster}" alt="Vista aérea del modelo 3D de {NOMBRE}" loading="lazy">
    <button type="button" class="iniciar" id="iniciar3d"><span class="play" aria-hidden="true">▶</span><span>Iniciar recorrido</span><small>Se descarga el modelo completo: tarda unos segundos</small></button>
  </div>
  <p class="nota rev">Con las flechas del teclado te mueves; con el ratón miras. En el teléfono, con el dedo. <a href="/3d/" target="_blank" rel="noopener">Abrir en pantalla completa ↗</a></p>
</div></section>

<section class="interes" id="interes" aria-labelledby="t-interes">
  {fondo("completo-nombre", "", clase="fondo")}
  <div class="ancho">
    <div class="enc rev"><p class="ojo">Lista de interesados</p><h2 id="t-interes">¿Te interesa vivir en {NOMBRE}?</h2>
      <p class="lede">Cuéntanos si quieres comprar o rentar. Te escribimos el mismo día con lo que hay disponible.</p></div>
    <form class="forma rev" id="forma-interes" novalidate>
      <fieldset class="elige"><legend>Quiero…</legend>
        <label class="carta"><input type="radio" name="interes" value="comprar"><b>Comprar</b><span>Casas de más de ${COMPRA_MIN / 1e6:.0f} millones</span></label>
        <label class="carta"><input type="radio" name="interes" value="rentar"><b>Rentar</b><span>Desde ${f0(RENTA_MIN)} al mes</span></label>
      </fieldset>
      <div class="resto" hidden>
        {pres}
        <div class="campos">
          <label>Nombre <input type="text" name="nombre" autocomplete="name" required maxlength="120" placeholder="Tu nombre"></label>
          <label>Celular <input type="tel" name="celular" autocomplete="tel" inputmode="tel" required placeholder="871 000 0000"></label>
          <label>Correo <input type="email" name="correo" autocomplete="email" required placeholder="tu@correo.com"></label>
        </div>
        <p class="leyenda">¿Para cuándo?</p><div class="opciones">{cuando}</div>
        <label>¿Algo más? (opcional) <textarea name="mensaje" maxlength="1000" rows="2" placeholder="Para cuántas personas, qué te gustaría…"></textarea></label>
        <label class="trampa" aria-hidden="true">Empresa <input type="text" name="empresa" tabindex="-1" autocomplete="off"></label>
        <p class="estado" aria-live="polite"></p>
        <button type="submit" class="boton grande">Quiero que me contacten</button>
        <p class="privacidad">Al enviar aceptas que {NOMBRE} te escriba por correo, teléfono o WhatsApp sobre este proyecto. No compartimos tus datos.</p>
      </div>
      <div class="gracias" hidden><h3>Gracias, <b></b>.</h3><p>Ya estás en la lista. Te escribimos hoy mismo con lo que hay disponible para ti.</p><p><a href="#recorrido">Mientras, entra al recorrido 3D →</a></p></div>
    </form>
  </div>
</section>

<section class="proyecto"><div class="ancho rev">
  <div><p class="ojo">Para quien quiere ver todo</p><h2>El proyecto, a detalle.</h2>
  <p>El plano con cada casa y cada nogal, las calles, el agua, la iluminación, la casa con sus nueve fachadas, los renders y los números.</p></div>
  <a class="boton linea oscuro" href="/proyecto/">Ver el proyecto →</a>
</div></section>

<footer class="pie"><div class="ancho"><span>{NOMBRE} · La Paz, Torreón, Coahuila. Las imágenes son de la maqueta digital del proyecto, no fotografías.</span><span><a href="/proyecto/">El proyecto</a> · <a href="/3d/">Recorrido 3D</a> · <a href="/tienda/">La tienda</a></span></div></footer>
<a class="boton fijo" href="#interes">Quiero vivir aquí</a>
<script>window.PRESUPUESTO = {json.dumps({k: [v for v, _ in ops] for k, ops in PRESUPUESTO.items()})};</script>
<script src="/portada/portada.js" defer></script>
</body>
</html>
"""
    os.makedirs(PORTADA_DIR, exist_ok=True)
    open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(html)
    print("ok portada")
