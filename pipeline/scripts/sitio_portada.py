# ======================= PIEZAS DEL HOME (se ejecuta dentro de sitio.py, antes de sitio_inicio.py) =======================
# Las fotos de entrada que cambian solas y el formulario «¿Te interesa vivir en La Nogalera?» (comprar o rentar, con el presupuesto a la vista
# para que llegue gente filtrada). El home lo arma sitio_inicio.py.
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

def interes_html():
    """La sección del formulario de interés: comprar (más de $4 millones) o rentar (desde $30,000 al mes)."""
    pres = "".join(f'<div class="presu" data-para="{k}"{" hidden" if k == "rentar" else ""}><p class="leyenda">¿De cuánto es tu presupuesto?</p><div class="opciones">'
                   + "".join(f'<label><input type="radio" name="presupuesto" value="{v}"> {e(t)}</label>' for v, t in ops) + "</div></div>" for k, ops in PRESUPUESTO.items())
    cuando = "".join(f'<label><input type="radio" name="cuando" value="{v}"> {e(t)}</label>' for v, t in CUANDO)
    return f"""<section class="interes" id="interes" aria-labelledby="t-interes">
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
</section>"""
