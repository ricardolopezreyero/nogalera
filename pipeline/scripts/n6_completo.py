"""N6 · el modelo completo del fraccionamiento con la geometría real: cada lote con su casa y su fachada, los nogales en su sitio, las luminarias
reales, calles con arroyo de 6 m, guarnición, franja de servicio y banqueta libre, esquinas con radio y rampas, macetones con el nombre de cada
calle en todos los cruces, bulevar, cruces elevados, la pista perimetral continua, parques, club, la entrada (pórtico con el nombre, casetas bajo
marquesina, paseo peatonal, muros de identidad), barda, planta de tratamiento, pozos, transformadores, hidrantes, comercio y las huertas vecinas.
Escribe public/datos/escenas/completo.json (con `rotulos`: los letreros con texto, y `faros`: cada luminaria con su tipo) y lo agrega al índice.
Se corre después de n6_escenas (lo importa): python3 scripts/n6_completo.py"""
import os, sys, json, math
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import n6_escenas as ES
from n6_escenas import Escena, COL, FACH, SEQ, W, PB_D, PA_D, FRENTE, LOTE_W, LOTE_D, girar, guardar, ojo, cam, uv, poly, FC, SV, ARB, LIM, lim, dentro, umin, umax, vmin, vmax
import n6_acceso_calc as ACC, n6_acceso as ACP, n6_marco as M, n6_urbano as U
DAT = ES.DAT
LZ = json.load(open(f"{DAT}/luces.json")); SG = json.load(open(f"{DAT}/servicios.geojson"))
E = Escena("completo"); r = E.rnd
feats = FC["features"]
def capa(c): return [f for f in feats if f["properties"]["capa"] == c]
def caja_de(pts): us = [q[0] for q in pts]; vs = [q[1] for q in pts]; return min(us), max(us), min(vs), max(vs)
V_CALLE, U_CRUCE, U_ACC, V_LIM = M.ejes(FC, uv)       # ejes exactos de las calles, eje del acceso y límite sur
FRENTE_SEG = max(zip(lim[:-1], lim[1:]), key=lambda ab: (ab[1][0] - ab[0][0]) ** 2 if ab[0][1] < V_LIM + 40 and ab[1][1] < V_LIM + 40 else -1)   # el tramo más largo del límite por el sur
(_fa, _fb) = FRENTE_SEG
if _fa[0] > _fb[0]: _fa, _fb = _fb, _fa
ANG_FRENTE = math.atan2(_fb[1] - _fa[1], _fb[0] - _fa[0])
def v_frente(u): return _fa[1] + (_fb[1] - _fa[1]) * (u - _fa[0]) / (_fb[0] - _fa[0])
ZA, ZB, A2, H2, VF = U.Z_ASF, U.Z_BQ, M.A2, M.ROW / 2, M.V_FRANJA
ROT, FAROS = [], []                                    # letreros con texto [texto, x, y, z, ancho, alto, rumbo de la cara, estilo] y luminarias [x, y, z, tipo]
def rot_(txt, x, y, z, ancho, alto, az, estilo): ROT.append([txt, round(x, 3), round(y, 3), round(z, 3), ancho, alto, round(az, 4), estilo])
def coche(cx, cy, rumbo, z0=ZA, color=None):
    """Auto centrado en (cx, cy) viendo hacia `rumbo`, sobre el asfalto."""
    rt = rumbo + math.pi; c, s = math.cos(rt), math.sin(rt); E.auto(cx - (2.2 * c - 0.92 * s), cy - (2.2 * s + 0.92 * c), rt, color, z0=z0)
def monolito(x, y, texto, az, ancho=2.4, alto=0.5, h=0.95, estilo="lugar"):
    """Letrero bajo de un lugar (parque, club, visitas): muro corto de concreto con el nombre, a 20 cm del piso, por sus dos caras."""
    c, s = math.cos(az), math.sin(az); E.caja(x - ancho / 2 - 0.15, y - 0.11, ZB, ancho + 0.3, 0.22, h, "#d9d5cd", "mob", "concreto_liso", rot=az - math.pi / 2, px=x, py=y)
    E.caja(x - ancho / 2 - 0.25, y - 0.2, ZB, ancho + 0.5, 0.4, 0.1, "#b9b3a8", "mob", "concreto_liso", rot=az - math.pi / 2, px=x, py=y)
    for sg in (1, -1): rot_(texto, x + sg * c * 0.125, y + sg * s * 0.125, ZB + 0.24, ancho, alto, az if sg > 0 else az + math.pi, estilo)

# ---------- 1 · el terreno, las calles, las banquetas y la pista ----------
E.suelo(-1500, -1000, 1500, 1000, -0.62, "#d8cdb3")                                   # el valle
E.prisma(lim, -0.62, 0.1, "#79a754", "suelo", "suelo")                                # fondo del terreno: lo poco que se ve entre piezas es verde (liso: sin manojos de pasto)
TRONCOS = [uv(a[0], a[1]) for a in ARB if not a[2]]
T = U.Trazo(E, feats, SG["features"], uv, V_CALLE, U_CRUCE, U_ACC, V_LIM, lim, TRONCOS)
def calle_de_bahia(v): return min((n for n in V_CALLE if n != "Nogal"), key=lambda n: abs(V_CALLE[n] - v))
for f in capa("estacionamiento"):
    if f["properties"].get("lado"):
        b_ = caja_de(poly(f)); s_ = 1 if f["properties"]["lado"] == "sur" else -1; T.bahias.setdefault((calle_de_bahia(b_[2] if s_ > 0 else b_[3]), s_), []).append((b_[0] - 1.0, b_[1] + 1.0))
INFO = dict(calles=T.calles(), macetones_bulevar=T.bulevar(feats))
def boca(x, y): return abs(x - U_ACC) < 19.6 and y < v_frente(x) + 9.0             # la boca del acceso: ahí la banda perimetral la dibuja la entrada
T.banda_perimetral(boca); INFO["jardines"] = T.jardines(); INFO["pista"] = T.pista()
for f in [f for f in SG["features"] if f["properties"].get("capa") == "mesa"]:      # cruces elevados: a nivel de banqueta, con rampas y franjas
    u0, u1, v0, v1 = caja_de(poly(f)); E.caja(u0, v0, ZA, u1 - u0, v1 - v0, ZB - ZA - 0.004, U.C_MESA, "suelo", "adoquin")
    for xx in (u0 - 0.9, u1): E.caja(xx, v0, ZA, 0.9, v1 - v0, 0.07, "#b9b5ac", "suelo", "suelo")
    for k in range(int((v1 - v0) / 1.0)): E.caja(u0 + 0.3, v0 + 0.25 + k * 1.0, ZB - 0.004, u1 - u0 - 0.6, 0.5, 0.004, "#f2f2f2", "suelo", "suelo")
for f in capa("plaza_acceso"): E.prisma(poly(f), -0.5, 0.165, COL["pasto"], "suelo", "suelo")      # las plazas del acceso son jardín (los detalles, en la sección 7)
# estacionamientos. Las bahías de visitas de los parques se entran directo desde el arroyo (la banqueta rodea por detrás de los cajones);
# los del club y el de visitas del acceso son patios a nivel de banqueta. Cajones de 2.5 × 5 m con líneas, topes, un cajón azul y letrero.
ZL = -0.335
for f in capa("estacionamiento"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); lado = f["properties"].get("lado"); n = int((u1 - u0) / 2.5); x0 = (u0 + u1) / 2 - n * 1.25
    if lado:
        s = 1 if lado == "sur" else -1; nl = calle_de_bahia(v0 if s > 0 else v1); g = V_CALLE[nl] + s * A2; fondo = v1 if s > 0 else v0; zp = ZA
        E.caja(u0 - 1.0, min(g, fondo), ZA - 0.05, u1 - u0 + 2.0, abs(fondo - g), 0.05, COL["asfalto"], "suelo", "suelo")
        ya, yb = (fondo, fondo + 1.8) if s > 0 else (fondo - 1.8, fondo); borde = v0 if s > 0 else v1                    # la banqueta pasa por detrás de los cajones
        E.caja(u0 - 2.8, ya, ZA - 0.03, u1 - u0 + 5.6, 1.8, ZB - ZA + 0.03, U.C_BQ, "suelo", "suelo")
        for xa in (u0 - 2.8, u1 + 1.0): E.caja(xa, min(borde, ya), ZA - 0.03, 1.8, abs(yb - borde) if s > 0 else abs(borde - ya), ZB - ZA + 0.03, U.C_BQ, "suelo", "suelo")
        filas = [(v0, s < 0)]
        monolito(u0 - 1.9, (v0 + 0.5) if s > 0 else (v1 - 0.5), "VISITAS", -s * math.pi / 2, 1.3, 0.3, 0.62)
    else:
        zp = ZL; E.caja(u0, v0, -0.5, u1 - u0, v1 - v0, zp + 0.5, COL["cochera"], "suelo", "suelo")
        filas = [(v0, False), (v1 - 5.0, True)] if (v1 - v0) > 15 else [(v0, False)]
    for va, alreves in filas:
        for k in range(n + 1): E.caja(x0 + k * 2.5 - 0.05, va + 0.15, zp + 0.003, 0.1, 4.7, 0.005, "#f4f4f0", "suelo", "suelo")
        for k in range(n):
            E.caja(x0 + k * 2.5 + 0.45, (va + 0.35) if alreves else (va + 4.45), zp, 1.6, 0.2, 0.12, "#b9b5ac", "mob", "concreto_liso")       # tope
            if k == 0: E.caja(x0 + 0.15, va + 0.4, zp + 0.003, 2.2, 4.2, 0.004, "#2f6fb3", "suelo", "suelo"); E.caja(x0 + 0.9, va + 1.6, zp + 0.008, 0.7, 1.4, 0.003, "#f4f4f0", "suelo", "suelo")
            elif r.random() < 0.3: coche(x0 + k * 2.5 + 1.25, va + 2.5, -math.pi / 2 if alreves else math.pi / 2, zp)
        E.caja(x0 - 0.9, va + 2.2, -0.32, 0.08, 0.08, 2.4, COL["poste"], "mob", "metal"); E.caja(x0 - 1.2, va + 2.17, 1.55, 0.68, 0.04, 0.55, "#1f5fa8", "mob", "metal"); E.caja(x0 - 1.02, va + 2.165, 1.65, 0.32, 0.02, 0.36, "#f4f4f0", "mob", "metal")
ca, cb = _fa[0] - 400, _fb[0] + 400                                                        # la calzada José Vasconcelos, paralela al frente
E.caja(ca, v_frente(ca) - 44, -0.52, cb - ca, 28, 0.02, COL["asfalto"], "suelo", "suelo", rot=ANG_FRENTE, px=ca, py=v_frente(ca))
for k in range(int((cb - ca) / 4)): E.caja(ca + k * 4, v_frente(ca) - 30.1, -0.52, 2.0, 0.15, 0.005, "#f0f0f0", "suelo", "suelo", rot=ANG_FRENTE, px=ca, py=v_frente(ca))
for xa_, xb_ in ((ca, U_ACC + ACC.ANCHO[0] - 1.4), (U_ACC + 11.2, cb)):                 # banqueta de la calzada, abierta en la boca del acceso
    E.caja(xa_, v_frente(ca) - 16, -0.47, (xb_ - xa_) / math.cos(ANG_FRENTE), 13, 0.07, COL["banqueta"], "suelo", "suelo", rot=ANG_FRENTE, px=ca, py=v_frente(ca))
for xx in range(int(ca), int(cb), 15):                                                    # arbolado de la calzada: un árbol joven en su cajete cada 15 m, fuera de la boca del acceso
    if -45 < xx - U_ACC < 42: continue                                                     # ni frente a los muros con el nombre
    E.arbol_joven(xx, v_frente(xx) - 4.2, 3.2 + r.random()); E.caja(xx - 0.7, v_frente(xx) - 4.9, -0.4, 1.4, 1.4, 0.012, "#5a4632", "suelo", "tierra")

# ---------- 2 · los lotes: cada uno con su casa, su fachada, cochera, jardín y bardas ----------
BUL_V = (V_CALLE.get("Nogal", 17.0))
n_lotes = 0
for f in capa("lote"):
    p = f["properties"]; pts = poly(f); u0, u1, v0, v1 = caja_de(pts); w, d = u1 - u0, v1 - v0
    calle = p["dir"].rsplit(" ", 1)[0]; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    fach = p["fachada"]; auto = r.random() < 0.35; noche = False
    if calle in U_CRUCE:                                                  # frente a un cruce: la calle está al este o al oeste
        if U_CRUCE[calle] > cu: E.lote(fach, u1, v0, math.pi / 2, noche, auto, w=d, d=w)
        else: E.lote(fach, u0, v1, -math.pi / 2, noche, auto, w=d, d=w)
    else:
        vc = BUL_V if p["frente"] == "bulevar" else V_CALLE.get(calle, v0 - 10)
        if vc > cv: E.lote(fach, u1, v1, math.pi, noche, auto, w=w, d=d)
        else: E.lote(fach, u0, v0, 0.0, noche, auto, w=w, d=d)
    n_lotes += 1

# ---------- 3 · los nogales reales (los que se quedan) y las huertas vecinas ----------
for a in ARB:
    if a[2]: continue
    u, v = uv(a[0], a[1]); E.nogal(u, v, max(0.75, min(1.2, a[3] / 10.0)))
for gi in range(int((umin - 260) / 12.62), int((umax + 260) / 12.62)):
    for gj in range(int((vmin - 200) / 12.62), int((vmax + 200) / 12.62)):
        x, y = gi * 12.62 + 3.0, gj * 12.62 + 1.0
        if dentro(x, y) or (v_frente(x) - 55 < y < v_frente(x) + 3) or (abs(x - U_ACC) < 70 and y < v_frente(x) + 3): continue
        if r.random() < 0.74: E.nogal(x, y, 0.85 + r.random() * 0.3, simple=True)

# ---------- 4 · luminarias reales (de luces.json; cada una queda también en FAROS con su tipo, para el charco de luz y el halo de noche) ----------
TIPOS = LZ["tipos"]
def hacia_calle(u, v):
    """Vector unitario hacia el eje de calle más cercano (para que el brazo del arbotante apunte al arroyo)."""
    mejor = (1e9, (0, 1))
    for vc in V_CALLE.values(): mejor = min(mejor, (abs(vc - v), (0, 1 if vc > v else -1)))
    for uc in U_CRUCE.values(): mejor = min(mejor, (abs(uc - u), (1 if uc > u else -1, 0)))
    return mejor[1]
def arbot(u, v, h, brazo, dir_, poste=True, tipo="calle"):
    """Arbotante: poste y brazo hacia dir_ (dx, dy), con la luminaria en la punta."""
    dx, dy = dir_; ang = math.atan2(dy, dx)
    if poste: E.cil(u, v, 0.08, -0.32, h, COL["poste"], "luz", n=6); E.cil(u, v, 0.13, -0.32, 0.5, COL["poste"], "luz", n=6)
    E.caja(u, v - 0.05, h - 0.1, brazo, 0.1, 0.1, COL["poste"], "luz", rot=ang, px=u, py=v)
    E.caja(u + brazo - 0.3, v - 0.15, h - 0.25, 0.6, 0.3, 0.15, "#e6e6e6", "luz", rot=ang, px=u, py=v)
    FAROS.append([round(u + dx * brazo, 2), round(v + dy * brazo, 2), round(h - 0.25, 2), tipo])
for lon, lat, ti, clave, desc in LZ["p"]:
    u, v = uv(lon, lat); t = TIPOS[ti]
    if t == "calle": arbot(u, v, 6.0, 1.3, hacia_calle(u, v))
    elif t == "bulevar": arbot(u, v, 8.0, 1.4, (0, 1), tipo="bulevar"); arbot(u, v, 8.0, 1.4, (0, -1), poste=False, tipo="bulevar")
    elif t == "acceso":
        if "isla" in desc: arbot(u, v, 9.0, 1.6, (1, 0), tipo="acceso"); arbot(u, v, 9.0, 1.6, (-1, 0), poste=False, tipo="acceso")
        else: arbot(u, v, 9.0, 1.6, (1, 0) if u < U_ACC else (-1, 0), tipo="acceso")
    elif t == "peatonal": E.farol(u, v, 3.5); FAROS.append([round(u, 2), round(v, 2), 3.3, t])
    elif t == "baliza":
        E.cil(u, v, 0.07, -0.32, 0.9, COL["poste"], "luz", n=6); E.caja(u - 0.09, v - 0.09, 0.42, 0.18, 0.18, 0.14, "#eaeaea", "luz"); FAROS.append([round(u, 2), round(v, 2), 0.5, t])
    elif t == "nogal": E.caja(u - 0.1, v - 0.1, -0.32, 0.2, 0.2, 0.18, "#333333", "luz"); FAROS.append([round(u, 2), round(v, 2), 0.0, t])
    elif t == "estac": E.arbotante(u, v, 6.0, 1.0, 1); FAROS.append([round(u + 1.0, 2), round(v, 2), 5.75, t])
    elif t == "cancha": E.cil(u, v, 0.1, -0.32, 6.0, COL["poste"], "luz", n=6); E.caja(u - 0.3, v - 0.2, 5.6, 0.6, 0.4, 0.3, "#333333", "luz"); FAROS.append([round(u, 2), round(v, 2), 5.6, t])
    elif t == "letrero": E.caja(u - 0.18, v - 0.1, -0.32, 0.36, 0.2, 0.16, "#333333", "luz"); FAROS.append([round(u, 2), round(v, 2), 0.1, t])
    elif t == "caseta": FAROS.append([round(u, 2), round(v, 2), 4.3, t])

# ---------- 5 · parques: bordo, senderos, pérgola, bancas, juegos, botes ----------
for f in capa("parque"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    hoyos = [caja_de(poly(g)) for g in capa("estacionamiento") if g["properties"].get("lado") and f["properties"]["nombre"] in g["properties"]["nombre"]]      # las bahías: ahí no hay pasto
    sur = next((h for h in hoyos if h[2] < cv), None); nor = next((h for h in hoyos if h[2] > cv), None); ys, yn = (v0 + 7.0) if sur else v0, (v1 - 7.0) if nor else v1
    E.caja(u0, ys, -0.5, u1 - u0, yn - ys, 0.155, COL["pasto"], "suelo", "suelo")
    if sur: E.caja(u0, v0, -0.5, sur[0] - 2.8 - u0, 7.0, 0.155, COL["pasto"], "suelo", "suelo"); E.caja(sur[1] + 2.8, v0, -0.5, u1 - sur[1] - 2.8, 7.0, 0.155, COL["pasto"], "suelo", "suelo")
    if nor: E.caja(u0, v1 - 7.0, -0.5, nor[0] - 2.8 - u0, 7.0, 0.155, COL["pasto"], "suelo", "suelo"); E.caja(nor[1] + 2.8, v1 - 7.0, -0.5, u1 - nor[1] - 2.8, 7.0, 0.155, COL["pasto"], "suelo", "suelo")
    for k in range(int(ys), int(yn) - 4, 8): E.suelo(u0 + 0.8, k, u1 - 0.8, k + 4, -0.3435, COL["pasto2"])                   # franjas de podado
    E.suelo(cu - 1.2, ys, cu + 1.2, yn, -0.34, COL["andador"]); E.suelo(u0, cv - 1.2, u1, cv + 1.2, -0.34, COL["andador"])       # cruz de andadores
    rr = min(u1 - u0, v1 - v0) / 2 - 4
    for a in range(0, 360, 5):
        t = math.radians(a); E.caja(cu + rr * math.cos(t) - 1.3, cv + rr * math.sin(t) - 1.0, -0.34, 2.6, 2.0, 0.02, COL["andador"], "suelo", "suelo", rot=t + math.pi / 2, px=cu + rr * math.cos(t), py=cv + rr * math.sin(t))
    E.pergola(cu - 5, cv + 6, 10, 5, 2.9); E.suelo(cu - 5.5, cv + 5.5, cu + 5.5, cv + 11.5, -0.33, COL["andador"])
    for xx in (cu - 3.5, cu + 0.5): E.caja(xx, cv + 7.5, -0.34, 1.8, 0.8, 0.75, COL["madera"], "mob"); E.caja(xx, cv + 6.8, -0.34, 1.8, 0.4, 0.45, COL["madera"], "mob")
    for k in range(8):
        t = math.radians(k * 45 + 20); E.banca(cu + (rr + 1.6) * math.cos(t), cv + (rr + 1.6) * math.sin(t), t + math.pi / 2)
    for k in range(4):
        t = math.radians(k * 90 + 65); E.cil(cu + (rr + 2.2) * math.cos(t), cv + (rr + 2.2) * math.sin(t), 0.3, -0.34, 0.9, "#4a4a4a", "mob", n=6)
    nomb = f["properties"].get("nombre", "")
    E.juegos(u1 - 24, v0 + 7)                                                             # juegos de colores
    if "Quetzal" in nomb:                                                                 # el parque de los niños: tres juegos más bajo malla sombra, arenero, columpios y trampolín
        E.juegos(u0 + 14, v0 + 8); E.juegos(u0 + 34, v0 + 8); E.juegos(u0 + 24, v1 - 20); E.malla_sombra(u0 + 9, v0 + 6.5, 36, 12, 4.8)
        E.caja(u0 + 50, v0 + 8, -0.36, 9, 7, 0.14, "#b9b3a8", "suelo"); E.caja(u0 + 50.3, v0 + 8.3, -0.34, 8.4, 6.4, 0.14, COL["arena"], "suelo", "suelo")
        for k in range(3): E.columpio_patio(u0 + 12 + k * 6, v1 - 12)
        E.trampolin(u0 + 40, v1 - 14); E.trampolin(u0 + 46, v1 - 14)
        for k in range(8): E.persona(u0 + 12 + r.random() * 44, v0 + 8 + r.random() * 9, r.choice([1.0, 1.1, 1.2, 1.3]), r.choice(["#ffd166", "#ef476f", "#118ab2", "#06d6a0"]))
        for k in range(4): E.banca(u0 + 12 + k * 11, v0 + 21, 0.0)
    elif "Loro" in nomb:                                                                  # el deportivo: segunda cancha, gimnasio al aire libre y ciclopista
        E.cancha_basquet(u1 - 62, v0 + 8)
        for k in range(6): E.aparato_ejercicio(u0 + 10 + k * 3.2, v0 + 9, 0.0)
        E.caja(u0 + 8, v0 + 7, -0.35, 22, 5, 0.01, "#c96f4a", "suelo", "suelo")
        for k in range(3): E.bicicleta(cu + 12 + k * 1.2, v0 + 7.5, 0.3); E.persona(u1 - 58 + k * 9, v0 + 12 + k * 3, 1.75)
    E.flores(cu - 6, cv + 12, 12, 1.2, 14); E.flores(cu - 6, cv + 4.2, 12, 1.0, 12)      # jardineras de flores junto a la pérgola
    for k in range(10): E.persona(u0 + 3 + r.random() * (u1 - u0 - 6), v0 + 3 + r.random() * (v1 - v0 - 6), r.choice([1.7, 1.75, 1.65, 1.2, 1.0]))
    for k in range(3): E.perro(u0 + 5 + r.random() * (u1 - u0 - 10), v0 + 5 + r.random() * (v1 - v0 - 10))
    E.persona(u1 - 20, v0 + 4, 1.0, "#ffd166"); E.persona(u1 - 12, v0 + 9, 1.1, "#118ab2"); E.persona(u1 - 16, v0 + 12.5, 1.7, "#9b2226")   # niños en los juegos y una mamá
    for k in range(6): E.arbusto(u0 + 2 + r.random() * 38, v0 + 2 + r.random() * 3, 0.6, 0.6); E.arbusto(u1 - 2 - r.random() * 38, v1 - 5 + r.random() * 3, 0.6, 0.6)

# ---------- 6 · el club: salón con oficinas, gimnasio, canchas, plaza ----------
for f in capa("comunal"): E.prisma(poly(f), -0.5, 0.155, COL["pasto2"], "suelo", "suelo")
def edificio(u0, u1, v0, v1, niveles, color, vidrio_frente=True, frente="sur"):
    h = 3.6 * niveles
    E.caja(u0, v0, -0.3, u1 - u0, v1 - v0, h, color, "edif")
    E.caja(u0 - 0.8, v0 - 0.8, h - 0.1, u1 - u0 + 1.6, v1 - v0 + 1.6, 0.4, COL["losa"], "edif")           # losa que vuela
    for k in range(niveles):                                                                               # ventanal corrido en cada nivel, frente y fondo
        z = -0.3 + k * 3.6 + 0.8
        E.caja(u0 + 0.6, v0 - 0.08, z, u1 - u0 - 1.2, 0.1, 2.3, COL["vidrio"], "edif"); E.caja(u0 + 0.6, v1 - 0.02, z, u1 - u0 - 1.2, 0.1, 2.3, COL["vidrio"], "edif")
        for xx in range(int(u0 + 0.6), int(u1 - 0.6), 3): E.caja(xx, v0 - 0.1, z, 0.08, 0.14, 2.3, COL["marco"], "edif"); E.caja(xx, v1 - 0.04, z, 0.08, 0.14, 2.3, COL["marco"], "edif")
        E.caja(u0 + 0.6, v0 - 0.12, z + 2.3, u1 - u0 - 1.2, 0.2, 0.3, COL["losa"], "edif")                 # dintel / cortasol
    for xx in range(int(u0) + 2, int(u1) - 1, 6): E.caja(xx, v0 - 3.2, -0.3, 0.4, 0.4, h - 0.2, COL["losa"], "edif")   # columnas del pórtico del frente
    E.caja(u0, v0 - 3.4, h - 0.5, u1 - u0, 3.4, 0.3, COL["losa"], "edif")                                   # techo del pórtico
    E.suelo(u0 - 1, v0 - 4, u1 + 1, v0, -0.33, COL["andador"])
    E.caja(u0 + 2, v0 + 2, h - 0.1, 2.2, 1.0, 0.7, "#d8d8d8", "edif"); E.caja(u0 + 5, v0 + 2, h - 0.1, 2.2, 1.0, 0.7, "#d8d8d8", "edif")   # equipos en azotea
for f in capa("salon"):
    u0, u1, v0, v1 = caja_de(poly(f)); edificio(u0, u1, v0, v1, 2, "#e4d9c6")
    if "Gimnasio" in f["properties"]["nombre"]:
        for k in range(10): E.caja(u0 + 2 + k * 3, v1 + 0.05, 0.4, 1.0, 0.12, 6.4, COL["madera"], "edif")   # lamas de madera en el fondo del gimnasio
for f in capa("tenis"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); E.prisma(pts, -0.3, 0.05, COL["cancha"], "suelo", "suelo")
    for xx, yy, ww, dd in ((u0, v0, 0.06, v1 - v0), (u1 - 0.06, v0, 0.06, v1 - v0), (u0, v0, u1 - u0, 0.06), (u0, v1 - 0.06, u1 - u0, 0.06)): E.caja(xx, yy, -0.3, ww, dd, 4.0, "#3a3a3a90", "mob")
    E.caja(u0 + 1, (v0 + v1) / 2 - 0.05, -0.3, u1 - u0 - 2, 0.1, 0.9, "#2a2a2a", "mob")
    for yy in (v0 + 1.5, v1 - 1.5, (v0 + v1) / 2): E.caja(u0 + 1, yy, -0.25, u1 - u0 - 2, 0.05, 0.005, COL["cancha_l"], "suelo", "suelo")
for f in capa("padel"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); E.prisma(pts, -0.3, 0.05, "#2f7a5c", "suelo", "suelo")
    for xx, yy, ww, dd in ((u0, v0, 0.06, v1 - v0), (u1 - 0.06, v0, 0.06, v1 - v0), (u0, v0, u1 - u0, 0.06), (u0, v1 - 0.06, u1 - u0, 0.06)): E.caja(xx, yy, -0.3, ww, dd, 3.0, "#bcd9e866", "mob")
    E.caja(u0 + 0.5, (v0 + v1) / 2 - 0.04, -0.3, u1 - u0 - 1, 0.08, 0.9, "#2a2a2a", "mob")
for f in capa("comunal"):                                                                 # plaza del club: pérgolas, bancas, macetones
    u0, u1, v0, v1 = caja_de(poly(f)); cu = (u0 + u1) / 2
    E.suelo(u0 + 4, v1 - 30, u1 - 4, v1 - 22, -0.33, COL["andador"])
    for k in range(4): E.pergola(u0 + 8 + k * (u1 - u0 - 16) / 3, v1 - 29, 6, 4, 2.9)
    for k in range(6): E.banca(u0 + 6 + k * (u1 - u0 - 12) / 5, v1 - 23.5, 0.0); E.cil(u0 + 7 + k * (u1 - u0 - 12) / 5, v1 - 21.5, 0.5, -0.34, 0.6, "#b59a79", "mob", n=8); E.arbusto(u0 + 7 + k * (u1 - u0 - 12) / 5, v1 - 21.5, 0.4, 0.7)
    for k in range(5): E.arbolito(u0 + 10 + k * (u1 - u0 - 20) / 4, v1 - 16, 3.2)

# ---------- 7 · la entrada: pórtico con el nombre, muros de identidad, carriles señalados, casetas bajo marquesina, paseo peatonal y mesa de la pista ----------
# Se dibuja en metros desde el eje del acceso (x) y el lindero (y) y se pasa al sitio. De poniente a oriente: pista, franja, 2 carriles de salida,
# isla, 2 de residentes, isla, 2 de visitas, franja, paseo peatonal de 3.1 m, seto, pista, estacionamiento de visitas.
A = Escena("acc"); A.rnd = r; RA, FA = [], []; X0, X1 = ACC.ANCHO; XL = 11.2; CV = ACC.CASETA_V; PV, PH = ACP.PORTICO_V, ACP.PORTICO_H; MESA, XP = M.PISTA["mesa"], M.PISTA["x_pierna"]
PX0, PX1 = 11.9, 15.0                                                               # el paseo peatonal
CANT, ACERO_O, MAD = "#d6c6a4", "#33363a", "#8a5a2c"
def rA(txt, x, y, z, ancho, alto, az, estilo): RA.append([txt, x, y, z, ancho, alto, az, estilo])
# piso: carriles desde la calzada hasta después de la mesa, y el embudo hacia la calle Garza
A.caja(X0, 0, ZA - 0.05, XL - X0, 71.5, 0.05, COL["asfalto"], "suelo", "suelo"); A.caja(X0 - 1.4, -17.5, -0.53, XL - X0 + 1.4, 17.5, 0.045, COL["asfalto"], "suelo", "suelo")
A.prisma([(X0, 71.5), (XL, 71.5), (A2, 85.17), (-A2, 85.17)], ZA - 0.05, 0.05, COL["asfalto"], "suelo", "suelo")
A.prisma([(X0 - 2.5, 71.5), (X0, 71.5), (-A2, 85.17), (-H2, 85.17)], ZA - 0.03, ZB - ZA + 0.03, U.C_BQ, "suelo", "suelo")               # banqueta poniente del embudo
A.prisma([(XL, 71.5), (PX1, 71.5), (H2, 85.17), (A2, 85.17)], ZA - 0.03, ZB - ZA + 0.03, U.C_BQ, "suelo", "suelo")                     # y la oriente: el paseo sigue hasta Encino
A.caja(X0 - 1.4, 0, ZA - 0.03, 1.4, 71.5, ZB - ZA + 0.03, U.C_BQ, "suelo", "suelo"); A.caja(X0 - 0.15, 0, ZB, 0.15, 71.5, 0.006, U.C_GUARN, "suelo", "suelo")    # franja poniente con guarnición
A.caja(XL, -3, ZA - 0.03, PX0 - XL, 74.5, ZB - ZA + 0.03, U.C_FRANJA, "suelo", "adoquin"); A.caja(XL, -3, ZB, 0.15, 74.5, 0.006, U.C_GUARN, "suelo", "suelo")   # franja oriente (postes, bolardos, arbolitos)
A.caja(PX0, -3, ZA - 0.03, PX1 - PX0, 74.5, ZB - ZA + 0.03, "#dad7d0", "suelo", "adoquin")                                           # el paseo: adoquín claro
for xx in (PX0, PX1 - 0.25): A.caja(xx, -3, ZB, 0.25, 74.5, 0.005, "#a79c8b", "suelo", "adoquin")                                    # con cenefas
k = 3.0
while k < 70: A.caja(PX0 + 0.25, k, ZB, PX1 - PX0 - 0.5, 0.2, 0.005, "#a79c8b", "suelo", "adoquin"); k += 6.0
A.caja(PX1, 0.4, -0.5, 0.6, 71.1, 0.17, COL["pasto"], "suelo", "suelo")                                                               # jardinera entre el paseo y la pista
# rayas de carril, flechas y el nombre de cada carril pintado en el piso
for n_, a, b, t in ACC.CARRILES:
    if t in ("isla", "peaton"): continue
    for k in range(int(58 / 6)): A.caja(b - 0.06, 2 + k * 6, ZA + 0.004, 0.1, 3, 0.005, "#f0f0f0", "suelo", "suelo")
    cx = (a + b) / 2; sale = t == "sale"
    for yy in (16, 46):
        sg = -1 if sale else 1; A.caja(cx - 0.09, yy - 1.3, ZA + 0.004, 0.18, 2.0, 0.005, "#f0f0f0", "suelo", "suelo"); A.prisma([(cx - 0.42, yy + sg * 0.6), (cx + 0.42, yy + sg * 0.6), (cx, yy + sg * 1.7)], ZA + 0.004, 0.005, "#f0f0f0", "suelo", "suelo")
    A.caja(a + 0.3, CV - 3.2, ZA + 0.004, b - a - 0.6, 0.4, 0.005, "#f0f0f0", "suelo", "suelo")                                       # raya de alto antes de la pluma
    if not sale: rA("VISITAS" if "visitas" in n_ else "RESIDENTES", cx, 27.0, ZA + 0.012, 2.9, 0.9, math.pi / 2, "piso")
    else: rA("SALIDA", cx, 44.0, ZA + 0.012, 2.6, 0.9, -math.pi / 2, "piso")
A.caja(X0, 0.2, ZA + 0.004, 6.9, 0.3, 0.005, "#f0f0f0", "suelo", "suelo"); rA("ALTO", (X0 - 7.0) / 2 - 0.0, 2.6, ZA + 0.012, 2.6, 1.0, -math.pi / 2, "piso")      # la salida a la calzada
# islas: jardineras con flores y arbustos recortados; nariz con bolardo reflejante; hueco de retorno con cruce peatonal al súper
for n_, a, b, t in ACC.CARRILES:
    if t != "isla": continue
    for y0, y1 in ((ACC.ISLA_V0, ACC.RETORNO[0]), (ACC.RETORNO[1], CV + 5.8)):
        A.caja(a, y0, ZA - 0.03, b - a, y1 - y0, ZB - ZA + 0.03, U.C_GUARN, "suelo", "suelo"); A.caja(a + 0.18, y0 + 0.18, ZB, b - a - 0.36, min(y1, CV - 3.6) - y0 - 0.36, 0.03, "#5a4632", "suelo", "tierra")
        A.cil((a + b) / 2, y0, (b - a) / 2, ZA - 0.03, ZB - ZA + 0.03, U.C_GUARN, "suelo", n=12); A.cil((a + b) / 2, y1, (b - a) / 2, ZA - 0.03, ZB - ZA + 0.03, U.C_GUARN, "suelo", n=12)
        A.bolardo((a + b) / 2, y0 - 0.2, 1.0, "#f1d35a"); yy = y0 + 1.2
        while yy < min(y1, CV - 4.2) - 0.8:
            A.arbusto_bola((a + b) / 2, yy, 0.38) if int(yy) % 3 else A.agave((a + b) / 2, yy, 0.45); A.flores(a + 0.3, yy + 0.5, b - a - 0.6, 0.9, 5); yy += 1.9
A.cruce_peatonal(XL, 36.6, 2.8, math.pi / 2, XL - X0); A.caja(XL, 36.4, ZA - 0.03, PX0 - XL, 3.2, ZB - ZA + 0.034, "#e2c044", "suelo", "suelo")    # cebra por el hueco de las islas, con refugio
for xx in (-5.5, 3.6): A.bolardo(xx - 0.9, 38.0, 0.9, "#f1d35a"); A.bolardo(xx + 0.9, 38.0, 0.9, "#f1d35a")
# casetas y marquesina: una losa de 27 × 10.5 m que cubre las plumas y las dos casetas, con plafón de madera y el nombre de cada carril
for n_, a, b, t in ACC.CARRILES:
    if t == "isla":
        w = b - a - 0.5; A.caja(a + 0.25, CV - 2.7, ZB, w, 5.1, 3.0, CANT, "edif", "cantera"); A.caja(a + 0.2, CV - 2.0, ZB + 0.95, w + 0.1, 3.7, 1.35, COL["vidrio"], "edif"); A.caja(a + 0.15, CV - 2.8, ZB + 3.0, w + 0.2, 5.3, 0.18, ACERO_O, "edif", "metal")
        for yy in (CV - 4.6, CV + 4.4): A.caja((a + b) / 2 - 0.2, yy, ZB, 0.4, 0.4, 5.05, ACERO_O, "edif", "metal")             # columnas de la marquesina
    elif t != "peaton":                                                                                                          # pluma con banda roja y su poste
        A.caja(a + 0.25, CV - 0.15, ZA, 0.3, 0.3, 1.25, ACERO_O, "edif", "metal"); A.caja(a + 0.35, CV - 0.05, ZA + 1.05, b - a - 0.7, 0.1, 0.1, "#f4f4f0", "edif")
        for k in range(3): A.caja(a + 0.7 + k * 0.9, CV - 0.06, ZA + 1.04, 0.4, 0.12, 0.12, "#c8102e", "edif")
MQ0, MQ1 = CV - 5.4, CV + 5.2
A.caja(X0 - 1.4, MQ0, ZB + 5.05, XL - X0 + 2.1, MQ1 - MQ0, 0.5, ACERO_O, "edif", "metal"); A.caja(X0 - 1.2, MQ0 + 0.2, ZB + 4.97, XL - X0 + 1.7, MQ1 - MQ0 - 0.4, 0.08, MAD, "edif", "madera")
for xx in (X0 - 1.2, XL + 0.3): A.caja(xx, CV - 0.25, ZB, 0.5, 0.5, 5.05, ACERO_O, "edif", "metal")
k = X0 - 0.6
while k < XL: A.caja(k, MQ0 + 0.5, ZB + 4.93, 0.12, MQ1 - MQ0 - 1.0, 0.045, "#fff1cc", "edif", "luz"); k += 3.3                    # líneas de luz en el plafón
for cx, txt in ((-10.5, "SALIDA"), (-0.7, "RESIDENTES"), (7.9, "VISITAS")): rA(txt, cx, MQ0 - 0.02, ZB + 5.1, 5.6, 0.4, -math.pi / 2, "carril")
for cx, txt in ((-12.25, "VISITAS"), (-8.75, "RESIDENTES")): rA(txt, cx, MQ1 + 0.02, ZB + 5.1, 3.2, 0.36, math.pi / 2, "carril")
# el pórtico: dos hojas de cantera de 8.4 m y una trabe de 30 m con el nombre; libra 5.5 m sobre los carriles y cubre también el paseo
for xx in (X0 - 0.9, PX1): A.caja(xx, PV - 1.7, ZB, 0.6, 3.4, 9.3, CANT, "edif", "cantera"); A.caja(xx - 0.06, PV - 1.76, ZB, 0.72, 3.52, 0.5, "#bda98a", "edif", "cantera")
A.caja(X0 - 0.9, PV - 0.8, ZB + PH + 0.32, PX1 + 0.6 - X0 + 0.9, 1.6, 2.1, ACERO_O, "edif", "metal")
for yy in (PV - 0.84, PV + 0.8): A.caja(X0 - 0.3, yy, ZB + PH + 0.5, PX1 - X0 + 0.3, 0.04, 1.75, "#9a6a3a", "edif", "madera")                 # las dos caras de la trabe, forradas de madera
k = X0 - 0.2
while k < PX1 - 0.1: A.caja(k, PV - 0.7, ZB + PH + 0.2, 0.14, 1.4, 0.12, MAD, "edif", "madera"); k += 0.42                           # plafón de lamas de madera
A.caja(X0 - 0.2, PV - 0.05, ZB + PH + 0.16, PX1 - X0 + 0.2, 0.1, 0.04, "#fff1cc", "edif", "luz")                                    # línea de luz bajo la trabe
rA("LA NOGALERA", -1.4, PV - 0.86, ZB + PH + 0.72, 19.0, 1.35, -math.pi / 2, "letras"); rA("VUELVE PRONTO", -10.5, PV + 0.86, ZB + PH + 0.95, 7.5, 0.7, math.pi / 2, "letras")
for xx in (-12.0, 9.0): A.caja(xx, PV - 0.2, ZB + PH + 0.05, 0.25, 0.25, 0.25, "#f0f0f0", "edif")                                  # cámaras
# muros de identidad sobre el lindero: cantera de 3.4 m con el nombre en letras de 1.3 m (oriente, hacia la calzada) y reja con pilastras después
MU = dict(rot=ANG_FRENTE, px=0.0, py=0.0)
A.caja(PX1 + 0.6, -0.2, ZB, 21.4, 0.4, 3.4, CANT, "edif", "cantera", **MU); A.caja(PX1 + 0.6, -0.26, ZB + 3.4, 21.4, 0.52, 0.14, "#55534f", "edif", "concreto_liso", **MU)
A.caja(PX1 + 0.6, -1.5, -0.5, 21.4, 1.3, 0.3, "#5a4632", "suelo", "tierra", **MU)                                                 # jardinera al pie del muro, del lado de la calle
for k in range(11): px, py = girar([(PX1 + 1.6 + k * 2.0, -0.85)], ANG_FRENTE, 0, 0)[0]; (A.agave(px, py, 0.5) if k % 3 == 0 else A.arbusto_bola(px, py, 0.4)); A.flores(px + 0.5, py - 0.3, 1.0, 0.6, 5)
(lx, ly), = girar([(PX1 + 11.3, -0.23)], ANG_FRENTE, 0, 0); rA("LA NOGALERA", lx, ly, ZB + 1.05, 15.5, 1.3, -math.pi / 2 + ANG_FRENTE, "letras")
x = PX1 + 22.0
while x < 56: A.caja(x, -0.1, ZB, 0.5, 0.5, 3.2, CANT, "edif", "cantera", **MU); A.caja(x + 0.5, -0.1, ZB, 3.5, 0.2, 0.8, "#e4d9c6", "edif", **MU); A.caja(x + 0.5, -0.04, ZB + 2.9, 3.5, 0.08, 0.08, COL["poste"], "edif", "metal", **MU); x += 4.0
x = PX1 + 22.6
while x < 56:
    if (x - PX1 - 22.0) % 4.0 > 0.55: A.caja(x, -0.02, ZB + 0.8, 0.04, 0.05, 2.15, COL["poste"], "edif", "metal", **MU)
    x += 0.18
A.caja(X0 - 4.6, -0.2, ZB, 3.7, 0.4, 3.4, CANT, "edif", "cantera"); A.caja(X0 - 4.6, -0.26, ZB + 3.4, 3.7, 0.52, 0.14, "#55534f", "edif", "concreto_liso")     # del pórtico a la esquina poniente
for k in range(3): A.asta(40.0 + k * 2.6, -1.7, 9.5 - k * 0.8, ["#006847", "#f4f4f4", "#ce1126"][k])
# el paseo peatonal: tótem de bienvenida, arbolitos y bolardos en su franja, seto bajo, puerta peatonal techada, bancas y botes
A.caja(PX1 + 0.05, 1.0, ZB, 0.5, 1.6, 1.3, CANT, "edif", "cantera"); rA("BIENVENIDO", PX1 + 0.04, 1.8, ZB + 0.72, 1.4, 0.26, math.pi, "lugar"); rA("PASEO DE ENTRADA", PX1 + 0.04, 1.8, ZB + 0.34, 1.4, 0.2, math.pi, "calle")
for k in range(8):
    yy = 11.0 + k * 7.0
    if not (14 < yy < 22 or 35 < yy < 41 or CV - 6 < yy < CV + 6): A.arbolito(XL + 0.4, yy, 3.4)
k = 2.0
while k < 70:
    if not (14.5 < k < 21.5 or 36 < k < 40): A.bolardo(XL + 0.38, k, 0.8)
    if not (14.0 < k < 22.0 or CV - 3 < k < CV + 3 or MESA - 2.5 < k): A.seto(PX1 + 0.55, k, 2.0, math.pi / 2, 0.55)
    k += 2.0
for yy in (9.5, 30.0, 47.0): A.banca(PX1 - 0.55, yy + 1.8, -math.pi / 2); A.bote(PX1 - 0.4, yy - 0.6)
GY = CV - 1.6                                                                                                                      # puerta peatonal: marco techado con torniquete e interfón
for xx in (PX0 - 0.1, PX1 - 0.15): A.caja(xx, GY, ZB, 0.25, 3.2, 2.9, ACERO_O, "edif", "metal")
A.caja(PX0 - 0.5, GY - 0.5, ZB + 2.9, PX1 - PX0 + 1.0, 4.2, 0.22, ACERO_O, "edif", "metal"); A.caja(PX0 - 0.3, GY - 0.3, ZB + 2.84, PX1 - PX0 + 0.6, 3.8, 0.06, MAD, "edif", "madera")
A.caja(PX0 + 0.2, GY + 1.5, ZB, 1.2, 0.08, 1.15, COL["acero"], "edif", "acero"); A.caja(PX0 + 1.75, GY + 1.5, ZB, 1.15, 0.08, 1.15, COL["acero"], "edif", "acero"); A.caja(PX0 + 1.45, GY + 1.35, ZB, 0.25, 0.35, 1.25, ACERO_O, "edif", "metal")
rA("ENTRADA PEATONAL", (PX0 + PX1) / 2, GY - 0.52, ZB + 2.92, 3.4, 0.2, -math.pi / 2, "carril"); A.caja(PX0 + 0.3, GY + 0.6, ZB + 2.8, PX1 - PX0 - 0.6, 0.1, 0.04, "#fff1cc", "edif", "luz")
# entrada del estacionamiento de visitas: cruza el paseo y la pista a nivel de banqueta (el peatón y el corredor tienen el paso)
A.caja(XL, 15.0, ZA - 0.03, 18.9 - XL, 6.0, ZB - ZA + 0.026, U.C_MESA, "suelo", "adoquin"); A.caja(XL - 0.9, 15.0, ZA, 0.9, 6.0, 0.07, "#b9b5ac", "suelo", "suelo")
for yy in (15.0, 20.7): A.caja(XL, yy, ZB + 0.006, 18.9 - XL, 0.3, 0.004, "#e2c044", "suelo", "suelo")
A.caja(XL + 0.1, 13.2, ZB, 0.5, 1.5, 0.9, "#d9d5cd", "mob", "concreto_liso"); rA("VISITAS", XL + 0.09, 13.95, ZB + 0.3, 1.3, 0.34, math.pi, "lugar"); rA("ESTACIONAMIENTO", XL + 0.09, 13.95, ZB + 0.12, 1.3, 0.16, math.pi, "calle")
# la mesa donde la pista cruza los carriles, detrás de las plumas: a nivel de banqueta, con rampas, cebra y bolardos
A.caja(X0, MESA - 2.2, ZA, XL - X0, 4.4, ZB - ZA - 0.004, U.C_MESA, "suelo", "adoquin")
for yy in (MESA - 3.1, MESA + 2.2): A.caja(X0, yy, ZA, XL - X0, 0.9, 0.07, "#b9b5ac", "suelo", "suelo")
for k in range(int((XL - X0) / 1.2)): A.caja(X0 + 0.3 + k * 1.2, MESA - 2.1, ZB - 0.004, 0.6, 0.5, 0.004, "#f2f2f2", "suelo", "suelo"); A.caja(X0 + 0.3 + k * 1.2, MESA + 1.6, ZB - 0.004, 0.6, 0.5, 0.004, "#f2f2f2", "suelo", "suelo")
for xx in (X0 - 0.5, XL + 0.35):
    for dy in (-2.4, 2.4): A.bolardo(xx, MESA + dy, 0.9, "#f1d35a")
rA("CEDA EL PASO A LA PISTA", -1.4, MESA - 5.2, ZA + 0.012, 9.0, 0.8, math.pi / 2, "piso")
# jardines de las plazas: macizos de flores junto al paseo y la pista, setos que tapan los autos de visitas y bancas bajo los nogales
for yy in (24.0, 32.0, 44.0, 52.0): A.flores(XP + 2.2, yy, 5.0, 2.2, 22); A.arbusto(XP + 8.0, yy + 1.0, 0.6, 0.8)
for yy in (9.0, 17.0, 25.0, 62.0): A.flores(-XP - 5.6, yy, 3.6, 2.2, 18); A.arbusto(-XP - 6.4, yy + 3.0, 0.6, 0.8)
VL = v_frente(U_ACC)
for p in A.P: E.P.append([[[x + U_ACC, y + VL] for x, y in p[0]], p[1], p[2], p[3], p[4], p[5]])
for t in RA: rot_(t[0], t[1] + U_ACC, t[2] + VL, *t[3:])
# el nombre también en el muro poniente (el lindero diagonal), para quien llega por la calzada desde el poniente
esq = min(lim[:-1], key=lambda p: math.hypot(p[0] - (U_ACC - 19.6), p[1] - V_LIM)); i_ = lim.index(esq); otro = lim[i_ + 1]
dx_, dy_ = (otro[0] - esq[0]) / math.dist(esq, otro), (otro[1] - esq[1]) / math.dist(esq, otro); nx_, ny_ = dy_, -dx_
if nx_ * (0 - esq[0]) + ny_ * (0 - esq[1]) > 0: nx_, ny_ = -nx_, -ny_                                                             # hacia afuera del terreno
ang_ = math.atan2(dy_, dx_); bx_, by_ = esq[0] + dx_ * 3.0, esq[1] + dy_ * 3.0
E.caja(bx_, by_ - 0.22, ZB, 20.0, 0.44, 3.4, CANT, "edif", "cantera", rot=ang_, px=bx_, py=by_); E.caja(bx_, by_ - 0.28, ZB + 3.4, 20.0, 0.56, 0.14, "#55534f", "edif", "concreto_liso", rot=ang_, px=bx_, py=by_)
rot_("LA NOGALERA", esq[0] + dx_ * 13.0 + nx_ * 0.25, esq[1] + dy_ * 13.0 + ny_ * 0.25, ZB + 1.05, 15.5, 1.3, math.atan2(ny_, nx_), "letras")
for f in capa("comercio"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); sup_ = "súper" in f["properties"].get("nombre", ""); h = 5.0 if sup_ else 4.5
    E.prisma(pts, -0.3, h, "#d6c6a4", "edif"); E.caja(u0 - 1, v0 - 1, h - 0.4, u1 - u0 + 2, v1 - v0 + 2, 0.5, COL["losa"], "edif")
    if sup_:                                                                                  # el súper da la cara al acceso (oriente): vitrina, marquesina, letrero y su banqueta hasta la pista
        E.caja(u1 - 0.02, v0 + 0.8, 0.3, 0.1, v1 - v0 - 1.6, 3.0, COL["vidrio"], "edif")
        for yy in range(int(v0 + 0.8), int(v1 - 0.8), 3): E.caja(u1 - 0.04, yy, 0.3, 0.14, 0.08, 3.0, COL["marco"], "edif")
        E.caja(u1, v0, 3.5, 2.2, v1 - v0, 0.18, "#33363a", "edif", "metal"); rot_("MINI SÚPER", u1 + 2.22, (v0 + v1) / 2, 3.72, 7.0, 0.62, 0.0, "letras")
        E.caja(u1, v0 - 1.0, ZA - 0.03, U_ACC - 18.6 - u1, v1 - v0 + 2.0, ZB - ZA + 0.03, "#dad7d0", "suelo", "adoquin")
        for k in range(4): E.maceta(u1 + 0.6, v0 + 2 + k * (v1 - v0 - 4) / 3, 0.38, 0.55)
        E.banca(u1 + 0.3, v0 + 6.5, math.pi / 2); E.bote(u1 + 0.5, v1 - 1.0); continue
    lado = v0 if v0 > V_LIM + 30 else v1
    E.caja(u0 + 0.8, (v0 - 0.08) if lado == v0 else (v1 - 0.02), 0.3, u1 - u0 - 1.6, 0.1, 3.0, COL["vidrio"], "edif")
    for xx in range(int(u0 + 0.8), int(u1 - 0.8), 3): E.caja(xx, (v0 - 0.1) if lado == v0 else v1 - 0.04, 0.3, 0.08, 0.14, 3.0, COL["marco"], "edif")
    E.caja(u0 + 1, (v0 - 0.2) if lado == v0 else v1 + 0.05, 3.5, u1 - u0 - 2, 0.15, 0.8, "#2a2a2a", "edif")      # rótulo
for f in capa("caseta"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts)
    if v1 < V_LIM + 70: continue                                                      # las del acceso ya están en el bloque anterior
    E.prisma(pts, -0.3, 3.4, "#55534f", "edif"); E.caja(u0 + 0.2, v0 - 0.05, 0.9, u1 - u0 - 0.4, 0.08, 1.5, COL["vidrio"], "edif")

# ---------- 8 · barda perimetral con pilastras y cámaras; salida de emergencia ----------
for a, b in zip(lim[:-1], lim[1:]):
    L_ = math.dist(a, b)
    if L_ < 1: continue
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    en_frente = (a, b) == FRENTE_SEG or (b, a) == FRENTE_SEG          # el frente sur lleva muro de identidad (junto al acceso lo hace la sección 7); el resto, muro ciego
    if en_frente:
        x0_, x1_ = U_ACC + 56.0, _fb[0]
        L2 = (x1_ - x0_) / math.cos(ANG_FRENTE); y_ = v_frente(x0_)
        E.caja(x0_, y_ - 0.1, -0.32, L2, 0.2, 3.3, "#e4d9c6", "edif", rot=ANG_FRENTE, px=x0_, py=y_)
        for k in range(int(L2 / 6)): E.caja(x0_ + k * 6, y_ - 0.2, -0.32, 0.4, 0.4, 3.5, "#d9d5cd", "edif", rot=ANG_FRENTE, px=x0_, py=y_)
        E.caja(x0_, y_ - 0.15, 3.2, L2, 0.3, 0.12, "#55534f", "edif", rot=ANG_FRENTE, px=x0_, py=y_)
    else:
        E.caja(a[0], a[1] - 0.1, -0.36, L_, 0.2, 3.0, "#e4d9c6", "edif", rot=ang, px=a[0], py=a[1])
        for k in range(int(L_ / 6)): E.caja(a[0] + k * 6, a[1] - 0.18, -0.36, 0.36, 0.36, 3.15, "#d9d5cd", "edif", rot=ang, px=a[0], py=a[1])
        for k in range(6): E.caja(a[0], a[1] - 0.12, 3.05 + 0.1 * k, L_, 0.02, 0.02, "#555555", "edif", rot=ang, px=a[0], py=a[1])
for f in [f for f in SG["features"] if f["properties"].get("capa") == "camara_perim"]:
    u, v = uv(*f["geometry"]["coordinates"]); E.cil(u, v, 0.06, -0.32, 4.2, COL["poste"], "edif", n=6); E.caja(u - 0.12, v - 0.12, 3.9, 0.24, 0.24, 0.2, "#f0f0f0", "edif")

# ---------- 9 · servicios: planta de tratamiento, vaso, pozos, cisterna, acopio, transformadores, hidrantes ----------
for f in capa("ptar"): E.prisma(poly(f), -0.36, 0.05, "#9a9a9a", "suelo", "suelo")
for f in [f for f in SG["features"] if f["properties"].get("capa") == "ptar_planta"]:
    u0, u1, v0, v1 = caja_de(poly(f)); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    E.cil(cu - 9, cv, 5.0, -0.3, 3.2, "#8a8f94", "edif", n=24); E.cil(cu + 1, cv, 5.0, -0.3, 3.2, "#8a8f94", "edif", n=24); E.cil(cu + 10, cv, 3.0, -0.3, 2.6, "#7f8a91", "edif", n=20)
    E.caja(u0 + 1, v0 + 1, -0.3, 8, 5, 3.2, "#d2d2cf", "edif"); E.caja(u0 + 1, v0 + 1, 2.8, 8, 5, 0.3, COL["losa"], "edif")
    for xx in range(int(u0), int(u1), 3): E.caja(xx, v0 - 0.05, -0.32, 0.05, 0.05, 2.2, COL["poste"], "edif")
    E.caja(u0, v0 - 0.02, 1.9, u1 - u0, 0.02, 0.02, COL["poste"], "edif")
for f in [f for f in SG["features"] if f["properties"].get("capa") == "vaso"]: E.prisma(poly(f), -0.6, 0.1, "#9fb77a", "suelo", "suelo")
for f in [f for f in SG["features"] if f["properties"].get("capa") in ("agua_pozo", "agua_tanque", "acopio")]:
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); c = f["properties"]["capa"]
    E.prisma(pts, -0.34, 0.04, COL["cochera"], "suelo", "suelo")
    if c == "agua_pozo": E.caja(u0 + 2, v0 + 2, -0.3, 4, 4, 3.0, "#d2d2cf", "edif"); E.cil((u0 + u1) / 2 + 2, (v0 + v1) / 2, 0.4, -0.3, 1.2, "#8a8f94", "edif", n=10); E.caja(u0 + 2, v0 + 2, 2.7, 4, 4, 0.3, COL["losa"], "edif")
    elif c == "agua_tanque": E.caja(u0 + 1, v0 + 1, -0.3, u1 - u0 - 2, v1 - v0 - 2, 1.2, "#c9c5bc", "edif"); E.caja(u0 + 2, v0 + 2, 0.9, 6, 4, 3.0, "#d2d2cf", "edif"); E.caja(u0 + 2, v0 + 2, 3.7, 6, 4, 0.3, COL["losa"], "edif")
    else: E.caja(u0 + 0.5, v0 + 0.5, -0.3, u1 - u0 - 1, v1 - v0 - 1, 2.6, "#d9d5cd", "edif"); E.caja(u0 + 0.5, v0 + 0.5, 2.3, u1 - u0 - 1, v1 - v0 - 1, 0.3, COL["losa"], "edif")
    for xx in range(int(u0), int(u1), 3): E.caja(xx, v0 - 0.05, -0.32, 0.05, 0.05, 2.0, COL["poste"], "edif")
for f in [f for f in SG["features"] if f["properties"].get("capa") in ("trafo", "trafo_esp")]:
    u, v = uv(*f["geometry"]["coordinates"]); E.caja(u - 0.8, v - 0.6, -0.32, 1.6, 1.2, 1.2, "#5f7d5a", "edif"); E.caja(u - 0.9, v - 0.7, 0.85, 1.8, 1.4, 0.06, "#4e6a4a", "edif")
for f in [f for f in SG["features"] if f["properties"].get("capa") == "hidrante"]:
    u, v = uv(*f["geometry"]["coordinates"]); E.cil(u, v, 0.12, -0.32, 0.8, "#c8102e", "edif", n=8); E.cil(u, v, 0.17, 0.3, 0.12, "#c8102e", "edif", n=8)

# ---------- 10 · autos en su carril o estacionados junto a la guarnición (nunca frente a una cochera) y gente en la banqueta libre ----------
for nombre, tr in T.largas.items():
    vc = V_CALLE[nombre]
    for a, b in tr:
        for k in range(int((b - a) / 60)):
            x = a + 12 + k * 60 + r.random() * 30; q = r.random()
            if any(abs(x - uc) < 14 for uc in U_CRUCE.values()) or x > b - 10: continue
            if q < 0.2: coche(x, vc - 1.45, 0.0)
            elif q < 0.4: coche(x, vc + 1.45, math.pi)
            elif q < 0.6: coche(M.libre_en(x, [(c0 - 2.7, c1 + 2.7) for c0, c1 in T.COCH.get((nombre, -1), [])], margen=0.0), vc - A2 + 1.05, 0.0)
        for k in range(int((b - a) / 45)):                                                   # peatones por el centro de la banqueta libre
            px = a + 8 + k * 45 + r.random() * 25; py = vc + r.choice([-1, 1]) * (M.V_LIBRE + M.LIBRE / 2) + r.uniform(-0.3, 0.3)
            if any(abs(px - uc) < H2 for uc in U_CRUCE.values()): continue
            E.persona(px, py, r.choice([1.7, 1.75, 1.65]), rot=r.choice([0.0, math.pi]))
            if r.random() < 0.25: E.perro(px + 0.9, py + 0.25, rot=r.choice([0.0, math.pi]))
            if r.random() < 0.18: E.persona(px - 0.2, py + 0.55, 1.1)
if T.bul:
    (a0, a1, s0, s1), (b0, b1, n0, n1) = T.bul_arr
    for k in range(int((a1 - a0) / 50)):
        x = a0 + 10 + k * 50 + r.random() * 20
        if any(abs(x - uc) < 12 for uc in U_CRUCE.values()): continue
        if r.random() < 0.55: coche(x, s0 + 1.75, 0.0)
        if r.random() < 0.55: coche(x + 14, n1 - 1.75, math.pi)
    cy = (s1 + n0) / 2
    for k in range(int((a1 - a0) / 30)):
        px = a0 + 5 + k * 30 + r.random() * 15
        if any(abs(px - uc) < 6 for uc in U_CRUCE.values()): continue
        E.persona(px, cy + r.uniform(-0.6, 0.6), 1.7, rot=r.choice([0.0, math.pi]))
        if r.random() < 0.3: E.persona(px + 0.8, cy + 0.5, 1.1)
        if r.random() < 0.2: E.perro(px - 1.0, cy - 0.5, rot=0.0)
d_ = 35.0
while d_ < INFO["pista"]["largo"]:                                                           # corredores en la pista, por su derecha
    (px, py), rumbo = M.punto_en(T.eje, d_); s_ = r.choice([1, -1]); nx, ny = -math.sin(rumbo), math.cos(rumbo)
    E.persona(px - s_ * nx * 0.7, py - s_ * ny * 0.7, 1.72, r.choice(["#e63946", "#f4f1de", "#2a9d8f", "#3d5a80"]), rot=rumbo if s_ > 0 else rumbo + math.pi); d_ += 55 + r.random() * 40
for f in capa("comunal"):
    u0, u1, v0, v1 = caja_de(poly(f))
    for k in range(8): E.persona(u0 + 6 + r.random() * (u1 - u0 - 12), v1 - 29 + r.random() * 8, r.choice([1.7, 1.65, 1.75]))
    E.perro(u0 + 20, v1 - 25)
for x_, y_, rm in ((-0.7 + 0.0, 20.0, math.pi / 2), (-2.4, 50.5, math.pi / 2), (6.2, 52.0, math.pi / 2), (-8.8, 30.0, -math.pi / 2)): coche(U_ACC + x_, v_frente(U_ACC) + y_, rm)   # autos entrando y saliendo
for x_, y_ in ((13.4, 24.0), (13.9, 25.0), (13.2, 49.0)): E.persona(U_ACC + x_, v_frente(U_ACC) + y_, r.choice([1.7, 1.62]), rot=math.pi / 2)

# ---------- 11 · señales, registros de fibra y botes: todo en la franja de servicio, nunca en la banqueta libre ----------
for nombre, tr in T.largas.items():
    vc = V_CALLE[nombre]
    for a, b in tr:
        for k in range(int((b - a) / 90)):
            for s_, x in ((-1, a + 50 + k * 90), (1, a + 95 + k * 90)):
                xs = M.libre_en(x, T.COCH.get((nombre, s_), []), 0.8)
                if any(abs(xs - uc) < 9 for uc in U_CRUCE.values()) or xs > b - 5: continue
                E.poste_senal(xs, vc + s_ * VF, "velocidad")
            E.flecha_piso(a + 20 + k * 90, vc - 1.5, 0.0); E.flecha_piso(a + 24 + k * 90, vc + 1.5, math.pi)
        for k in range(int((b - a) / 40)):
            x = a + 15 + k * 40 + r.random() * 10; s_ = r.choice([-1, 1])
            if r.random() < 0.3 and not any(abs(x - uc) < 9 for uc in U_CRUCE.values()): E.pedestal_fibra(M.libre_en(x, T.COCH.get((nombre, s_), []), 0.6), vc + s_ * VF)
for (nl, nx), q in T.cruza.items():
    sx, sy = next(((a, b) for a, b in q if a != b), q[0]); E.bote(U_CRUCE[nx] + sx * (H2 + 3.6), V_CALLE[nl] + sy * VF)
# parques: bebedero, ciclopuerto, aparatos de ejercicio, estación de la pista, fuente, kiosco, picnic, área de perros, cancha, señal
for f in capa("parque"):
    pts = poly(f); u0, u1, v0, v1 = caja_de(pts); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    E.bebedero(cu + 8, cv + 14); E.ciclopuerto(cu - 42, v0 + 2.5, 5, 0.0); E.poste_senal(u0 + 3, v0 + 3, "parque", 0.0)
    for k in range(3): E.aparato_ejercicio(u0 + 12 + k * 3.5, v1 - 8, 0.0)
    E.caja(u0 + 10, v1 - 10, -0.35, 14, 5, 0.01, "#5fa8d3", "suelo", "suelo")
    E.estacion_pista(cu - 30, cv - 1.5, 1, 0.0); E.fuente(cu - 22, cv, 2.6); E.kiosco(cu + 32, cv + 2, 3.2)
    for k in range(3): E.mesa_picnic(cu + 40 + k * 4, cv - 12, 0.3)
    E.cerca_baja(u1 - 42, v1 - 14, 22, 0.0, 1.0); E.cerca_baja(u1 - 42, v1 - 2.5, 22, 0.0, 1.0); E.cerca_baja(u1 - 42, v1 - 14, 11.5, 1.5708, 1.0); E.cerca_baja(u1 - 20, v1 - 14, 11.5, 1.5708, 1.0)
    for k in range(3): E.perro(u1 - 38 + k * 7, v1 - 9 + r.random() * 3)
    E.persona(u1 - 32, v1 - 6, 1.7, "#3d5a80"); E.bote(u1 - 21, v1 - 3)
    if (u1 - u0) > 140: E.cancha_basquet(u0 + 30, v1 - 20); E.porteria(u0 + 32, v1 - 11, 0.0); E.porteria(u0 + 56, v1 - 11, 0.0); E.gradas(u0 + 30, v1 - 24, 28, 2)
    for k in range(5): E.arbol_joven(u0 + 6 + k * 8, v0 + 2.2, 2.4 + r.random())
    for k in range(6): E.arbusto_bola(cu - 10 + k * 4, cv - 3.2, 0.45)
    E.pajaros(cu, cv, 14, 6)
# club: alberca con camastros, sombrillas y palmeras; fuente; gradas; malla sombra en pádel; letrero; ciclopuerto; pluma; contenedores
for f in capa("comunal"):
    u0, u1, v0, v1 = caja_de(poly(f)); cu = (u0 + u1) / 2
    if "social" in f["properties"]["nombre"]:
        E.caja(u0 + 6, v0 + 6, -0.33, 42, 24, 0.03, "#e4e0d6", "suelo", "suelo"); E.alberca(u0 + 10, v0 + 10, 25, 12, borde=False)
        for k in range(8): E.camastro(u0 + 10 + k * 3, v0 + 24.5, 0.0); E.camastro(u0 + 10 + k * 3, v0 + 7.5, 0.0)
        for k in range(4): E.sombrilla(u0 + 11.5 + k * 6, v0 + 26.5, 1.3, "#e9e2cf")
        for k in range(6): E.palmera(u0 + 8 + k * 7, v0 + 3, 6.5 + r.random() * 2)
        E.palmera(u0 + 50, v0 + 8, 8); E.palmera(u0 + 50, v0 + 22, 7.5); E.fuente(u0 + 60, v0 + 15, 2.8)
        for k in range(6): E.persona(u0 + 12 + r.random() * 20, v0 + 12 + r.random() * 8, 1.7)
    else:
        E.gradas(u0 + 12, v0 + 2, 36, 3, 0.0); E.ciclopuerto(u0 + 4, v1 - 6, 6, 0.0)
    E.poste_senal(u0 + 3, v1 - 3, "parque", 0.0); E.bote(u0 + 5, v1 - 5); E.bote(u1 - 5, v1 - 5)
for f in capa("padel"):
    u0, u1, v0, v1 = caja_de(poly(f)); E.malla_sombra(u0, v0, u1 - u0, v1 - v0, 5.0)
    u0, u1, v0, v1 = caja_de(poly(f)); E.caja(u0 + 2, v1 - 0.4, 0.6, 0.1, 0.1, 0.5, COL["poste"], "mob"); E.caja(u0 + 2, v1 - 0.35, 0.95, 3.5, 0.08, 0.08, "#f0f0f0", "mob"); E.bolardo(u0 + 1, v1 - 1); E.bolardo(u1 - 1, v1 - 1)
# letreros bajos de cada lugar: parques (en dos esquinas), clubes y la planta
for f in capa("parque"):
    u0, u1, v0, v1 = caja_de(poly(f)); nom = f["properties"].get("nombre", "Parque").upper()
    monolito(u0 + 5.0, v0 + 1.3, nom, -math.pi / 2, 3.2, 0.5); monolito(u1 - 5.0, v1 - 1.3, nom, math.pi / 2, 3.2, 0.5)
for f in capa("comunal"):
    u0, u1, v0, v1 = caja_de(poly(f)); monolito((u0 + u1) / 2, v0 + 1.3, f["properties"]["nombre"].upper(), -math.pi / 2, 3.6, 0.5)

# ---------- cámaras y guardado ----------
PG = next(f for f in capa("parque") if "Garza" in f["properties"]["nombre"]); pu0, pu1, pv0, pv1 = caja_de(poly(PG)); pcu, pcv = (pu0 + pu1) / 2, (pv0 + pv1) / 2
casa_h = next(f for f in capa("lote") if f["properties"]["fachada"] == "Horizonte" and f["properties"]["frente"] == "calle" and abs(caja_de(poly(f))[2] - V_CALLE.get(f["properties"]["dir"].rsplit(" ", 1)[0], -999) - 6) < 2 and f["properties"]["ancho"] < 14)
hu0, hu1, hv0, hv1 = caja_de(poly(casa_h)); hvc = V_CALLE[casa_h["properties"]["dir"].rsplit(" ", 1)[0]]; hcu = (hu0 + hu1) / 2
PQ3 = next((f for f in capa("parque") if "Quetzal" in f["properties"]["nombre"]), PG); qu0, qu1, qv0, qv1 = caja_de(poly(PQ3)); qcu, qcv = (qu0 + qu1) / 2, (qv0 + qv1) / 2
hx, hy = hu0 + (hu1 - hu0 - W) / 2, hv0 + FRENTE                                      # origen de la casa de las vistas
CS = next(caja_de(poly(f)) for f in capa("comunal") if "social" in f["properties"]["nombre"]); cyb = (T.bul_arr[0][3] + T.bul_arr[1][2]) / 2
ex, ey = U_CRUCE["Gaviota"], V_CALLE["Fresno"]                                        # una esquina tipo
(kx, ky), krumbo = M.punto_en(T.eje, 1480.0)                                           # un tramo de la pista
VC = dict(
    entrada=ojo((U_ACC - 7.5, VL - 15.5, 2.1), (U_ACC + 2.5, VL + 24, 5.6), 72),
    entrada_frontal=ojo((U_ACC - 1.4, VL - 52, 2.2), (U_ACC - 1.4, VL + 30, 5), 46),
    entrada_alta=ojo((U_ACC - 62, VL - 80, 34), (U_ACC + 2, VL + 34, 2), 55),
    entrada_muro=ojo((U_ACC + 46, VL - 19, 1.7), (U_ACC + 22, VL + 1, 2.4), 58),
    paseo=ojo((U_ACC + 13.3, VL - 1.5, 1.65), (U_ACC + 13.7, VL + 40, 2.0), 66),
    casetas=ojo((U_ACC + 1.0, VL + 28, 1.5), (U_ACC - 1, VL + 60, 3.2), 64),
    casa=ojo((hcu + 13, hvc - 2.5, 1.6), (hcu - 0.5, hv0 + 4.5, 3.4), 40),
    casa_frente=ojo((hcu, hvc - 4.5, 1.7), (hcu, hv0 + 6, 3.4), 38),
    completo=cam(0.6, 0.58, -21, 1500, -40, -20, 0),
    completo_sur=ojo((U_ACC + 200, V_LIM - 700, 260), (0, 0, 0), 60),
    completo_bajo=ojo((umax + 500, vmin - 450, 120), (-100, 0, 0), 50),
    parque=ojo((pcu - 22, pv0 + 9.5, 1.7), (pcu + 2, pcv + 9, 2.6), 62),
    parque_pergola=ojo((pcu + 16, pcv - 6, 1.6), (pcu - 2, pcv + 8, 2.2), 60),
    parque_alto=ojo((pcu - 70, pv0 - 60, 36), (pcu, pcv, 2), 55),
    club=ojo((U_ACC + 4.6, VL + 86.4, 1.75), (U_ACC - 38, VL + 106, 3.8), 62),
    bulevar=ojo((-500, cyb, 1.7), (-380, cyb, 3), 56),
    parque_juegos=ojo((qu0 + 32, qv0 - 7, 1.7), (qu0 + 26, qv0 + 14, 1.6), 62),
    parque_juegos_alto=ojo((qu0 - 20, qv0 - 46, 28), (qcu - 30, qcv - 4, 1.5), 55),
    visitas=ojo((pcu + 44, pv0 - 6.5, 1.75), (pcu + 4, pv0 + 3.5, 0.9), 58),
    calle_nogales=ojo((hcu - 70, hvc - 1.2, 1.7), (hcu + 40, hvc, 3.2), 56),
    cuadra_dron=ojo((hcu - 46, hvc - 44, 24), (hcu + 14, hv0 + 14, 3), 55),
    casa_interior=ojo((hx + 1.4, hy + 7.9, 1.55), (hx + 4.6, hy + 13.6, 1.25), 74),
    casa_patio=ojo((hx + 7.4, hy + 19.3, 1.6), (hx + 3.6, hy + 13.2, 2.5), 66),
    banqueta=ojo((ex + 16, ey + M.V_LIBRE + M.LIBRE / 2, 1.62), (ex + 70, ey + M.V_LIBRE + 0.5, 1.4), 64),
    esquina=ojo((ex - 2.0, ey - 1.5, 1.5), (ex + 6.0, ey + 5.2, 0.35), 60),
    esquina_alta=ojo((ex - 16, ey - 18, 13), (ex + 2, ey + 2, 0), 55),
    pista=ojo((kx, ky, 1.6), (kx + 40 * math.cos(krumbo), ky + 40 * math.sin(krumbo), 1.3), 64),
)
ROT += T.rot
ES.INDICE.append(guardar(E, dict(titulo="El fraccionamiento completo", porque="Todo el modelo con la geometría real: cada casa con su fachada, los nogales en su sitio, luminarias, banquetas libres, parques, club, la entrada con su nombre y la pista alrededor. Escena pesada: para el recorrido 3D y el render fotorrealista.",
    hora="tarde", centro=[-40, -20, 0], dist=1500, suelo_z=-0.32, contornos=0.3, bruma=[900, 2400], cam=VC["completo"], vistas=VC, rotulos=ROT, faros=FAROS,
    calles=dict(largas={n: [round(V_CALLE[n], 2), [[round(a, 1), round(b, 1)] for a, b in tr]] for n, tr in T.largas.items()}, cruces={n: [round(U_CRUCE[n], 2), [[round(a, 1), round(b, 1)] for a, b in tr]] for n, tr in T.cruces.items()},
                bulevar=[round(x, 1) for x in T.bul], acceso=[round(U_ACC, 2), round(VL, 2)], pista=[[round(x, 1), round(y, 1)] for x, y in T.eje]))))
json.dump(ES.INDICE, open(os.path.join(ES.OUT, "index.json"), "w"), ensure_ascii=False, indent=1)
json.dump(dict(macetones=INFO["calles"]["macetones"] + INFO["macetones_bulevar"], esquinas=INFO["calles"]["esquinas"], orejas=INFO["calles"]["orejas"], nogales_sin_oreja=INFO["calles"]["sin_oreja"], letreros=len(ROT), luminarias=len(FAROS),
               jardin_m2=INFO["jardines"]["m2"], pista_m=INFO["pista"]["largo"], pista_se_abre=INFO["pista"]["abre"]), open(os.path.join(DAT, "urbano.json"), "w"), ensure_ascii=False)
if __name__ == "__main__":
    print("completo:", len(E.P), "prismas,", n_lotes, "lotes,", len(ROT), "letreros,", len(FAROS), "luminarias ·", INFO)
