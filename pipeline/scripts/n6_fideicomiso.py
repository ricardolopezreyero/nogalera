"""La Nogalera · el fideicomiso: quién aporta qué, flujo de efectivo mes a mes y lo que recibe cada parte. Lo usa sitio.py.
La propuesta al dueño es fija: $522/m² en fideicomiso = 34.3 % de cada venta (ver n6_terreno.py: es el porcentaje en el que el
dueño y el proyecto ganan lo mismo frente a una venta de contado, y el máximo que deja 20 % de margen con la urbanización completa)."""
import math, json, os
try:                                # casas del diseño vigente y lo que cuesta el alumbrado (los escriben los ajustes del diseño en confort.geojson)
    _R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/datos/confort.geojson")))["resumen"]
    N_CASAS = _R["lotes"]; ALUMBRADO_MES = round((_R["iluminacion"]["energia_anual"] + _R["iluminacion"]["mantenimiento_anual"]) / 12, -3)
except Exception:
    N_CASAS, ALUMBRADO_MES = 1081, 140_000.0

TASA_INV = 0.15                  # rendimiento preferente del inversionista, anual simple sobre el capital que tiene puesto
COMISION = 0.08                  # ventas, comisiones, escrituración y publicidad: 8 % de cada venta (el otro 4 % de blandos es proyecto y permisos, al inicio)
PROYECTO = 0.04
OCUPA = 10                       # meses entre la venta y la casa habitada: 2 de arranque y 8 de obra (todas las casas las construimos nosotros)
ETAPAS_OBRA = [(8, 15, 0.32), (14, 21, 0.24), (20, 27, 0.22), (26, 33, 0.22)]      # (mes inicio, mes fin, parte de la urbanización)
HORIZONTE = 120                  # meses que se muestran del flujo (10 años)
ESCALON_ETAPA = 0.05             # la lista de precios sube 5 % en cada etapa de ventas (cada cuarta parte de los lotes): quien compra primero, compra más barato
ETAPAS_VENTA = 4
INCORPORACION = 0.0              # cuota única de incorporación por lote al escriturar (reglamento, app, tarjetas, alta en la operadora); 0 = no se cobra en el caso base
# ---- la operadora: mantenimiento + seguridad y agua como negocio (pesos de 2026) ----
# Colonia premium: la cuota sale de la plantilla de abajo, no al revés. Cada renglón: (área, concepto, cantidad, costo al mes de cada uno, nota).
# Costos de empresa en Torreón, con prestaciones. Un «puesto de 24 h» es un lugar cubierto día y noche los 365 días (4.2 personas con descansos y
# vacaciones, uniforme, radio y supervisión).
PUESTO_24H = 62_000.0
PLANTILLA = [
    ("Seguridad", "Casetas del acceso: entrada de residentes, visitas y salida", 3, PUESTO_24H, "puestos de 24 h"),
    ("Seguridad", "Guardias a pie por las calles, uno por cuadrante", 4, PUESTO_24H, "puestos de 24 h: caminan, saludan y conocen a los vecinos por su nombre"),
    ("Seguridad", "Rondín de la barda y la pista, en bicicleta", 1, PUESTO_24H, "puesto de 24 h"),
    ("Seguridad", "Centro de monitoreo: cámaras, placas y botón de pánico de la app", 1, PUESTO_24H, "puesto de 24 h"),
    ("Seguridad", "Jefe de seguridad", 1, 42_000.0, "de planta"),
    ("Seguridad", "Cámaras, lectoras de placas, radios y licencias", 1, 55_000.0, "mantenimiento y reposición"),
    ("Parques y niños", "Animadores de parque: juegos, talleres y deporte para niños", 6, 11_000.0, "dos por parque, tardes entre semana y fines de semana"),
    ("Parques y niños", "Coordinadora de actividades y comunidad", 1, 26_000.0, "arma el calendario del mes: talleres, cine al aire libre, torneos, posadas"),
    ("Parques y niños", "Material, premios y eventos del mes", 1, 45_000.0, ""),
    ("Club y gimnasio", "Recepción del club, de 6:00 a 22:00 todos los días", 3, 14_000.0, ""),
    ("Club y gimnasio", "Instructores de piso en el gimnasio", 4, 18_000.0, "siempre hay uno: arma rutinas y cuida el equipo"),
    ("Club y gimnasio", "Clases incluidas: yoga, funcional, spinning y baile", 60, 500.0, "clases al mes"),
    ("Club y gimnasio", "Salvavidas de la alberca", 2, 14_000.0, ""),
    ("Club y gimnasio", "Coordinador deportivo", 1, 30_000.0, "torneos, academias y canchas"),
    ("Club y gimnasio", "Reposición de equipo, alberca (químicos y gas) y canchas", 1, 95_000.0, ""),
    ("Club y gimnasio", "Luz, agua y limpieza del club", 1, 110_000.0, ""),
    ("Jardines y nogales", "Jardineros", 14, 12_000.0, "parques, bulevar, camellones, pista y entrada"),
    ("Jardines y nogales", "Arborista y poda de los nogales", 1, 60_000.0, ""),
    ("Jardines y nogales", "Insumos, flores de temporada, riego y maquinaria", 1, 70_000.0, ""),
    ("Limpieza", "Barrido de calles, banquetas y pista", 8, 11_000.0, "todos los días"),
    ("Mantenimiento", "Técnicos de planta: electricista, plomero, albañil y pintor", 4, 16_500.0, ""),
    ("Mantenimiento", "Materiales, pintura y reparaciones", 1, 110_000.0, "bardas, mobiliario, juegos, señales, pórtico"),
    ("Mantenimiento", "Alumbrado: energía y reposición", 1, ALUMBRADO_MES, "del inventario de luminarias"),
    ("Administración", "Gerente general de la operadora", 1, 70_000.0, ""),
    ("Administración", "Administración y cobranza", 2, 26_000.0, ""),
    ("Administración", "Concierge y atención a residentes, los 7 días", 3, 17_000.0, "reservas, visitas, paquetes, reportes"),
    ("Administración", "Contabilidad, legal y auditoría externa", 1, 48_000.0, ""),
    ("Administración", "Seguros de áreas comunes y responsabilidad civil", 1, 55_000.0, ""),
    ("Administración", "App de residentes, sistemas e internet de áreas comunes", 1, 42_000.0, ""),
]
VARIABLES = [  # por casa habitada al mes
    ("Jardín del frente de cada casa: lo cuida la operadora, todos parejos", 280.0), ("Basura puerta a puerta 3 veces por semana y reciclaje", 85.0),
    ("Ambulancia y primeros auxilios en convenio (área protegida)", 40.0), ("Planta de tratamiento, consumibles y reposiciones menores", 160.0)]
COSTO_FIJO_OPER = sum(n * c for _, _, n, c, _ in PLANTILLA)     # la plantilla completa, con el fraccionamiento lleno
_DE_PLANTA = ("Jefe de seguridad", "Animadores", "Coordinadora", "Recepción", "Instructores", "Salvavidas", "Coordinador deportivo", "Jardineros", "Barrido", "Técnicos", "Gerente", "Administración y cobranza", "Concierge")
PUESTOS_24H = sum(n for _, _, n, c, _ in PLANTILLA if c == PUESTO_24H)                       # lugares de seguridad cubiertos día y noche
PERSONAS = round(PUESTOS_24H * 4.2 + sum(n for _, con, n, _, _ in PLANTILLA if con.startswith(_DE_PLANTA)))   # gente trabajando para el fraccionamiento
COSTO_VAR_CASA = sum(c for _, c in VARIABLES)
MARGEN_OPER = 0.12                       # lo que gana la operadora sobre la cuota (una administradora profesional cobra de 10 a 15 %)
PLANTA_INICIO, PLANTA_LLENA = 0.30, 0.55  # la plantilla arranca al 30 % en el mes 12 (seguridad, jardines y administración de lo entregado) y está completa con 55 % de las casas habitadas
COSTO_VAR_LOTE = 120.0                   # por casa en obra al mes: limpieza del frente y riego de sus nogales
RAMPA = (9, 36)                          # la cuota arranca al 70 % en el mes 9 (menos servicios al principio) y llega al 100 % en el mes 36
FONDO_RESERVA = 0.10                     # de la cuota: es de los vecinos (pavimentos, bombas, renovaciones), no de la operadora
COSTO_CASA_LLENO = COSTO_FIJO_OPER / N_CASAS + COSTO_VAR_CASA                  # lo que cuesta atender una casa al mes con todo habitado
CUOTA_CASA = math.ceil(COSTO_CASA_LLENO / (1 - FONDO_RESERVA - MARGEN_OPER) / 50) * 50.0      # cuota por casa habitada: costo + fondo de reserva + margen, redondeada a $50
CUOTA_LOTE = round(0.4 * CUOTA_CASA, -2)                                      # mientras la casa está en obra (unos 10 meses): ya hay seguridad, calle, luz y nogales regados
def planta(m, casas, n):
    """Parte de la plantilla contratada en el mes m: crece con las casas habitadas."""
    return 0.0 if m < 12 else min(1.0, PLANTA_INICIO + (1 - PLANTA_INICIO) * casas / (PLANTA_LLENA * n))
AGUA_FIJA, AGUA_M3, CONSUMO_M3 = 250.0, 11.0, 30.0   # tarifa: cargo fijo por la red y el bombeo + $11 por m³; una casa de 4 usa 30 m³ al mes (1,000 l/día)
COSTO_AGUA_CASA = 300.0                  # por casa al mes: energía de bombeo, cloración, operador, y depreciación de pozos, cisterna y red a 25 años
NUEZ_KG_ARBOL, PRECIO_NUEZ, COSTO_NUEZ, N_NOGALES, MES_NUEZ, ANIO_NUEZ = 8.0, 76.0, 0.40, 1943, 10, 3   # cosecha de los nogales comunes: 8 kg por árbol, $76/kg, 40 % de costo, cada octubre desde el año 3
def rampa(m):
    a, b = RAMPA
    return 0.0 if m < a else 0.7 + 0.3 * min(1.0, (m - a) / (b - a))
def lista(precio_base):
    """Precio de lista por m² (lote típico de 300 m²) en cada etapa de ventas."""
    return [precio_base * (1 + ESCALON_ETAPA) ** k for k in range(ETAPAS_VENTA)]
def anual(flujo, campo, anios=10):
    """Suma de un campo del flujo por año (lista de `anios` valores)."""
    return [sum(f[campo] for f in flujo if a * 12 <= f["mes"] < (a + 1) * 12) for a in range(anios)]
def tir_mensual(flujos):
    """TIR de una serie mensual, anualizada (bisección)."""
    def vpn(r): return sum(f / (1 + r) ** i for i, f in enumerate(flujos))
    lo, hi = -0.05, 0.5
    if vpn(lo) * vpn(hi) > 0: return None
    for _ in range(80):
        mid = (lo + hi) / 2
        if vpn(lo) * vpn(mid) <= 0: hi = mid
        else: lo = mid
    return (1 + (lo + hi) / 2) ** 12 - 1
# ---- construcción de las casas por nosotros (Modelo Nogal, molde y compras repetidas) ----
M2_CASA = 243.0
PRECIO_M2_MERCADO = 17000.0      # lo que cobra un constructor de Torreón por una casa así, llave en mano, con acabados medios-altos (2026)
COSTO_M2_TIPICO = 14500.0        # lo que le cuesta a ese constructor (margen típico ≈ 15 %)
COSTO_M2_NOSOTROS = 12550.0      # lo que nos cuesta con un solo modelo: moldes de aluminio, compras por volumen y cuadrillas en serie (≈ 13 % menos)
ADOPCION = 1.00                  # todas las casas las construimos y las vendemos nosotros: no se vende el lote solo
DURACION_CASA = 8                # meses de obra por casa (con molde: 6 a 8)
ARRANQUE_CASA = 2                # meses entre la compra del lote y el arranque de la casa
PAGO_CASA = (0.30, 0.60, 0.10)   # anticipo, estimaciones durante la obra, entrega
PRECIO_CASA = M2_CASA * PRECIO_M2_MERCADO; COSTO_CASA = M2_CASA * COSTO_M2_NOSOTROS; MARGEN_CASA = PRECIO_CASA - COSTO_CASA
# ---- las partes del negocio: quién gana qué (ver sitio.py → «Las reglas del juego») ----
COMISION_VENDEDOR = 0.05         # de la COMISION (8 % de cada venta), lo que gana el comercializador; el otro 3 % es escrituración y publicidad
MARGEN_URB = 0.10                # margen del constructor desarrollador (el que ejecuta la urbanización, el club y los parques) dentro del presupuesto de obra
REPARTO_CASAS = {"constructor": 0.35, "idea": 0.20, "desarrollador": 0.15, "comercializador": 0.10, "inversionista": 0.10, "terreno": 0.10}   # cómo se reparte la utilidad de cada casa: todos ganan de las casas
OPERADORA_DE = {"idea": 1.0}     # a quién le queda el margen de la operación (agua, mantenimiento y nuez)
assert abs(sum(REPARTO_CASAS.values()) - 1) < 1e-9 and abs(sum(OPERADORA_DE.values()) - 1) < 1e-9

# ---- el lujo: lo que la cuota ya incluye y se puede decir en la venta ----
LUJOS = [("Guardias a pie en cada cuadrante", "día y noche; además de las casetas, el rondín en bicicleta y el monitoreo de cámaras"),
         ("Niños con algo que hacer todas las tardes", "dos animadores por parque y un calendario mensual de talleres, torneos y cine al aire libre"),
         ("Gimnasio con instructor siempre", "y 60 clases al mes incluidas: yoga, funcional, spinning y baile"),
         ("Alberca con salvavidas", "y recepción del club de 6:00 a 22:00"),
         ("El jardín del frente, cuidado", "la operadora poda y riega el frente de todas las casas: la calle se ve pareja siempre"),
         ("Basura en la puerta", "tres veces por semana, con reciclaje"),
         ("Concierge los siete días", "reservas, visitas con QR, paquetería en lockers y reportes desde la app"),
         ("Ambulancia en convenio", "área protegida para todo el que esté dentro, residentes y visitas"),
         ("Todo pintado y reparado", "cuatro técnicos de planta y presupuesto mensual de materiales")]
# ---- espacios de rentabilidad: ingresos que NO están en el caso base. Estimaciones a régimen (todo habitado), por validar ----
def oportunidades(n=None, precio_lote=1_150_000.0):
    """Dos listas, la de cada año y la de una sola vez: [(nombre, supuesto, ingreso, parte que le queda a la operadora)]."""
    n = n or N_CASAS; valor = PRECIO_CASA + precio_lote
    anuales = [
        ("Renta del salón de eventos", "6 eventos al mes a $18,000 (residentes) y 4 entre semana a empresas a $12,000", (6 * 18_000 + 4 * 12_000) * 12, 0.70),
        ("Oficinas y coworking arriba del salón", "720 m² a $220/m² al mes, 80 % ocupado", 720 * 220 * 0.8 * 12, 0.75),
        ("Renta del mini súper (en lugar de vender el local)", "906 m² a $200/m² al mes", 906 * 200 * 12, 0.90),
        ("Academias: tenis, pádel, natación y fútbol", "250 alumnos a $1,200 al mes; la operadora se queda 25 %", 250 * 1_200 * 12, 0.25),
        ("Renta de canchas de pádel a invitados y torneos", "2 canchas, 4 horas pagadas al día a $300", 2 * 4 * 300 * 365, 0.80),
        ("Curso de verano", "200 niños a $3,500, 5 semanas", 200 * 3_500, 0.35),
        ("Cafetería y terraza del club (concesión)", "10 % de una venta de $250,000 al mes", 250_000 * 12, 0.10),
        ("Servicios a la casa: limpieza, alberca, jardín de atrás, plomería", "30 % de las casas gasta $2,500 al mes; comisión de 15 %", 0.30 * n * 2_500 * 12, 0.15),
        ("Administración de casas en renta", "8 % de las casas, renta de $28,000, honorario de 8 %", 0.08 * n * 28_000 * 12, 0.08),
        ("Reventas", f"3 % de las casas al año cambia de dueño; comisión de 3 % sobre {valor / 1e6:.1f} millones", 0.03 * n * valor, 0.03),
        ("Ampliaciones y remodelaciones (alberca, cuarto extra, paneles)", "2 % de las casas al año, $600,000 por obra, margen de 18 %", 0.02 * n * 600_000, 0.18),
        ("Fibra óptica: regalía del operador", "$60 por casa al mes por el uso de los ductos", n * 60 * 12, 1.00),
        ("Patrocinios, mercado de productores y lockers de paquetería", "eventos mensuales con marcas y $8 por paquete", 45_000 * 12, 0.80),
    ]
    una_vez = [
        ("Cuota de equipamiento del club, al escriturar", "$30,000 por casa: paga mobiliario, equipo del gimnasio y la app", n * 30_000, 1.00),
        ("Paneles solares y cargador de auto como paquete de la casa", "35 % de las casas, $140,000, margen de 15 %", 0.35 * n * 140_000, 0.15),
    ]
    return anuales, una_vez
def casas_con_lista(ventas, n):
    """Utilidad extra si el precio de la casa sube con la lista (5 % por etapa), igual que el lote: el costo de construir no cambia."""
    acum = 0; extra = 0.0
    for m in sorted(ventas):
        etapa = min(ETAPAS_VENTA - 1, int(acum * ETAPAS_VENTA / n)); acum += ventas[m]; extra += ventas[m] * ADOPCION * PRECIO_CASA * ((1 + ESCALON_ETAPA) ** etapa - 1)
    return extra

def curva_ventas(n, inicio=9, estira=1.0):
    """Lotes vendidos por mes: arranque lento, pico, valle y cierre. Suma n. `estira` > 1 alarga la venta (escenario lento)."""
    forma = [8, 12, 16, 20, 24, 28] + [36] * 10 + [18] * 8 + [26] * 12 + [22] * 8
    if estira != 1.0: forma = [forma[min(len(forma) - 1, int(i / estira))] for i in range(int(len(forma) * estira))]
    k = n / sum(forma); v = [round(x * k) for x in forma]
    v[-1] += n - sum(v)
    return {inicio + i: x for i, x in enumerate(v)}

def modelo(S, N, X, URB, amen, paisaje, reubica, cuota_mant, estira=1.0):
    """Flujo de efectivo del fideicomiso y de la operación. Todo en pesos nominales de 2026."""
    ventas = curva_ventas(N, estira=estira); fin = max(ventas)
    precio = S / N
    meses = range(0, HORIZONTE)
    flujo = []
    acum_v = 0
    for m in meses:
        v = ventas.get(m, 0); etapa = min(ETAPAS_VENTA - 1, int(acum_v * ETAPAS_VENTA / N)); acum_v += v
        ingreso = v * precio * (1 + ESCALON_ETAPA) ** etapa
        duen = X * ingreso; comis = COMISION * ingreso
        obra = sum(URB * parte / (b - a) for a, b, parte in ETAPAS_OBRA if a <= m < b)
        obra += (paisaje + reubica) * (1 / 25 if 8 <= m < 33 else 0)
        am = amen["social"] / 7 if 9 <= m < 16 else 0
        am += amen["deportivo"] / 6 if 15 <= m < 21 else 0
        proy = PROYECTO * S / 9 if m < 9 else 0
        flujo.append(dict(mes=m, lotes=v, ingreso=ingreso, dueno=duen, comision=comis, obra=obra, amen=am, proyecto=proy,
                          neto=ingreso - duen - comis - obra - am - proy))
    # el inversionista cubre el déficit mes a mes y se le paga en cuanto hay excedente, con su rendimiento
    capital, interes, pico, acum = 0.0, 0.0, 0.0, 0.0
    aportado = 0.0; devuelto = 0.0; rend_pagado = 0.0; inv_flujo = []
    for f in flujo:
        interes += capital * TASA_INV / 12
        caja = f["neto"]; mov = 0.0; pago_int = 0.0
        if caja < 0:
            capital += -caja; aportado += -caja; mov = caja
        else:
            pago_int = min(caja, interes); interes -= pago_int; rend_pagado += pago_int; caja -= pago_int
            pago_cap = min(caja, capital); capital -= pago_cap; devuelto += pago_cap; caja -= pago_cap
            acum += caja; mov = pago_int + pago_cap   # excedente libre: es la paga del desarrollador
        pico = max(pico, capital); inv_flujo.append(mov)
        f.update(capital=capital, excedente=acum, inv=mov, rend=pago_int)
    tir_inv = tir_mensual(inv_flujo); moic = (devuelto + rend_pagado) / aportado if aportado else 0
    m_recupera = next((f["mes"] for f in flujo if f["mes"] > 12 and f["capital"] == 0), None)   # None: no recupera en el horizonte
    # la operadora: cuota de mantenimiento y seguridad (casa habitada y lote baldío), agua por tarifa y la nuez de los nogales comunes
    casas = 0; vendidos = 0
    for f in flujo:
        m = f["mes"]; vendidos += ventas.get(m, 0); casas += ventas.get(m - OCUPA, 0); baldios = vendidos - casas
        k = rampa(m)
        cuota_ing = (casas * CUOTA_CASA + baldios * CUOTA_LOTE) * k
        agua_ing = casas * (AGUA_FIJA + AGUA_M3 * CONSUMO_M3)
        nuez = N_NOGALES * NUEZ_KG_ARBOL * PRECIO_NUEZ * (1 - COSTO_NUEZ) if (m % 12 == MES_NUEZ and m >= ANIO_NUEZ * 12) else 0.0
        costo = COSTO_FIJO_OPER * planta(m, casas, N) + casas * COSTO_VAR_CASA + baldios * COSTO_VAR_LOTE + casas * COSTO_AGUA_CASA
        reserva = FONDO_RESERVA * cuota_ing
        f.update(casas=casas, baldios=baldios, cuota_ing=cuota_ing, agua_ing=agua_ing, nuez=nuez, cuotas=cuota_ing + agua_ing, oper_costo=costo, reserva=reserva,
                 oper_margen=cuota_ing + agua_ing + nuez - costo - reserva)
    # nosotros, mes a mes: los lotes que nos tocan (se liquidan cuando el inversionista ya recuperó) y el margen de la operación
    for f in flujo:
        f["pago_idea"] = acum if f["mes"] == m_recupera else 0.0          # los lotes de la idea se liquidan cuando el inversionista ya recuperó
        f["nosotros"] = f["oper_margen"] + f["pago_idea"]
    return dict(flujo=flujo, ventas=ventas, fin_ventas=fin, precio=precio, capital_pico=pico, aportado=aportado, rend=rend_pagado,
                m_recupera=m_recupera, desarrollador=acum, lotes_desarrollador=acum / precio, dueno_total=sum(f["dueno"] for f in flujo), comis_total=sum(f["comision"] for f in flujo),
                venta_total=sum(f["ingreso"] for f in flujo), escalacion=sum(f["ingreso"] for f in flujo) / S - 1,
                tir_inv=tir_inv, moic=moic, devuelto=devuelto, inv_flujo=inv_flujo)


def construccion(ventas, N):
    """Las casas que construimos nosotros: ingresos, costos y utilidad por mes, con el calendario de cada casa."""
    casas = {m: v * ADOPCION for m, v in ventas.items()}
    ing = [0.0] * HORIZONTE; cos = [0.0] * HORIZONTE; obra = [0.0] * HORIZONTE; ent = [0.0] * HORIZONTE
    for m, n in casas.items():
        a = m + ARRANQUE_CASA
        if a < HORIZONTE: ing[a] += n * PRECIO_CASA * PAGO_CASA[0]
        for k in range(DURACION_CASA):
            t = a + k
            if t < HORIZONTE: ing[t] += n * PRECIO_CASA * PAGO_CASA[1] / DURACION_CASA; cos[t] += n * COSTO_CASA / DURACION_CASA; obra[t] += n
        t = a + DURACION_CASA
        if t < HORIZONTE: ing[t] += n * PRECIO_CASA * PAGO_CASA[2]; ent[t] += n
    util = [i - c for i, c in zip(ing, cos)]
    caja, minimo, acum = 0.0, 0.0, []
    for u in util: caja += u; minimo = min(minimo, caja); acum.append(caja)
    total = sum(casas.values())
    return dict(casas=total, ingresos=sum(ing), costos=sum(cos), utilidad=sum(util), ing=ing, cos=cos, util=util, obra=obra, entregas=ent, acum=acum, capital=-minimo,
                pico_obra=max(obra), fin=max(i for i, x in enumerate(ent) if x > 0), margen_tipico=(PRECIO_M2_MERCADO - COSTO_M2_TIPICO) / PRECIO_M2_MERCADO, margen=MARGEN_CASA / PRECIO_CASA)


ESCENARIOS = [("Base", 1.0, 1.0), ("Ventas 30 % más lentas", 1.3, 1.0), ("Precio 10 % menor", 1.0, 0.9), ("Lento y 10 % más barato", 1.3, 0.9), ("Precio 5 % mayor", 1.0, 1.05)]
def escenarios(S, N, X, URB, amen, paisaje, reubica, cuota_mant):
    """El modelo bajo varios escenarios de venta: lo que ve el inversionista antes de entrar."""
    out = []
    for nombre, estira, pr in ESCENARIOS:
        m = modelo(S * pr, N, X, URB, amen, paisaje, reubica, cuota_mant, estira=estira)
        out.append(dict(nombre=nombre, estira=estira, precio=pr, venta=m["venta_total"], dueno=m["dueno_total"], pico=m["capital_pico"], recupera=m["m_recupera"], tir=m["tir_inv"], moic=m["moic"],
                        rend=m["rend"], desarrollador=m["desarrollador"], lotes=m["lotes_desarrollador"], fin=m["fin_ventas"], oper=sum(f["oper_margen"] for f in m["flujo"])))
    return out
