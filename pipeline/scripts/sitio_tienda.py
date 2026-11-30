# La tienda: el surtido de la tienda interna (se ejecuta dentro de sitio.py). La lista vive en tienda_lista.py.
import tienda_lista as TL
import csv as _csv
def tienda():
    S = TL.surtido(); total = sum(len(i) for _, _, i in S)
    nR = sum(1 for _, _, i in S for x in i if "R" in x[2]); nL = sum(1 for _, _, i in S for x in i if "L" in x[2]); nM = sum(1 for _, _, i in S for x in i if "M" in x[2])
    json.dump([dict(pasillo=c, nota=n, productos=[dict(producto=a, presentacion=b, rotacion_alta="R" in m, longevidad="L" in m, con_medida="M" in m) for a, b, m in i]) for c, n, i in S],
              open(os.path.join(DAT, "tienda.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(DAT, "tienda.csv"), "w", encoding="utf-8", newline="") as f:
        w = _csv.writer(f); w.writerow(["pasillo", "producto", "presentacion", "rotacion_alta", "longevidad", "con_medida"])
        for c, _, i in S:
            for a, b, m in i: w.writerow([c, a, b, int("R" in m), int("L" in m), int("M" in m)])
    def marca(m):
        return "".join(f'<abbr class="mk mk-{k.lower()}" title="{t}">{s}</abbr>' for k, s, t in (("R", "siempre", "Rotación alta: nunca debe faltar"), ("L", "longevidad", "Suma a la longevidad"), ("M", "con medida", "Con medida: se tiene, no se promueve")) if k in m)
    secciones = []
    for k, (c, nota, items) in enumerate(S):
        lis = "".join(f'<li data-m="{m}"><span class="p">{e(a)}</span> <span class="pr">{e(b)}</span>{marca(m)}</li>' for a, b, m in items)
        secciones.append(f'<section class="pasillo" id="p{k + 1}"><h3><span class="num">{k + 1:02d}</span> {e(c)} <small>{len(items)}</small></h3>{f"<p class=nota>{e(nota)}</p>" if nota else ""}<ul class="surtido">{lis}</ul></section>')
    indice = "".join(f'<li><a href="#p{k + 1}">{e(c)}</a> <small>{len(i)}</small></li>' for k, (c, _, i) in enumerate(S))
    estilo = """<style>
.surtido { list-style: none; padding: 0; margin: 0.5rem 0 0; columns: 3 17rem; column-gap: 2rem; font-size: 0.9375rem; }
.surtido li { break-inside: avoid; padding: 0.3rem 0; border-bottom: 1px solid var(--linea, #e6e6e6); display: flex; flex-wrap: wrap; gap: 0.1rem 0.5rem; align-items: baseline; }
.surtido .p { font-weight: 500; } .surtido .pr { color: #6b6b6b; font-size: 0.8125rem; margin-right: auto; }
.mk { font-size: 0.6875rem; letter-spacing: 0.04em; text-transform: uppercase; text-decoration: none; padding: 0.05rem 0.4rem; border: 1px solid currentColor; white-space: nowrap; }
.mk-r { color: #1565c0; } .mk-l { color: #2e7d32; } .mk-m { color: #b26a00; }
.pasillo h3 { display: flex; gap: 0.6rem; align-items: baseline; margin: 2rem 0 0.25rem; padding-top: 0.75rem; border-top: 2px solid #111; }
.pasillo h3 .num { font-size: 0.75rem; color: #6b6b6b; font-weight: 400; } .pasillo h3 small { font-weight: 400; color: #6b6b6b; font-size: 0.8125rem; }
.pasillo[hidden], .surtido li[hidden] { display: none; }
.filtro { position: sticky; top: 0; z-index: 3; background: #fff; padding: 0.75rem 0; border-bottom: 1px solid #111; display: flex; flex-wrap: wrap; gap: 0.5rem 1.25rem; align-items: center; }
.filtro input[type=search] { font: inherit; padding: 0.5rem 0.75rem; border: 1px solid #111; min-width: min(100%, 18rem); flex: 1 1 14rem; border-radius: 0; }
.filtro label { display: inline-flex; gap: 0.4rem; align-items: center; cursor: pointer; white-space: nowrap; } .filtro output { color: #6b6b6b; font-size: 0.875rem; margin-left: auto; }
.indice { list-style: none; padding: 0; columns: 4 12rem; column-gap: 1.5rem; font-size: 0.875rem; } .indice li { break-inside: avoid; padding: 0.15rem 0; } .indice small { color: #6b6b6b; }
</style>"""
    cuerpo = f"""
{kpis([("Productos", f0(total), f"en {len(S)} pasillos"), ("Nunca deben faltar", f0(nR), "los de mayor rotación: se miden todos los días"), ("Suman a la longevidad", f0(nL), "comida de verdad, fibra y grasas buenas"), ("Con medida", f0(nM), "se tienen porque se piden; no se promueven"), ("Entrega a domicilio", "20 a 30 min", "dentro del fraccionamiento, en carrito eléctrico")])}
<p>No es un súper completo ni quiere serlo. Es la despensa de {f0(N)} casas: <b>lo típico y lo que más rota</b>, para que nadie tenga que salir del fraccionamiento por papel de baño, fruta, una medicina o un foco. Y está escogida con una idea: <b>que la gente de aquí viva más y mejor</b>. Por eso la fruta y la verdura van en la entrada, el agua es lo más barato de la tienda, lo integral es la opción por defecto y lo que conviene comer poco está, pero atrás y sin promoción.</p>
<h2 id="como">Cómo funciona</h2>
<ul>
<li><b>Dos puertas.</b> Una da a la plaza del acceso, antes de las plumas: entra cualquiera desde la calle, sin pasar por la caseta. La otra da hacia adentro y abre con la app de residentes: se llega a pie, en bicicleta o en carrito, sin salir. Un solo local y una sola caja atienden a los dos lados.</li>
<li><b>Servicio a domicilio.</b> Se pide por la app o por WhatsApp y llega a la puerta en 20 a 30 minutos, en carrito eléctrico, de 7:00 a 22:00. La lista de cada casa queda guardada: repetir la despensa de la semana es un botón.</li>
<li><b>Despensa que se surte sola.</b> Quien quiera, deja programados el garrafón, la fruta y verdura de la semana y lo básico (huevo, leche, tortillas, papel). Es lo que más ayuda a comer bien: que lo bueno ya esté en casa.</li>
<li><b>Cocina y mostrador de farmacia.</b> Comida lista con receta corta y etiqueta de lo que lleva, loncheras escolares, y una farmacia sin receta con toma de presión y glucosa.</li>
<li><b>La nuez es de casa.</b> La de los nogales del fraccionamiento se vende aquí, en mitades y con cáscara.</li>
</ul>
<h3>Las tres reglas del surtido</h3>
<ul>
<li><b class="mk mk-r">siempre</b> <b>Rotación alta.</b> {f0(nR)} productos que no pueden faltar ni un día. Se cuentan cada noche y se resurten cada mañana.</li>
<li><b class="mk mk-l">longevidad</b> <b>Al frente y a la altura de los ojos.</b> {f0(nL)} productos: frutas, verduras, leguminosas, granos enteros, nueces, pescado, aceite de oliva, fermentados y lo que ayuda a moverse y a cuidarse.</li>
<li><b class="mk mk-m">con medida</b> <b>Atrás y sin promoción.</b> {f0(nM)} productos: alcohol, azúcar, embutidos y frituras. Están porque se piden, y casi siempre junto a su versión mejor (cátsup sin azúcar añadida, mayonesa de aguacate, refresco sin azúcar).</li>
</ul>
<p class="nota">Son {f0(total)} referencias: un súper de barrio maneja de 2,000 a 3,000, así que en los 906 m² del local caben con holgura, junto con la cocina, la farmacia, la bodega del servicio a domicilio y los lockers de paquetería. La renta del local está en <a href="/numeros/#rentabilidad">Números → Espacios de rentabilidad</a>. Las presentaciones son de referencia: marcas y precios se definen con el operador de la tienda. Lista para descargar: <a href="/datos/tienda.csv" download>tienda.csv</a> · <a href="/datos/tienda.json" download>tienda.json</a>.</p>
<h2 id="pasillos">Los {len(S)} pasillos</h2>
<ul class="indice">{indice}</ul>
<h2 id="lista">La lista</h2>
<div class="filtro" role="search"><input type="search" id="q" placeholder="Buscar: papel, fruta, vitaminas…" aria-label="Buscar un producto">
<label><input type="checkbox" id="fR"> <span class="mk mk-r">siempre</span></label><label><input type="checkbox" id="fL"> <span class="mk mk-l">longevidad</span></label><label><input type="checkbox" id="fM"> <span class="mk mk-m">con medida</span></label><output id="cuenta">{f0(total)} productos</output></div>
{"".join(secciones)}
"""
    script = """<script>(function(){var q=document.getElementById("q"),c=document.getElementById("cuenta"),f={R:document.getElementById("fR"),L:document.getElementById("fL"),M:document.getElementById("fM")},li=[].slice.call(document.querySelectorAll(".surtido li")),ps=[].slice.call(document.querySelectorAll(".pasillo"));
function n(s){return s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g,"");}
li.forEach(function(x){x._t=n(x.textContent);});
function ve(){var t=n(q.value.trim()),k=0;li.forEach(function(x){var m=x.dataset.m,ok=(!t||x._t.indexOf(t)>=0)&&(!f.R.checked||m.indexOf("R")>=0)&&(!f.L.checked||m.indexOf("L")>=0)&&(!f.M.checked||m.indexOf("M")>=0);x.hidden=!ok;if(ok)k++;});
ps.forEach(function(p){p.hidden=!p.querySelector("li:not([hidden])");});c.textContent=k.toLocaleString("es-MX")+(k===1?" producto":" productos");}
q.addEventListener("input",ve);for(var k in f)f[k].addEventListener("change",ve);})();</script>"""
    pagina("tienda", "La tienda", "Tienda", f"{f0(total)} productos para la tienda interna, con servicio a domicilio y dos puertas: a la calle y al fraccionamiento.", cuerpo,
           [("como", "Cómo funciona"), ("pasillos", "Los pasillos"), ("lista", "La lista")], head=estilo, script=script,
           descripcion=f"El surtido de la tienda de La Nogalera: {f0(total)} productos de mayor rotación en {len(S)} pasillos, escogidos para vivir más y mejor.")
