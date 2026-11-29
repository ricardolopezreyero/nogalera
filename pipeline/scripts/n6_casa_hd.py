"""N6 · la casa Modelo Nogal en alta definición, con sus nueve fachadas, para el modelo 3D y los renders.
Sale de la planta real (n6_casa_planta): muros con sus vanos, losas, escalera, puertas y los muebles de n6_casa3d; encima van los
cristales remetidos con marco, parteluces y repisón, cortinas, puerta principal con jaladera, lámparas, zoclo, pretil con remate,
azotea con tinaco, calentador solar, condensadoras y domo, portal trasero con cancel y plafón, y el detalle propio de cada fachada.

casa_hd(fachada) → dict(lod0=[prismas], lod1=[prismas], luces=[[x, y, z, r, color]])
  lod0: la casa completa (≈ 900 piezas), para verla de cerca y entrar.   lod1: el cascarón (≈ 20 piezas), para verla de lejos.
Coordenadas locales en metros: x a lo ancho (0 a 9), y hacia el fondo (0 = paramento del frente, la calle queda hacia −y), z = 0 el piso
de la planta baja (el terreno está en −0.32). Prisma: [puntos (x, y), z, alto, color, grupo, material]."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n6_casa_planta as CP, n6_casa3d as C3D

W, PB_D, PA_D, NIVEL, T = CP.W, CP.PB_D, CP.PA_D, 3.3, 0.2
Z_AZ, Z_PRETIL = 2 * NIVEL, 2 * NIVEL + 0.5              # azotea terminada y corona del pretil
BLANCO_INT, PISO, PISO_H, LOSA_INT = "#f4f1ea", "#c9ab7c", "#d5dbde", "#f1eee8"
VIDRIO, VIDRIO_OSC = "#86a9bf66", "#5f86a070"
# cuerpo PB, cuerpo PA, sus materiales, marco de ventanas, puerta, zoclo y remate del pretil
FACH = {
    "Horizonte": dict(pb="#ece5d8", pa="#ece5d8", mpb="aplanado", mpa="aplanado", marco="#2b2d30", puerta="#7a4a26", zoclo="#b9b0a0", remate="#4c4a46"),
    "Ladrillo":  dict(pb="#e6dfd3", pa="#b3563f", mpb="aplanado", mpa="ladrillo", marco="#f4f1ea", puerta="#2b2b2b", zoclo="#a59c8e", remate="#e6dfd3"),
    "Duela":     dict(pb="#efe9de", pa="#efe9de", mpb="aplanado", mpa="aplanado", marco="#2b2d30", puerta="#8a5a2c", zoclo="#b3ab9d", remate="#3a3a3a"),
    "Cantera":   dict(pb="#d6c6a4", pa="#d6c6a4", mpb="cantera", mpa="cantera", marco="#5d4a33", puerta="#6b4526", zoclo="#bda98a", remate="#bda98a"),
    "Hacienda":  dict(pb="#f7f3ea", pa="#f7f3ea", mpb="aplanado", mpa="aplanado", marco="#5a3e2b", puerta="#5a3e2b", zoclo="#c9a27c", remate="#b5613c"),
    "Marco":     dict(pb="#dedcd6", pa="#dedcd6", mpb="aplanado", mpa="aplanado", marco="#1f2123", puerta="#8a5a2c", zoclo="#a8a6a0", remate="#3b3b3b"),
    "Lamas":     dict(pb="#ece6d9", pa="#ece6d9", mpb="aplanado", mpa="aplanado", marco="#2b2d30", puerta="#8a5a2c", zoclo="#b3ab9d", remate="#55534f"),
    "Concreto":  dict(pb="#b0b0ab", pa="#b0b0ab", mpb="concreto_liso", mpa="concreto_liso", marco="#1e1e1e", puerta="#1e1e1e", zoclo="#8f8f8a", remate="#8c8c87"),
    "Celosía":   dict(pb="#e8dccb", pa="#e8dccb", mpb="aplanado", mpa="aplanado", marco="#2b2d30", puerta="#7a4a26", zoclo="#b3a590", remate="#c4704f"),
}
NOMBRES = list(FACH)


class Pieza:
    """Acumula prismas en coordenadas locales de la casa."""
    def __init__(self): self.P = []; self.luces = []
    def caja(self, x, y, z, w, d, h, color, grupo="casa", mat=""):
        if w <= 0.0005 or d <= 0.0005 or h <= 0.0005: return
        self.P.append([[[round(x, 3), round(y, 3)], [round(x + w, 3), round(y, 3)], [round(x + w, 3), round(y + d, 3)], [round(x, 3), round(y + d, 3)]], round(z, 3), round(h, 3), color, grupo, mat])
    def cil(self, cx, cy, r, z, h, color, grupo="casa", mat="", n=10):
        self.P.append([[[round(cx + r * math.cos(2 * math.pi * k / n), 3), round(cy + r * math.sin(2 * math.pi * k / n), 3)] for k in range(n)], round(z, 3), round(h, 3), color, grupo, mat])
    def muro(self, lado, D, a0, a1, d0, d1, z, h, color, grupo="casa", mat=""):
        """Caja referida a un muro exterior: a = coordenada a lo largo del muro, d = profundidad desde la cara exterior hacia adentro
        (negativa = sale del paramento). lado: frente (y = 0), fondo (y = D), izq (x = 0), der (x = W)."""
        if lado == "frente": self.caja(a0, d0, z, a1 - a0, d1 - d0, h, color, grupo, mat)
        elif lado == "fondo": self.caja(a0, D - d1, z, a1 - a0, d1 - d0, h, color, grupo, mat)
        elif lado == "izq": self.caja(d0, a0, z, d1 - d0, a1 - a0, h, color, grupo, mat)
        else: self.caja(W - d1, a0, z, d1 - d0, a1 - a0, h, color, grupo, mat)


def _vanos(fachada):
    """Vanos de los muros exteriores por nivel: (lado, a0, a1, antepecho, cerramiento, tipo). Salen de la planta; Horizonte y Marco
    llevan una franja corrida en la planta alta y Concreto ventanas más altas."""
    out = {"PB": [], "PA": []}
    for niv, D in (("PB", PB_D), ("PA", PA_D)):
        for a, b, muro, pos in CP.VENTANAS[niv]:
            lado = ("frente" if pos < 0.01 else "fondo") if muro == "x" else ("izq" if pos < 0.01 else "der")
            if niv == "PB" and lado == "fondo": out[niv].append((lado, a, b, 0.05, 2.7, "cancel"))
            elif niv == "PA" and lado == "frente" and b - a < 1.0: out[niv].append((lado, a, b, 0.4, 2.9, "alta"))       # ventana de la escalera
            elif niv == "PA" and lado == "fondo" and b - a > 3.0: out[niv].append((lado, a, b, 0.05, 2.7, "cancel"))       # recámara principal: cancel al balcón francés
            else: out[niv].append((lado, a, b, 0.9, 2.6, "ventana"))
    if fachada in ("Horizonte", "Marco"):
        out["PA"] = [v for v in out["PA"] if v[0] != "frente"] + [("frente", 0.4, 8.6, 0.7, 2.75, "franja")]
    if fachada == "Concreto":
        out["PB"] = [(l, a, b, 0.5 if (l == "frente" and t == "ventana") else an, 2.75 if (l == "frente" and t == "ventana") else ce, t) for l, a, b, an, ce, t in out["PB"]]
        out["PA"] = [(l, a, b, 0.5 if (l == "frente" and t == "ventana") else an, 2.75 if (l == "frente" and t == "ventana") else ce, t) for l, a, b, an, ce, t in out["PA"]]
    return out


def _ventana(E, lado, D, a0, a1, z0, z1, f, tipo, cortina=True):
    """Cristal remetido 9 cm con marco perimetral, parteluces, repisón y, por dentro, cortinas."""
    marco = f["marco"]; g = "casa"
    E.muro(lado, D, a0 + 0.04, a1 - 0.04, 0.09, 0.102, z0 + 0.04, z1 - z0 - 0.08, VIDRIO, g, "vidrio")
    for aa in (a0, a1 - 0.05): E.muro(lado, D, aa, aa + 0.05, 0.06, 0.13, z0, z1 - z0, marco, g, "metal")
    for zz in (z0, z1 - 0.05): E.muro(lado, D, a0, a1, 0.06, 0.13, zz, 0.05, marco, g, "metal")
    ancho = a1 - a0
    n = max(1, round(ancho / (1.25 if tipo in ("cancel", "franja") else 1.05)))
    for k in range(1, n):
        aa = a0 + ancho * k / n
        E.muro(lado, D, aa - 0.025, aa + 0.025, 0.065 + (0.02 if k % 2 else 0), 0.125 + (0.02 if k % 2 else 0), z0 + 0.05, z1 - z0 - 0.1, marco, g, "metal")
    if tipo == "cancel":                                      # jaladeras de las hojas corredizas
        for k in range(1, n, 2):
            aa = a0 + ancho * k / n
            E.muro(lado, D, aa + 0.06, aa + 0.08, 0.05, 0.065, z0 + 0.95, 0.25, "#c9c9c9", g, "acero")
    elif tipo == "alta":
        E.muro(lado, D, a0 + 0.05, a1 - 0.05, 0.07, 0.12, z0 + (z1 - z0) * 0.5 - 0.02, 0.04, marco, g, "metal")
    if tipo != "cancel":                                      # repisón con goterón y, por dentro, tablero
        E.muro(lado, D, a0 - 0.06, a1 + 0.06, -0.05, 0.075, z0 - 0.07, 0.07, "#d9d5cc", g, "concreto_liso")
        E.muro(lado, D, a0, a1, 0.13, 0.24, z0 - 0.03, 0.03, "#e9e4d9", "int", "int")
    if cortina and tipo != "alta":                           # cortinas recogidas a los lados y su cortinero
        tela = "#e8e2d6"; c = min(0.5, ancho * 0.16)
        E.muro(lado, D, a0 - 0.08, a1 + 0.08, 0.27, 0.29, z1 + 0.12, 0.025, "#3a3a3a", "int", "metal")
        for aa, bb in ((a0 - 0.06, a0 + c), (a1 - c, a1 + 0.06)):
            E.muro(lado, D, aa, bb, 0.25, 0.31, z0 - (0.0 if tipo == "cancel" else 0.15), z1 + 0.12 - z0 + (0.0 if tipo == "cancel" else 0.15), tela, "int", "tela")


def _puerta_principal(E, f, a0=4.25, a1=5.35):
    """Puerta de madera de 1.1 × 2.3 remetida 10 cm, con entrecalles, jaladera larga de acero, fijo de cristal arriba y umbral."""
    col = f["puerta"]; marco = f["marco"]
    E.caja(a0, 0.10, 0.0, a1 - a0, 0.05, 2.3, col, "casa", "madera" if col not in ("#2b2b2b", "#1e1e1e") else "metal")
    for zz in (0.55, 1.1, 1.65): E.caja(a0 + 0.04, 0.094, zz, a1 - a0 - 0.08, 0.008, 0.012, "#1c1c1c", "casa", "metal")           # entrecalles
    E.caja(a1 - 0.2, 0.05, 0.7, 0.03, 0.03, 1.1, "#c9c9c9", "casa", "acero")                                                     # jaladera
    for zz in (0.75, 1.72): E.caja(a1 - 0.2, 0.075, zz, 0.03, 0.028, 0.03, "#c9c9c9", "casa", "acero")
    E.caja(a1 - 0.2, 0.094, 1.0, 0.035, 0.008, 0.09, "#8a8a8a", "casa", "acero")                                                 # chapa
    for aa in (a0 - 0.05, a1): E.caja(aa, 0.07, 0.0, 0.05, 0.11, 2.75, marco, "casa", "metal")                                   # marco
    E.caja(a0 - 0.05, 0.07, 2.3, a1 - a0 + 0.1, 0.11, 0.05, marco, "casa", "metal"); E.caja(a0 - 0.05, 0.07, 2.7, a1 - a0 + 0.1, 0.11, 0.05, marco, "casa", "metal")
    E.caja(a0, 0.115, 2.35, a1 - a0, 0.012, 0.35, VIDRIO, "casa", "vidrio")                                                      # fijo superior
    E.caja(a0 - 0.1, -0.05, -0.04, a1 - a0 + 0.2, 0.25, 0.04, "#8f8a80", "casa", "concreto_liso")                                # umbral
    E.caja(a0 - 0.55, -0.012, 1.5, 0.3, 0.012, 0.16, "#1c1c1c", "casa", "metal")                                                 # placa del número
    E.caja(a0 - 0.5, -0.016, 1.55, 0.2, 0.004, 0.06, "#e9e4d9", "casa", "acero")
    E.caja(a1 + 0.22, -0.012, 1.3, 0.09, 0.012, 0.14, "#2a2a2a", "casa", "metal")                                                # timbre con cámara
    for aa in (a0 - 0.45, a1 + 0.33):                                                                                             # arbotantes: caja de acero con luz arriba y abajo
        E.caja(aa, -0.1, 1.95, 0.12, 0.1, 0.3, "#2a2a2a", "casa", "metal"); E.caja(aa + 0.02, -0.085, 1.93, 0.08, 0.07, 0.02, "#fff1cc", "luz", "luz"); E.caja(aa + 0.02, -0.085, 2.25, 0.08, 0.07, 0.02, "#fff1cc", "luz", "luz")
        E.luces.append([aa + 0.06, -0.9, 2.2, 0.8, "#ffd9a0"])


def _estructura(E, fachada, f):
    """Muros exteriores con sus vanos, muros interiores, losas, pisos, puertas interiores y escalera."""
    vanos = _vanos(fachada)
    for niv, D, z0, col, mat in (("PB", PB_D, 0.0, f["pb"], f["mpb"]), ("PA", PA_D, NIVEL, f["pa"], f["mpa"])):
        zb = z0 - 0.3; zt = z0 + 3.0 if niv == "PB" else Z_PRETIL                # el muro exterior tapa el canto de las losas; el de la planta alta sube hasta el pretil
        puertas_ext = []
        if niv == "PB": puertas_ext = [("frente", 4.25, 5.35), ("der", 1.85, 2.75)]
        for lado, L0, L1 in (("frente", 0.0, W), ("fondo", 0.0, W), ("izq", T, D - T), ("der", T, D - T)):
            cortes = sorted([(a, b, an, ce, t) for l, a, b, an, ce, t in vanos[niv] if l == lado] + [(a, b, 0.0, 2.75 if l == "frente" else 2.2, "puerta") for l, a, b in puertas_ext if l == lado])
            x = L0
            for a, b, an, ce, t in cortes + [(L1, L1, 0, 0, "fin")]:
                if a > x:                                                          # paño ciego
                    E.muro(lado, D, x, a, 0.0, 0.17, zb, zt - zb, col, "casa", mat); E.muro(lado, D, max(x, T) if lado in ("frente", "fondo") else x, min(a, W - T) if lado in ("frente", "fondo") else a, 0.17, T, z0, 3.0, BLANCO_INT, "int", "int")
                if t == "fin": break
                E.muro(lado, D, a, b, 0.0, 0.17, zb, z0 + an - zb, col, "casa", mat); E.muro(lado, D, a, b, 0.0, 0.17, z0 + ce, zt - z0 - ce, col, "casa", mat)       # antepecho y cerramiento
                E.muro(lado, D, a, b, 0.17, T, z0, an, BLANCO_INT, "int", "int"); E.muro(lado, D, a, b, 0.17, T, z0 + ce, 3.0 - ce, BLANCO_INT, "int", "int")
                if t != "puerta": _ventana(E, lado, D, a, b, z0 + an, z0 + ce, f, t)
                x = b
        # muros interiores por rejilla de 5 cm (los cuartos, los pasos y las puertas vacían la rejilla)
        G = 0.05; nx, ny = round(W / G), round(D / G); cel = [[1] * ny for _ in range(nx)]
        def marca(x0, y0, x1, y1, val=0):
            for i in range(max(0, round(x0 / G)), min(nx, round(x1 / G))):
                for j in range(max(0, round(y0 / G)), min(ny, round(y1 / G))): cel[i][j] = val
        marca(0, 0, W, T, 2); marca(0, D - T, W, D, 2); marca(0, 0, T, D, 2); marca(W - T, 0, W, D, 2)       # el anillo exterior ya está hecho
        rooms = CP.PB if niv == "PB" else CP.PA
        for c in rooms: marca(*c["r"])
        for r in CP.ABIERTO[niv] + CP.APERTURAS[niv]: marca(*r)
        dinteles = []
        for x, y, a, muro, bis, sent in CP.PUERTAS[niv]:
            if (niv == "PB" and abs(y - 0.1) < 0.01 and muro == "x") or x > W - 0.25: continue                 # la principal y la de servicio van en el anillo
            if muro == "x": marca(x, y - 0.11, x + a, y + 0.11); dinteles.append((x, y - 0.1, a, 0.2))
            else: marca(x - 0.11, y, x + 0.11, y + a); dinteles.append((x - 0.1, y, 0.2, a))
        visto = [[False] * ny for _ in range(nx)]
        for i in range(nx):
            for j in range(ny):
                if cel[i][j] != 1 or visto[i][j]: continue
                i2 = i
                while i2 + 1 < nx and cel[i2 + 1][j] == 1 and not visto[i2 + 1][j]: i2 += 1
                j2 = j
                while j2 + 1 < ny and all(cel[k][j2 + 1] == 1 and not visto[k][j2 + 1] for k in range(i, i2 + 1)): j2 += 1
                for k in range(i, i2 + 1):
                    for l in range(j, j2 + 1): visto[k][l] = True
                E.caja(i * G, j * G, z0, (i2 + 1 - i) * G, (j2 + 1 - j) * G, 3.0, BLANCO_INT, "int", "int")
        for x, y, w_, d_ in dinteles: E.caja(x, y, z0 + 2.2, w_, d_, 0.8, BLANCO_INT, "int", "int")
        for x, y, a, muro, bis, sent in CP.PUERTAS[niv]:                                                         # hojas y marcos
            if niv == "PB" and abs(y - 0.1) < 0.01 and muro == "x": continue
            if x > W - 0.25: E.caja(W - 0.12, y, z0, 0.04, a, 2.15, "#d9d5cc", "casa", "metal"); continue        # puerta de servicio, metálica
            if muro == "x":
                E.caja(x, y - 0.02, z0, a, 0.04, 2.15, "#8a5a2c", "int", "madera")
                for xx in (x - 0.05, x + a): E.caja(xx, y - 0.12, z0, 0.05, 0.24, 2.2, "#e9e4d9", "int", "int")
            else:
                E.caja(x - 0.02, y, z0, 0.04, a, 2.15, "#8a5a2c", "int", "madera")
                for yy in (y - 0.05, y + a): E.caja(x - 0.12, yy, z0, 0.24, 0.05, 2.2, "#e9e4d9", "int", "int")
        # pisos por cuarto: firme y acabado (duela en cuartos y estar, loseta en baños, cocina y lavandería)
        for c in rooms + [dict(r=r, tipo="circ") for r in CP.ABIERTO[niv]]:
            x0, y0, x1, y1 = c["r"]
            if niv == "PA" and (x0, y0, x1, y1) == (3.86, 1.34, 4.78, 4.80): continue                            # vacío de la escalera
            humedo = c.get("tipo") in ("bano", "serv") or "Lavander" in c.get("n", "")
            E.caja(x0, y0, z0 - 0.02, x1 - x0, y1 - y0, 0.02, PISO_H if humedo else PISO, "int", "piso")
            E.caja(x0, y0, z0 + 2.98, x1 - x0, y1 - y0, 0.02, LOSA_INT, "int", "int")                             # plafón
            if c.get("tipo") in ("hab", "estar", "serv", "bano"):                                                 # luminaria de techo
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; E.caja(cx - 0.14, cy - 0.14, z0 + 2.955, 0.28, 0.28, 0.025, "#fff4dc", "int", "luz_int")
    # losas: firme de la planta baja, entrepiso (con el vacío de la escalera) y azotea, remetidas dentro del anillo de muros
    E.caja(0.17, 0.17, -0.3, W - 0.34, PB_D - 0.34, 0.28, "#bdb8ae", "int", "concreto_liso")
    vx0, vy0, vx1, vy1 = 3.86, 1.34, 4.78, 4.80
    for x0, y0, x1, y1 in ((0.17, 0.17, W - 0.17, vy0), (0.17, vy1, W - 0.17, PA_D - 0.17), (0.17, vy0, vx0, vy1), (vx1, vy0, W - 0.17, vy1)):
        E.caja(x0, y0, NIVEL - 0.3, x1 - x0, y1 - y0, 0.28, "#bdb8ae", "int", "concreto_liso")
    E.caja(0.17, 0.17, Z_AZ - 0.3, W - 0.34, PA_D - 0.34, 0.26, "#bdb8ae", "int", "concreto_liso")
    E.caja(0.15, 0.15, Z_AZ - 0.04, W - 0.3, PA_D - 0.3, 0.04, "#d8d4cb", "casa", "azotea")                      # impermeabilizante
    for k in range(17):                                                                                           # escalera
        y1 = CP.ESC_PIE - k * CP.HUELLA; z = (k + 1) * CP.PERALTE
        E.caja(3.86, y1 - CP.HUELLA, z - 0.18, 0.92, CP.HUELLA, 0.18, "#8a5a2c" if k % 2 == 0 else "#95642f", "int", "madera")
    E.caja(4.78, 1.34, NIVEL, 0.02, 3.46, 1.0, "#bcd9e866", "int", "vidrio"); E.caja(4.76, 1.34, NIVEL + 0.98, 0.06, 3.46, 0.04, "#8a5a2c", "int", "madera")
    E.caja(3.86, 4.80, NIVEL, 0.92, 0.02, 1.0, "#bcd9e866", "int", "vidrio"); E.caja(3.86, 4.78, NIVEL + 0.98, 0.92, 0.06, 0.04, "#8a5a2c", "int", "madera")
    for p in C3D.MODELO["prismas"]:                                                                               # los muebles, del modelo de la casa
        if p[4] != "muebles": continue
        E.P.append([[[round(x - C3D.HX, 3), round(y - C3D.HY, 3)] for x, y in p[0]], p[1], p[2], p[3], "muebles", ""])


def _exterior_comun(E, fachada, f):
    """Zoclo, remate del pretil, azotea con sus equipos, portal trasero, bodega de servicio, bajadas pluviales y puerta principal."""
    zc, rm = f["zoclo"], f["remate"]
    for lado, D, a0, a1 in (("frente", PB_D, -0.015, W + 0.015), ("izq", PB_D, 0.0, PB_D), ("der", PB_D, 0.0, PB_D), ("fondo", PB_D, -0.015, W + 0.015)):
        E.muro(lado, D, a0, a1, -0.015, 0.0, -0.3, 0.42, zc, "casa", "concreto_liso")                             # zoclo
    for x, y, w_, d_ in ((-0.04, -0.04, W + 0.08, 0.25), (-0.04, PA_D - 0.21, W + 0.08, 0.25), (-0.04, 0.21, 0.25, PA_D - 0.42), (W - 0.21, 0.21, 0.25, PA_D - 0.42)):
        E.caja(x, y, Z_PRETIL, w_, d_, 0.06, rm, "casa", "concreto_liso")                                         # remate del pretil
    for lado, D, a0, a1 in (("frente", PA_D, 0.17, W - 0.17), ("fondo", PA_D, 0.17, W - 0.17), ("izq", PA_D, 0.17, PA_D - 0.17), ("der", PA_D, 0.17, PA_D - 0.17)):
        E.muro(lado, D, a0, a1, 0.17, 0.19, Z_AZ, 0.5, "#d2cec5", "casa", "aplanado")                              # cara interior del pretil
    # azotea: tinaco sobre base, calentador solar, dos condensadoras, domo de la escalera, respiraderos y gárgolas
    E.caja(W - 2.0, PA_D - 2.2, Z_AZ, 1.5, 1.5, 0.9, "#cfcbc2", "casa", "aplanado"); E.cil(W - 1.25, PA_D - 1.45, 0.56, Z_AZ + 0.9, 1.25, "#2c2c2c", "casa", "plastico", 14)
    E.cil(W - 1.25, PA_D - 1.45, 0.3, Z_AZ + 2.15, 0.12, "#262626", "casa", "plastico", 12)
    for k in range(5): E.caja(5.3, 8.6 + k * 0.22, Z_AZ + 0.12 + k * 0.1, 1.9, 0.24, 0.05, "#1d2b45", "casa", "panel")   # calentador solar: placas escalonadas
    E.caja(5.3, 9.7, Z_AZ + 0.55, 1.9, 0.36, 0.36, "#c9c9c9", "casa", "acero")
    for xx in (5.35, 7.1): E.caja(xx, 8.6, Z_AZ, 0.05, 1.4, 0.55, "#8a8a8a", "casa", "acero")
    for xx in (0.7, 1.8):
        E.caja(xx, 1.0, Z_AZ + 0.08, 0.85, 0.36, 0.6, "#dcdcdc", "casa", "acero"); E.caja(xx + 0.06, 0.985, Z_AZ + 0.14, 0.5, 0.015, 0.48, "#3a3a3a", "casa", "metal")
        for dx in (0.05, 0.7): E.caja(xx + dx, 1.05, Z_AZ, 0.1, 0.26, 0.08, "#6a6a6a", "casa", "concreto_liso")
    E.caja(3.8, 1.3, Z_AZ, 1.05, 3.6, 0.22, "#cfcbc2", "casa", "aplanado"); E.caja(3.88, 1.38, Z_AZ + 0.22, 0.89, 3.44, 0.05, "#bfe0f070", "casa", "vidrio")     # domo de la escalera
    for xx, yy in ((2.0, 6.2), (7.4, 6.2), (2.0, 13.6)): E.cil(xx, yy, 0.05, Z_AZ, 0.6, "#d9d5cc", "casa", "plastico", 6); E.cil(xx, yy, 0.09, Z_AZ + 0.6, 0.06, "#d9d5cc", "casa", "plastico", 6)
    for yy in (4.0, 11.0): E.caja(-0.12, yy, Z_AZ + 0.02, 0.14, 0.1, 0.07, "#8f8a80", "casa", "concreto_liso")    # gárgolas al patio lateral
    for xx, yy in ((W - 0.02, 0.5), (-0.1, PA_D - 0.6)):                                                         # bajadas pluviales con sus abrazaderas
        E.caja(xx, yy, -0.3, 0.1, 0.1, Z_AZ + 0.3, "#d9d5cc", "casa", "plastico")
        for zz in (0.6, 2.6, 4.6): E.caja(xx - 0.01, yy - 0.01, zz, 0.12, 0.12, 0.04, "#8a8a8a", "casa", "acero")
    # portal trasero: piso, columnas, plafón de madera con luces empotradas y barandal del balcón francés
    E.caja(0, PB_D, -0.3, W, PA_D - PB_D, 0.3, "#d9d5cc", "casa", "adoquin")
    for xx in (0.9, 8.1): E.caja(xx - 0.15, PA_D - 0.3, 0, 0.3, 0.3, NIVEL - 0.3, f["pb"], "casa", f["mpb"])
    E.caja(0.17, PB_D, NIVEL - 0.34, W - 0.34, PA_D - PB_D - 0.17, 0.04, "#9a6a3a", "casa", "madera")
    for xx in (2.2, 4.5, 6.8): E.caja(xx - 0.08, PB_D + 1.4, NIVEL - 0.35, 0.16, 0.16, 0.012, "#fff1cc", "luz", "luz")
    E.luces.append([4.5, PB_D + 1.4, 2.6, 1.6, "#ffd9a0"])
    E.caja(0.5, PA_D + 0.02, NIVEL + 0.05, 4.2, 0.02, 1.0, "#bcd9e866", "casa", "vidrio"); E.caja(0.5, PA_D + 0.0, NIVEL + 1.05, 4.2, 0.06, 0.04, "#2b2d30", "casa", "metal")
    # bodega de servicio al costado, con su losa y puerta
    _puerta_principal(E, f)


def _fachada(E, fachada, f):
    """El detalle propio de cada una de las nueve fachadas."""
    MAD = "#8a5a2c"
    if fachada == "Horizonte":
        for z, h in ((NIVEL - 0.12, 0.27), (Z_PRETIL - 0.31, 0.37)):                                               # dos losas que vuelan 60 cm al frente y a los lados
            E.caja(-0.6, -0.6, z, W + 1.2, 0.6, h, "#4c4a46", "casa", "concreto_liso"); E.caja(-0.6, 0.0, z, 0.6, PA_D * 0.55, h, "#4c4a46", "casa", "concreto_liso"); E.caja(W, 0.0, z, 0.6, PA_D * 0.55, h, "#4c4a46", "casa", "concreto_liso")
        E.caja(-0.55, -0.55, NIVEL - 0.135, W + 1.1, 0.55, 0.015, "#9a6a3a", "casa", "madera")                    # plafón de madera bajo la losa
        for xx in (1.9, 4.8, 7.4): E.caja(xx - 0.06, -0.36, NIVEL - 0.14, 0.12, 0.12, 0.008, "#fff1cc", "luz", "luz")
        E.caja(5.75, -0.6, -0.3, 3.6, 0.6, 0.9, "#b59a79", "casa", "cantera"); E.caja(5.8, -0.55, 0.56, 3.5, 0.5, 0.04, "#5a4632", "casa", "tierra")
        for k in range(7): E.cil(6.1 + k * 0.5, -0.3, 0.27 + 0.05 * (k % 2), 0.55, 0.42 + 0.1 * (k % 3), "#5f8c42", "plantas", "", 7)
        for k in range(9): E.caja(3.2 + k * 0.1, -0.03, 0.0, 0.06, 0.03, 2.75, MAD, "casa", "madera")             # paño de tablillas junto a la puerta
    elif fachada == "Ladrillo":
        for a0, a1, z in ((0.6, 3.3, NIVEL + 2.6), (6.1, 8.6, NIVEL + 2.6), (4.35, 5.25, NIVEL + 2.9)):          # cerramientos de ladrillo a sardinel
            E.caja(a0 - 0.1, -0.02, z, a1 - a0 + 0.2, 0.02, 0.22, "#9c4a36", "casa", "ladrillo")
        E.caja(-0.02, -0.03, NIVEL - 0.08, W + 0.04, 0.03, 0.14, "#d9d5cc", "casa", "concreto_liso")              # cornisa entre plantas
        for xx in (3.55, 6.0): E.caja(xx, -1.75, -0.3, 0.14, 0.14, 2.85, "#3a3a3a", "casa", "metal")              # pérgola de la entrada
        E.caja(3.5, -1.8, 2.55, 2.7, 0.12, 0.16, MAD, "casa", "madera")
        for k in range(6): E.caja(3.55 + k * 0.5, -1.85, 2.71, 0.08, 1.85, 0.14, MAD, "casa", "madera")
    elif fachada == "Duela":
        huecos = [(a - 0.07, b + 0.07, NIVEL + an - 0.08, NIVEL + ce + 0.02) for l, a, b, an, ce, t in _vanos(fachada)["PA"] if l == "frente"]
        for k in range(19):                                                                                         # duela horizontal en la planta alta, cortada en las ventanas
            z = NIVEL + 0.05 + k * 0.165; x = -0.02
            for a, b in sorted((a, b) for a, b, z0, z1 in huecos if z + 0.14 > z0 and z < z1) + [(W + 0.02, W + 0.02)]:
                if a > x: E.caja(x, -0.035, z, a - x, 0.035, 0.14, "#9a6a3a", "casa", "madera")
                x = max(x, b)
        for a, b, z0, z1 in huecos:                                                                                 # marco de lámina negra que recibe la duela
            for aa in (a, b - 0.03): E.caja(aa, -0.05, z0, 0.03, 0.05, z1 - z0, "#2b2d30", "casa", "metal")
            for zz in (z0, z1 - 0.03): E.caja(a, -0.05, zz, b - a, 0.05, 0.03, "#2b2d30", "casa", "metal")
        for k in range(19): E.caja(-0.035, 0.0, NIVEL + 0.05 + k * 0.165, 0.035, 2.2, 0.14, "#9a6a3a", "casa", "madera"); E.caja(W, 0.0, NIVEL + 0.05 + k * 0.165, 0.035, 2.2, 0.14, "#9a6a3a", "casa", "madera")
        for xx in (-0.04, W): E.caja(xx, -0.04, NIVEL, 0.04, 0.04, 3.25, "#3a3a3a", "casa", "metal")
        E.caja(3.85, -1.2, 2.5, 1.9, 1.2, 0.08, "#3a3a3a", "casa", "metal"); E.caja(3.9, -1.15, 2.49, 1.8, 1.1, 0.012, "#9a6a3a", "casa", "madera")    # marquesina
    elif fachada == "Cantera":
        for xx in (3.75, 5.55): E.caja(xx, -2.1, -0.3, 0.34, 0.34, 3.0, "#bda98a", "casa", "cantera"); E.caja(xx - 0.04, -2.14, 2.6, 0.42, 0.42, 0.12, "#a8946f", "casa", "cantera")
        E.caja(3.7, -2.15, 2.72, 2.25, 0.14, 0.18, MAD, "casa", "madera")
        for k in range(6): E.caja(3.8 + k * 0.4, -2.2, 2.9, 0.1, 2.2, 0.16, MAD, "casa", "madera")
        E.caja(0.3, -0.6, -0.3, 3.2, 0.6, 0.75, "#bda98a", "casa", "cantera"); E.caja(0.36, -0.54, 0.41, 3.08, 0.48, 0.04, "#5a4632", "casa", "tierra")
        for k in range(6): E.cil(0.65 + k * 0.5, -0.3, 0.28, 0.42, 0.4 + 0.12 * (k % 2), "#6f9a4a", "plantas", "", 7)
        E.caja(-0.03, -0.03, NIVEL - 0.1, W + 0.06, 0.03, 0.16, "#bda98a", "casa", "cantera")
        for a0, a1, z0 in ((0.6, 3.3, 0.9), (6.3, 8.4, 0.9), (0.6, 3.3, NIVEL + 0.9), (6.1, 8.6, NIVEL + 0.9)):   # jambas y dintel de cantera labrada
            for aa in (a0 - 0.14, a1): E.caja(aa, -0.03, z0 - 0.1, 0.14, 0.03, 1.9, "#c8b68f", "casa", "cantera")
            E.caja(a0 - 0.2, -0.04, z0 + 1.7, a1 - a0 + 0.4, 0.04, 0.18, "#c8b68f", "casa", "cantera")
    elif fachada == "Hacienda":
        E.caja(-0.12, -0.12, Z_PRETIL - 0.3, W + 0.24, 0.12, 0.12, "#efe8da", "casa", "aplanado"); E.caja(-0.2, -0.2, Z_PRETIL - 0.18, W + 0.4, 0.2, 0.18, "#efe8da", "casa", "aplanado")   # cornisa escalonada
        for k in range(15): E.caja(0.3 + k * 0.6, -0.34, NIVEL - 0.05, 0.14, 0.34, 0.2, "#5a3e2b", "casa", "madera")  # cabezas de viga
        E.caja(-0.04, -0.04, NIVEL + 0.15, W + 0.08, 0.04, 0.06, "#efe8da", "casa", "aplanado")
        for xx in (3.55, 5.55): E.caja(xx, -0.5, -0.3, 0.5, 0.5, 3.05, "#efe8da", "casa", "aplanado")              # portada de la entrada
        E.caja(3.45, -0.6, 2.75, 2.7, 0.6, 0.4, "#efe8da", "casa", "aplanado"); E.caja(3.4, -0.65, 3.15, 2.8, 0.65, 0.08, "#b5613c", "casa", "teja")
        for a0, a1, z0 in ((0.6, 3.3, 0.9), (6.3, 8.4, 0.9), (0.6, 3.3, NIVEL + 0.9), (6.1, 8.6, NIVEL + 0.9)):
            for aa, bb in ((a0 - 0.5, a0 - 0.06), (a1 + 0.06, a1 + 0.5)):                                         # contraventanas de madera con tablas
                E.caja(aa, -0.045, z0 - 0.02, bb - aa, 0.045, 1.74, "#5a3e2b", "casa", "madera")
                for zz in (z0 + 0.25, z0 + 0.85, z0 + 1.45): E.caja(aa, -0.06, zz, bb - aa, 0.015, 0.07, "#4a3222", "casa", "madera")
            E.caja(a0 - 0.1, -0.02, z0 + 1.7, a1 - a0 + 0.2, 0.02, 0.12, "#efe8da", "casa", "aplanado")
        E.caja(-0.02, -0.02, -0.3, W + 0.04, 0.02, 1.1, "#c98f6b", "casa", "aplanado")                             # guardapolvo de color
    elif fachada == "Marco":
        E.caja(-0.6, -0.75, -0.3, 0.6, 0.75, Z_PRETIL + 0.36, "#3b3b3b", "casa", "concreto_liso"); E.caja(W, -0.75, -0.3, 0.6, 0.75, Z_PRETIL + 0.36, "#3b3b3b", "casa", "concreto_liso")
        E.caja(-0.6, -0.75, Z_PRETIL - 0.44, W + 1.2, 0.75, 0.5, "#3b3b3b", "casa", "concreto_liso")
        E.caja(0.0, -0.7, Z_PRETIL - 0.455, W, 0.7, 0.015, "#9a6a3a", "casa", "madera")                           # plafón de madera del marco
        for xx in (1.5, 4.5, 7.5): E.caja(xx - 0.06, -0.4, Z_PRETIL - 0.46, 0.12, 0.12, 0.006, "#fff1cc", "luz", "luz")
        E.caja(0.0, -0.7, NIVEL - 0.1, W, 0.7, 0.14, "#3b3b3b", "casa", "concreto_liso")                           # ceja entre plantas
        for k in range(12): E.caja(5.6 + k * 0.1, -0.03, 0.0, 0.06, 0.03, 2.75, MAD, "casa", "madera")
    elif fachada == "Lamas":
        for z in (NIVEL + 0.18, NIVEL + 3.2): E.caja(0.2, -0.36, z, W - 0.4, 0.05, 0.06, "#3a3a3a", "casa", "metal")
        for k in range(29): E.caja(0.25 + k * 0.3, -0.42, NIVEL + 0.12, 0.07, 0.16, 3.2, MAD, "casa", "madera")   # lamas verticales de madera
        for xx in (0.2, W - 0.25): E.caja(xx, -0.36, NIVEL + 0.18, 0.05, 0.36, 0.06, "#3a3a3a", "casa", "metal"); E.caja(xx, -0.36, NIVEL + 3.2, 0.05, 0.36, 0.06, "#3a3a3a", "casa", "metal")
        E.caja(3.75, -1.3, 2.5, 2.1, 1.3, 0.1, "#55534f", "casa", "concreto_liso")                                # marquesina de concreto
        E.caja(-0.02, -0.03, NIVEL - 0.06, W + 0.04, 0.03, 0.12, "#55534f", "casa", "concreto_liso")
    elif fachada == "Concreto":
        for zz in (0.75, 1.85, NIVEL - 0.05, NIVEL + 1.1, NIVEL + 2.2): E.caja(0, -0.006, zz, W, 0.006, 0.02, "#7f7f7a", "casa", "concreto_liso")     # juntas de cimbra
        for xx in (2.25, 4.5, 6.75): E.caja(xx - 0.01, -0.006, -0.3, 0.02, 0.006, Z_PRETIL + 0.3, "#7f7f7a", "casa", "concreto_liso")
        for xx in (0.55, 1.7, 2.8, 3.95, 5.05, 6.2, 7.3, 8.45):                                                    # moños de la cimbra
            for zz in (0.3, 1.3, 2.4, NIVEL + 0.5, NIVEL + 1.6, NIVEL + 2.7): E.caja(xx - 0.02, -0.004, zz, 0.04, 0.004, 0.04, "#6c6c68", "casa", "concreto_liso")
        E.caja(3.7, -1.4, 2.45, 2.2, 1.4, 0.05, "#1e1e1e", "casa", "metal")                                       # marquesina de placa de acero
        E.caja(6.0, -0.5, -0.3, 2.9, 0.5, 0.6, "#8f8f8a", "casa", "concreto_liso"); E.caja(6.05, -0.45, 0.26, 2.8, 0.4, 0.04, "#5a4632", "casa", "tierra")
        for k in range(5): E.cil(6.4 + k * 0.55, -0.25, 0.27, 0.3, 0.55 + 0.1 * (k % 2), "#4f7d3a", "plantas", "", 7)
    else:  # Celosía
        for i in range(20):
            for j in range(7): E.caja(0.15 + i * 0.44, -0.4, NIVEL + 0.2 + j * 0.44, 0.3, 0.12, 0.3, "#c4704f", "casa", "ladrillo_liso")
        for i in range(21): E.caja(0.06 + i * 0.44, -0.37, NIVEL + 0.2, 0.08, 0.06, 2.94, "#b3614a", "casa", "ladrillo_liso")
        for j in range(8): E.caja(0.1, -0.37, NIVEL + 0.11 + j * 0.44, W - 0.2, 0.06, 0.08, "#b3614a", "casa", "ladrillo_liso")
        E.caja(0.0, -0.46, NIVEL + 0.02, W, 0.46, 0.09, "#55534f", "casa", "concreto_liso"); E.caja(0.0, -0.46, NIVEL + 3.19, W, 0.46, 0.09, "#55534f", "casa", "concreto_liso")
        E.caja(-0.02, -0.03, NIVEL - 0.08, W + 0.04, 0.03, 0.1, "#c4704f", "casa", "ladrillo_liso")


def _cascaron(fachada, f):
    """La casa vista de lejos: volúmenes, cristales planos y el rasgo de la fachada."""
    E = Pieza(); V = "#9fb4c2"
    E.caja(0, 0, -0.3, W, PB_D, NIVEL + 0.3, f["pb"], "casa", f["mpb"]); E.caja(0, 0, NIVEL, W, PA_D, Z_PRETIL - NIVEL, f["pa"], "casa", f["mpa"])
    E.caja(-0.04, -0.04, Z_PRETIL, W + 0.08, PA_D + 0.08, 0.06, f["remate"], "casa", "concreto_liso"); E.caja(0.19, 0.19, Z_PRETIL - 0.4, W - 0.38, PA_D - 0.38, 0.47, "#d8d4cb", "casa", "azotea")
    E.cil(W - 1.25, PA_D - 1.45, 0.56, Z_AZ + 0.9, 1.3, "#2c2c2c", "casa", "plastico", 8)
    vanos = _vanos(fachada)
    for niv, D, z0 in (("PB", PB_D, 0.0), ("PA", PA_D, NIVEL)):
        for lado, a, b, an, ce, t in vanos[niv]:
            if lado in ("frente", "fondo"): E.muro(lado, D, a, b, -0.012, 0.0, z0 + an, ce - an, V, "casa", "vidrio_lejos")
    E.caja(4.25, -0.012, 0, 1.1, 0.012, 2.3, f["puerta"], "casa", "madera")
    for xx in (0.9, 8.1): E.caja(xx - 0.15, PA_D - 0.3, -0.3, 0.3, 0.3, NIVEL, f["pb"], "casa", f["mpb"])
    if fachada == "Horizonte":
        for z, h in ((NIVEL - 0.12, 0.27), (Z_PRETIL - 0.31, 0.37)): E.caja(-0.6, -0.6, z, W + 1.2, 0.6 + PA_D * 0.55, h, "#4c4a46", "casa", "concreto_liso")
    elif fachada == "Duela": E.caja(-0.03, -0.035, NIVEL + 0.05, W + 0.06, 0.035, 3.1, "#9a6a3a", "casa", "madera")
    elif fachada == "Marco":
        E.caja(-0.6, -0.75, -0.3, 0.6, 0.75, Z_PRETIL + 0.36, "#3b3b3b", "casa", "concreto_liso"); E.caja(W, -0.75, -0.3, 0.6, 0.75, Z_PRETIL + 0.36, "#3b3b3b", "casa", "concreto_liso"); E.caja(-0.6, -0.75, Z_PRETIL - 0.44, W + 1.2, 0.75, 0.5, "#3b3b3b", "casa", "concreto_liso")
    elif fachada == "Lamas": E.caja(0.25, -0.42, NIVEL + 0.12, W - 0.5, 0.1, 3.2, "#7a5230", "casa", "madera")
    elif fachada == "Celosía": E.caja(0.1, -0.4, NIVEL + 0.15, W - 0.2, 0.1, 3.1, "#b86a4c", "casa", "ladrillo_liso")
    elif fachada == "Hacienda": E.caja(-0.2, -0.2, Z_PRETIL - 0.3, W + 0.4, 0.2, 0.3, "#efe8da", "casa", "aplanado")
    elif fachada == "Cantera": E.caja(3.7, -2.2, 2.7, 2.3, 2.2, 0.35, "#8a5a2c", "casa", "madera")
    elif fachada == "Ladrillo": E.caja(3.5, -1.85, 2.55, 2.7, 1.85, 0.3, "#8a5a2c", "casa", "madera")
    return E.P


def bodega_hd(fachada):
    """La bodega de servicio del costado (sólo en lotes de 12.4 m de frente o más): pieza aparte, del color de la casa."""
    f = FACH.get(fachada, FACH["Concreto"]); E = Pieza(); bx0, by0, bx1, by1 = CP.BODEGA_EXT
    E.caja(bx0, by0, -0.3, bx1 - bx0, by1 - by0, 2.75, f["pb"], "casa", f["mpb"]); E.caja(bx0 - 0.06, by0 - 0.06, 2.45, bx1 - bx0 + 0.12, by1 - by0 + 0.12, 0.12, "#55534f", "casa", "concreto_liso")
    lejos = [list(p) for p in E.P]
    E.caja(bx0 + 0.45, by0 - 0.03, 0.0, 0.8, 0.03, 2.05, "#d9d5cc", "casa", "metal"); E.caja(bx0 + 1.13, by0 - 0.05, 0.95, 0.03, 0.02, 0.12, "#8a8a8a", "casa", "acero")
    E.caja(W + 0.02, 5.7, 0.9, 0.25, 0.5, 0.6, "#e6e6e6", "casa", "acero"); E.caja(W + 0.05, 6.4, 0.0, 0.3, 0.3, 1.2, "#d0d0d0", "casa", "acero")       # calentador de paso y tanque
    return dict(lod0=E.P, lod1=lejos, luces=[])

_CACHE = {}
def casa_hd(fachada):
    if fachada not in FACH: fachada = "Concreto"
    if fachada in _CACHE: return _CACHE[fachada]
    f = FACH[fachada]; E = Pieza()
    _estructura(E, fachada, f); _exterior_comun(E, fachada, f); _fachada(E, fachada, f)
    _CACHE[fachada] = dict(lod0=E.P, lod1=_cascaron(fachada, f), luces=E.luces)
    return _CACHE[fachada]


if __name__ == "__main__":
    for n in NOMBRES:
        c = casa_hd(n); print(f"{n:10s} lod0 {len(c['lod0']):5d} piezas · lod1 {len(c['lod1']):3d} · luces {len(c['luces'])}")
