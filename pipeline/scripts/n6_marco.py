"""N6 · el marco de trabajo en metros, alineado a las calles: u corre por las calles largas (poniente → oriente) y v por los cruces (sur → norte).
servicios.json guarda el giro del diseño (th) medido en UTM; con lon/lat planos las calles quedan 0.738° giradas, y GIRO_CALLES lo corrige
(sin él, los arroyos se desfasan hasta 8 m de los lotes en las orillas). Lo usan n6_escenas.py, n6_completo.py y n6_paseo.py."""
import os, json, math
DAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "datos")
GIRO_CALLES = -0.738
def marco(dat=DAT):
    FC = json.load(open(f"{dat}/confort.geojson")); SV = json.load(open(f"{dat}/servicios.json"))
    cs = next(f for f in FC["features"] if f["properties"]["capa"] == "limite")["geometry"]["coordinates"][0]
    lon0 = sum(c[0] for c in cs) / len(cs); lat0 = sum(c[1] for c in cs) / len(cs); t = math.radians(SV["geo"]["th"] + GIRO_CALLES); kx = math.cos(math.radians(lat0)) * 111320.0; ky = 110574.0
    def uv(lon, lat):
        x = (lon - lon0) * kx; y = (lat - lat0) * ky; return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
    def ll(u, v):
        x = u * math.cos(t) - v * math.sin(t); y = u * math.sin(t) + v * math.cos(t); return [round(lon0 + x / kx, 7), round(lat0 + y / ky, 7)]
    return FC, SV, uv, ll
def caja_de(pts): us = [q[0] for q in pts]; vs = [q[1] for q in pts]; return min(us), max(us), min(vs), max(vs)
def mediana(v): v = sorted(v); return v[len(v) // 2]
def ejes(FC, uv):
    """Ejes de las calles: {nombre: v} de las largas y {nombre: u} de los cruces (de los rótulos del plano), el eje del acceso y el límite sur."""
    VC, UC = {}, {}
    for f in FC["features"]:
        p = f["properties"]
        if p["capa"] != "rotulo": continue
        u, v = uv(*f["geometry"]["coordinates"])
        if p["eje"] == "largo": VC.setdefault(p["nombre"].replace("Bulevar ", ""), []).append(v)
        else: UC.setdefault(p["nombre"], []).append(u)
    VC = {k: mediana(v) for k, v in VC.items()}; UC = {k: mediana(v) for k, v in UC.items()}
    for nombre in list(VC):                                  # el eje exacto: a la mitad entre los frentes de los lotes de las dos aceras
        S, N = [], []
        for f in FC["features"]:
            p = f["properties"]
            if p["capa"] == "lote" and p["dir"].rsplit(" ", 1)[0] == nombre and p["frente"] != "bulevar":
                b = caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]]); (N if int(p["dir"].rsplit(" ", 1)[1]) % 2 else S).append(b[2] if int(p["dir"].rsplit(" ", 1)[1]) % 2 else b[3])
        if S and N: VC[nombre] = (mediana(S) + mediana(N)) / 2
    islas = [caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]]) for f in FC["features"] if f["properties"]["capa"] == "isla"]
    u_acc = (min(b[0] for b in islas) + 7.0 + max(b[1] for b in islas) - 4.6) / 2          # las islas van de −7 a −4 y de 2.6 a 4.6 del eje (n6_acceso_calc.CARRILES)
    v_lim = min(b[2] for b in islas) - 12.0                                                 # y empiezan a 12 m del límite
    return VC, UC, u_acc, v_lim

# ---------- la sección de calle y lo que va en la banqueta ----------
ROW, ARROYO, GUARN, FRANJA = 10.94, 6.0, 0.15, 0.60          # derecho de vía entre lotes, arroyo, guarnición y franja de servicio (postes, señales, macetas, hidrantes)
A2 = ARROYO / 2                                              # del eje a la guarnición
V_FRANJA = A2 + GUARN + FRANJA / 2                           # del eje al centro de la franja de servicio: ahí va todo lo que estorba
V_LIBRE = A2 + GUARN + FRANJA                                # del eje a donde empieza la banqueta libre
LIBRE = ROW / 2 - V_LIBRE                                    # banqueta libre para caminar (1.72 m)
TRONCO = 0.25                                                # radio de un tronco de nogal adulto
OREJA = dict(saliente=1.2, largo=4.0)                        # donde un nogal queda en el paso, la banqueta sale al arroyo y lo rodea
PISTA = dict(ancho=3.0, banda=5.0, x_pierna=17.0, mesa=69.75)  # pista de 3 m en la banda perimetral de 5 m; en el acceso sube por las orillas y cruza por la mesa, detrás de las plumas
def dentro(x, y, poly):
    c = False; n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def meter(poly, d):
    """El polígono metido d metros hacia adentro (cada lado paralelo; sirve para polígonos convexos o casi, como el límite del terreno)."""
    P = poly[:-1] if poly[0] == poly[-1] else poly[:]; n = len(P)
    area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) / 2; s = 1.0 if area > 0 else -1.0
    L = []
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]; l = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / l * s, (x2 - x1) / l * s
        L.append(((x1 + nx * d, y1 + ny * d), (x2 + nx * d, y2 + ny * d)))
    O = []
    for i in range(n):
        (a, b), (c, e) = L[i - 1], L[i]; r = (b[0] - a[0], b[1] - a[1]); q = (e[0] - c[0], e[1] - c[1]); den = r[0] * q[1] - r[1] * q[0]
        if abs(den) < 1e-9: O.append(c); continue
        t = ((c[0] - a[0]) * q[1] - (c[1] - a[1]) * q[0]) / den; O.append((a[0] + r[0] * t, a[1] + r[1] * t))
    return O
def cocheras(FC, uv, VC, v_bul=None):
    """Por calle larga y acera (+1 norte, −1 sur): los tramos de u que son entrada de cochera (ahí no puede ir nada en la franja de servicio)."""
    C = {}
    for f in FC["features"]:
        p = f["properties"]
        if p["capa"] != "lote": continue
        calle = p["dir"].rsplit(" ", 1)[0]
        if calle not in VC: continue
        u0, u1, v0, v1 = caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]]); w = u1 - u0; vc = VC["Nogal"] if p["frente"] == "bulevar" else VC[calle]
        if vc < (v0 + v1) / 2: C.setdefault((calle, 1), []).append((u0 + w - 6.15, u0 + w - 0.3))        # lote al norte de su calle: cochera a la derecha
        else: C.setdefault((calle, -1), []).append((u0 + 0.3, u0 + 6.15))
    return C
def libre_en(u, ocupados, margen=0.8, paso=0.25, rango=7.0):
    """La posición más cercana a u que no cae en ningún tramo ocupado (con margen)."""
    def choca(x): return any(a - margen < x < b + margen for a, b in ocupados)
    if not choca(u): return u
    k = 1
    while k * paso <= rango:
        for s in (1, -1):
            if not choca(u + s * k * paso): return u + s * k * paso
        k += 1
    return u
def eje_pista(lim, u_acc, v_lim):
    """Eje de la pista: la banda perimetral (a 2.5 m de la barda) y, en el acceso, las dos piernas que suben a la mesa de cruce detrás de las plumas.
    Devuelve la poligonal cerrada, empezando en el pie de la pierna oriente (km 0) y dando la vuelta por el oriente."""
    C = meter(lim, PISTA["banda"] / 2); n = len(C); x = PISTA["x_pierna"]; m = PISTA["mesa"]
    i0 = min((i for i in range(n) if (C[i][0] - u_acc) * (C[(i + 1) % n][0] - u_acc) < 0), key=lambda i: C[i][1] + C[(i + 1) % n][1])   # el tramo de la banda que pasa frente al acceso
    a, b = C[i0], C[(i0 + 1) % n]
    pie = (u_acc + x, a[1] + (b[1] - a[1]) * (u_acc + x - a[0]) / (b[0] - a[0]))
    vuelta = [C[(i0 + 1 + k) % n] for k in range(n)] if b[0] > a[0] else [C[(i0 - k) % n] for k in range(n)]     # del extremo oriente del frente al poniente
    esq = vuelta[-1]                                             # la esquina poniente del frente
    return [pie] + vuelta + [(u_acc - x, esq[1] + 3.0), (u_acc - x, v_lim + m), (u_acc + x, v_lim + m)]
def largo_de(P): return sum(math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
def punto_en(P, d):
    """Punto y rumbo a d metros del inicio de la poligonal cerrada P."""
    d %= largo_de(P)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; l = math.dist(a, b)
        if d <= l: t = d / l; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), math.atan2(b[1] - a[1], b[0] - a[0])
        d -= l
