"""N6 · escenas para el creador de renders (public/render/render3d.js): calles, casas con sus nueve fachadas, acceso, bulevar, parque,
pista, club, interiores y la vista aérea de todo el fraccionamiento. Escribe public/datos/escenas/<id>.json y el índice.
Prisma: [puntos (x, y), z, alto, color "#rrggbb[aa]", grupo, material]. Metros; z = 0 es el piso de las casas; el suelo está en -0.32."""
import os, sys, json, math, random
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import n6_casa3d as C3D, n6_casa_planta as CP
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..")); DAT = os.path.join(RAIZ, "public", "datos"); OUT = os.path.join(DAT, "escenas")
os.makedirs(OUT, exist_ok=True)

COL = dict(pasto="#86b35f", pasto2="#7aa855", asfalto="#5c5c5c", banqueta="#c6c2b9", guarnicion="#a9a59d", cochera="#d0cdc5", andador="#dad7d0", tierra="#c9b89a",
           grava="#b9b3a8", vidrio="#9ec6dd8c", vidrio_osc="#4e6f8ac0", ventana_noche="#ffd58e", madera="#8a5a2c", marco="#33363a", losa="#55534f", azotea="#c6c2ba", pretil="#d9d5cd",
           tronco="#6a4b2d", copa=["#4f8f3c", "#5a9a44", "#467f36", "#5f9e4b"], poste="#3a3a3a", luz="#fff1cc", acero="#b3bac1", piel="#d9b08c", ropa=["#3d5a80", "#9b2226", "#2a9d8f", "#e9c46a", "#f4f1de", "#6d597a"],
           auto=["#2b2b2b", "#d8d8d8", "#8c1c13", "#1f3a5f", "#b7b7b7", "#f2f2f2"], agua="#7fb6d6", arena="#e2d3b3", cancha="#b94a3c", cancha_l="#f1f1f1", bordo="#9a8c6c")
FACH = {  # cuerpo PB, cuerpo PA
    "Horizonte": ("#e4d9c6", "#e4d9c6"), "Ladrillo": ("#d8cfc2", "#b3563f"), "Duela": ("#ece6da", "#ece6da"), "Cantera": ("#d6c6a4", "#d6c6a4"), "Hacienda": ("#f5f1e8", "#f5f1e8"),
    "Marco": ("#d2d2cf", "#d2d2cf"), "Lamas": ("#e9e2d4", "#e9e2d4"), "Concreto": ("#a9a9a4", "#a9a9a4"), "Celosía": ("#e3d4c0", "#e3d4c0")}
SEQ = ["Cantera", "Ladrillo", "Lamas", "Marco", "Hacienda", "Concreto", "Celosía", "Duela", "Horizonte"]
W, PB_D, PA_D, FRENTE, LOTE_W, LOTE_D = 9.0, 12.0, 15.0, 5.5, 12.7, 25.8

class Escena:
    def __init__(self, nombre): self.P = []; self.luces = []; self.ramas = []; self.copas = []; self.nombre = nombre; self.rnd = random.Random(hash(nombre) & 0xffff)
    def rama_seg(self, p0, p1, r0, r1, color): self.ramas.append([round(p0[0], 3), round(p0[1], 3), round(p0[2], 3), round(p1[0], 3), round(p1[1], 3), round(p1[2], 3), round(r0, 3), round(r1, 3), color])
    def copa(self, c, rx, ry, rz, color): self.copas.append([round(c[0], 2), round(c[1], 2), round(c[2], 2), round(rx, 2), round(ry, 2), round(rz, 2), color])
    def prisma(self, pts, z, h, color, grupo="", mat=""):
        if h <= 0: return
        self.P.append([[[round(x, 3), round(y, 3)] for x, y in pts], round(z, 3), round(h, 3), color, grupo, mat])
    def caja(self, x, y, z, w, d, h, color, grupo="", mat="", rot=0.0, px=None, py=None):
        pts = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
        if rot: pts = girar(pts, rot, x if px is None else px, y if py is None else py)
        self.prisma(pts, z, h, color, grupo, mat)
    def cil(self, cx, cy, r, z, h, color, grupo="", mat="", n=10, fase=0.0):
        self.prisma([(cx + r * math.cos(2 * math.pi * k / n + fase), cy + r * math.sin(2 * math.pi * k / n + fase)) for k in range(n)], z, h, color, grupo, mat)
    def luz(self, x, y, z, r=2.0, color="#ffd9a0"): self.luces.append([round(x, 2), round(y, 2), round(z, 2), r, color])
    # ---- elementos ----
    def suelo(self, x0, y0, x1, y1, z, color, grupo="suelo"): self.caja(x0, y0, z - 0.04, x1 - x0, y1 - y0, 0.04, color, grupo, "suelo")
    def nogal(self, x, y, esc=1.0, iluminado=False, alza=0.0, semilla=None):
        """Nogal pecanero adulto, generado por semilla (cada uno distinto): tronco encalado hasta 1 m, corteza gris-café, horqueta a 2.3–3.3 m
        en 2 a 4 ramas madre que se abren dos veces más, puntas que cuelgan y copa abierta más ancha que alta (≈ 10 m de alto × 12 de ancho).
        Las ramas van en self.ramas (cilindros inclinados, para el render fotorrealista) y las hojas en self.copas (racimos elipsoidales);
        además deja lóbulos de copa en prismas (grupo arboles_lod) para el visor de maqueta."""
        rn = random.Random(semilla if semilla is not None else (round(x * 7.3 + y * 13.1, 2))); k = (0.88 + 0.28 * rn.random()) * esc
        BARK = rn.choice(["#7a6a58", "#6f6052", "#80705e", "#75665a"]); CAL = "#e9e7e0"; r0 = 0.25 * k * (0.9 + 0.25 * rn.random())
        h_h = (2.3 + 1.0 * rn.random()) * k + alza; lean = rn.uniform(0.0, 0.07); laz = rn.random() * 6.28; z0 = -0.36
        top = (x + lean * h_h * math.cos(laz), y + lean * h_h * math.sin(laz), z0 + h_h); p1 = (x + lean * 1.0 * math.cos(laz), y + lean * 1.0 * math.sin(laz), z0 + 1.0)
        self.rama_seg((x, y, z0), p1, r0 * 1.12, r0 * 1.0, CAL); self.rama_seg(p1, top, r0 * 1.0, r0 * 0.78, BARK)
        self.cil(x, y, r0 * 1.1, z0, 1.0, CAL, "arboles", n=8); self.cil(x, y, r0 * 0.95, z0 + 0.98, h_h - 0.98, BARK, "arboles", n=8)     # el tronco también en prismas (visor de maqueta)
        verde = rn.choice(COL["copa"]); clusters = []
        def rama(p, az, tilt, L, rr, nivel):
            d = (math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), math.cos(tilt))
            mid = (p[0] + d[0] * L * 0.55, p[1] + d[1] * L * 0.55, p[2] + d[2] * L * 0.55)
            t2 = min(1.75, tilt + 0.18 + 0.12 * nivel); d2 = (math.sin(t2) * math.cos(az), math.sin(t2) * math.sin(az), math.cos(t2))
            end = (mid[0] + d2[0] * L * 0.45, mid[1] + d2[1] * L * 0.45, mid[2] + d2[2] * L * 0.45)
            self.rama_seg(p, mid, rr, rr * 0.8, BARK); self.rama_seg(mid, end, rr * 0.8, rr * (0.55 if nivel < 3 else 0.35), BARK)
            if nivel < 3:
                n = rn.choice([2, 2, 3]) if nivel > 1 else rn.choice([2, 3, 3])
                for i in range(n):
                    az2 = az + (i - (n - 1) / 2) * rn.uniform(0.55, 0.95) + rn.uniform(-0.2, 0.2); t3 = max(0.3, min(1.55, tilt + rn.uniform(-0.2, 0.4)))
                    rama(end, az2, t3, L * rn.uniform(0.62, 0.78), rr * 0.58, nivel + 1)
                if nivel == 1 and rn.random() < 0.7: rama(mid, az + rn.uniform(-1.2, 1.2), max(0.4, tilt + rn.uniform(-0.1, 0.5)), L * 0.5, rr * 0.45, 2)
                if nivel == 2: clusters.append((end, 0.9 * k))
            else:
                clusters.append((end, (0.95 + 0.35 * rn.random()) * k)); clusters.append((mid, 0.75 * k))
        n_m = rn.choice([2, 3, 3, 3, 4]); az0 = rn.random() * 6.28
        for i in range(n_m): rama(top, az0 + i * 6.28 / n_m + rn.uniform(-0.35, 0.35), rn.uniform(0.45, 0.85), (3.0 + 1.5 * rn.random()) * k, r0 * 0.62, 1)
        for c, rr in clusters: self.copa((c[0], c[1], c[2] + 0.2 * rr), rr * 1.25, rr * 1.25, rr * 0.85, verde)
        # lóbulos LOD (sólo para el visor de maqueta; el render fotorrealista los ignora)
        xs = [c[0] for c, _ in clusters] or [x]; ys = [c[1] for c, _ in clusters] or [y]; zs = [c[2] for c, _ in clusters] or [top[2]]
        cx_, cy_ = sum(xs) / len(xs), sum(ys) / len(ys); R_ = max(2.5, max(math.hypot(a - cx_, b - cy_) for a, b in zip(xs, ys)) + 0.8 * k); zl, zh = min(zs) - 0.8 * k, max(zs) + 1.2 * k
        for j in range(5):
            a = az0 + j * 1.26; self.cil(cx_ + 0.45 * R_ * math.cos(a), cy_ + 0.45 * R_ * math.sin(a), 0.6 * R_, zl + (zh - zl) * 0.1, (zh - zl) * 0.8, verde + "fa", "arboles_lod", n=8, fase=rn.random())
        self.cil(cx_, cy_, 0.5 * R_, zl + (zh - zl) * 0.45, (zh - zl) * 0.55, verde + "fa", "arboles_lod", n=8)
        if iluminado: self.luz(x, y, 1.2, 1.6 * esc, "#ffe9b0")
        return
        r = self.rnd; k = (r.random() * 0.25 + 0.88) * esc; fase = r.random() * 6.28
        self.cil(x, y, 0.32 * k, -0.36, 2.7 * k + alza, COL["tronco"], "arboles", n=8, fase=fase)
        self.cil(x, y, 0.42 * k, -0.36, 0.5, "#5a3f26", "arboles", n=8, fase=fase)
        ramas = []
        for j in range(3):
            a = fase + j * 2.1 + r.random() * 0.5; d = 0.45 * k
            bx, by = x + d * math.cos(a), y + d * math.sin(a); ramas.append((bx, by, a))
            self.cil(bx, by, 0.17 * k, 2.3 * k + alza, (2.0 + r.random() * 0.8) * k, "#6f5033", "arboles", n=6)
        cols = COL["copa"]
        for j in range(7):
            a = fase + j * 0.9 + r.random() * 0.6; d = (0.4 + r.random() * 2.2) * k
            rr = (2.0 + r.random() * 1.5) * k; z = (3.6 + r.random() * 3.6) * k + alza; h = (2.2 + r.random() * 1.4) * k
            self.cil(x + d * math.cos(a), y + d * math.sin(a), rr, z, h, cols[(j + int(fase * 3)) % len(cols)] + "fa", "arboles", n=9, fase=r.random())
        self.cil(x + r.uniform(-0.6, 0.6) * k, y + r.uniform(-0.6, 0.6) * k, 1.7 * k, 8.4 * k + alza, 2.0 * k, cols[int(fase * 5) % len(cols)] + "fa", "arboles", n=8, fase=r.random())
        if iluminado: self.luz(x, y, 1.2, 1.6 * esc, "#ffe9b0")
    def nogal_simple(self, x, y, h=10.0):
        k = max(0.5, min(1.2, h / 11)); r = self.rnd; col = r.choice(COL["copa"]); col2 = r.choice(COL["copa"]); a = r.random() * 6.28
        self.cil(x, y, 0.3, -0.36, 4.0 * k, COL["tronco"], "arboles", n=6)
        self.cil(x + 0.9 * k * math.cos(a), y + 0.9 * k * math.sin(a), 3.9 * k, 3.6 * k, 4.2 * k, col, "arboles", n=8, fase=a)
        self.cil(x - 0.8 * k * math.cos(a), y - 0.8 * k * math.sin(a), 3.0 * k, 6.2 * k, 3.4 * k, col2, "arboles", n=7, fase=a + 1)
    def arbotante(self, x, y, h=6.0, brazo=1.3, lado=1, doble=False, noche=False):
        self.cil(x, y, 0.08, -0.32, h, COL["poste"], "luz", n=6)
        for s in ((1, -1) if doble else (lado,)):
            self.caja(min(x, x + s * brazo), y - 0.05, h - 0.1, brazo, 0.1, 0.1, COL["poste"], "luz")
            self.caja(x + s * brazo - 0.3 if s > 0 else x - brazo - 0.0, y - 0.15, h - 0.25, 0.6, 0.3, 0.15, COL["luz"] if noche else "#e6e6e6", "luz", "luz" if noche else "")
            if noche: self.luz(x + s * brazo, y, h - 0.3, 2.6)
    def auto(self, x, y, rot=0.0, color=None):
        """Auto compacto de 4.5 m: carrocería baja, cofre, cabina con cristales oscuros, cajuela, defensas, faros, espejos y llantas."""
        c = color or self.rnd.choice(COL["auto"]); z = -0.32
        R = lambda dx, dy, zz, w, d, h, col, mat="": self.caja(x + dx, y + dy, z + zz, w, d, h, col, "autos", mat, rot=rot, px=x, py=y)
        R(0.15, 0.08, 0.32, 4.2, 1.7, 0.55, c)                                   # carrocería
        R(0.15, 0.0, 0.42, 4.2, 1.85, 0.3, c)                                    # ensanche de los costados
        R(0.2, 0.15, 0.87, 1.0, 1.55, 0.08, c)                                   # cofre
        R(1.25, 0.14, 0.87, 2.2, 1.58, 0.1, "#1a1a1a")                           # base de los cristales
        R(1.3, 0.16, 0.95, 2.1, 1.54, 0.52, COL["vidrio_osc"])                   # cabina (cristales)
        R(1.55, 0.14, 1.45, 1.6, 1.58, 0.08, c)                                  # techo
        R(3.45, 0.15, 0.87, 0.9, 1.55, 0.08, c)                                  # cajuela
        R(-0.05, 0.1, 0.3, 0.2, 1.65, 0.25, "#2a2a2a"); R(4.35, 0.1, 0.3, 0.2, 1.65, 0.25, "#2a2a2a")   # defensas
        R(0.02, 0.18, 0.62, 0.08, 0.32, 0.14, "#fff4d6"); R(0.02, 1.35, 0.62, 0.08, 0.32, 0.14, "#fff4d6")   # faros
        R(4.4, 0.18, 0.62, 0.08, 0.28, 0.12, "#c8102e"); R(4.4, 1.39, 0.62, 0.08, 0.28, 0.12, "#c8102e")     # calaveras
        R(1.35, -0.12, 1.0, 0.18, 0.14, 0.1, c); R(1.35, 1.83, 1.0, 0.18, 0.14, 0.1, c)                      # espejos
        for dx in (0.75, 3.6):
            for dy in (-0.02, 1.72): R(dx - 0.33, dy, 0.0, 0.66, 0.15, 0.62, "#222222"); R(dx - 0.18, dy + 0.02, 0.15, 0.36, 0.1, 0.32, "#9a9a9a")   # llantas y rines
    def auto_luces(self, x, y, rot=0.0):
        for dy in (0.3, 1.55):
            px, py = girar([(x + 4.5, y + dy)], rot, x, y)[0]; self.luz(px, py, 0.4, 1.2, "#fff4d6")
    def persona(self, x, y, h=1.7, color=None, rot=None, z0=-0.32):
        """Figura humana sencilla pero proporcionada: piernas, torso, brazos, cuello, cabeza y pelo, con un paso de caminar."""
        r = self.rnd; k = h / 1.7; c = color or r.choice(COL["ropa"]); pant = r.choice(["#2b2f3a", "#4a4a4a", "#5b6b8c", "#d9cfc0", "#2f2f2f"]); pelo = r.choice(["#2a1d14", "#5a3a22", "#1a1a1a", "#8a6a4a", "#c9b08a"])
        a = r.random() * 6.28 if rot is None else rot; ca, sa = math.cos(a), math.sin(a); paso = 0.14 * k
        def P(dx, dy): return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
        for s_ in (-1, 1):
            px, py = P(s_ * paso, s_ * 0.11 * k); self.cil(px, py, 0.075 * k, z0, 0.78 * k, pant, "gente", n=6)                 # piernas (una adelante, otra atrás)
            px, py = P(s_ * paso * 1.2, s_ * 0.11 * k); self.caja(px - 0.06 * k, py - 0.05 * k, z0, 0.22 * k, 0.1 * k, 0.05 * k, "#1e1e1e", "gente", rot=a, px=px, py=py)   # zapatos
        self.caja(x - 0.17 * k, y - 0.11 * k, z0 + 0.78 * k, 0.34 * k, 0.22 * k, 0.6 * k, c, "gente", rot=a, px=x, py=y)        # torso
        for s_ in (-1, 1):
            px, py = P(-s_ * paso * 0.8, s_ * 0.23 * k); self.cil(px, py, 0.05 * k, z0 + 0.8 * k, 0.55 * k, c if r.random() < 0.6 else COL["piel"], "gente", n=5)   # brazos
        self.cil(x, y, 0.055 * k, z0 + 1.38 * k, 0.09 * k, COL["piel"], "gente", n=6)                                               # cuello
        self.cil(x, y, 0.11 * k, z0 + 1.46 * k, 0.22 * k, COL["piel"], "gente", n=8)                                                 # cabeza
        self.cil(x, y, 0.115 * k, z0 + 1.6 * k, 0.1 * k, pelo, "gente", n=8)                                                         # pelo
    def perro(self, x, y, rot=None, color=None):
        """Un perro mediano: cuerpo, cabeza, hocico, orejas, cola y cuatro patas."""
        r = self.rnd; c = color or r.choice(["#8a6a4a", "#d9c7a8", "#3a3a3a", "#f1e6d0", "#b8864e"]); a = r.random() * 6.28 if rot is None else rot
        self.caja(x - 0.35, y - 0.13, -0.32 + 0.3, 0.7, 0.26, 0.26, c, "gente", rot=a, px=x, py=y)                                 # cuerpo
        self.caja(x + 0.3, y - 0.1, -0.32 + 0.45, 0.22, 0.2, 0.2, c, "gente", rot=a, px=x, py=y)                                    # cabeza
        self.caja(x + 0.5, y - 0.06, -0.32 + 0.47, 0.14, 0.12, 0.1, "#2a2a2a" if c == "#3a3a3a" else "#6a4a2a", "gente", rot=a, px=x, py=y)   # hocico
        for s_ in (-1, 1): self.caja(x + 0.3, y + s_ * 0.1 - 0.03, -0.32 + 0.62, 0.08, 0.06, 0.12, c, "gente", rot=a, px=x, py=y)   # orejas
        self.caja(x - 0.5, y - 0.03, -0.32 + 0.42, 0.18, 0.06, 0.06, c, "gente", rot=a, px=x, py=y)                                  # cola
        for dx in (-0.25, 0.22):
            for dy in (-0.08, 0.08): self.caja(x + dx - 0.04, y + dy - 0.04, -0.32, 0.08, 0.08, 0.32, c, "gente", rot=a, px=x, py=y)   # patas
    def flores(self, x, y, w, d, n=10):
        for k in range(n):
            px, py = x + self.rnd.random() * w, y + self.rnd.random() * d
            self.cil(px, py, 0.1, -0.33, 0.25, "#4f7d3a", "plantas", n=5); self.cil(px, py, 0.08, -0.08, 0.08, self.rnd.choice(["#e63946", "#f4a261", "#ffd166", "#ef476f", "#f8f4e3", "#9b5de5"]), "plantas", n=6)
    def arbusto(self, x, y, r=0.5, h=0.7, color=None):
        self.cil(x, y, r, -0.34, h, color or self.rnd.choice(["#6f9a4a", "#5f8c42", "#8aa85e", "#4f7d3a"]), "plantas", n=7, fase=self.rnd.random())
    def arbolito(self, x, y, h=3.2):
        c = self.rnd.choice(["#7fae5a", "#9bbf6a", "#6a9c4e"]); f = self.rnd.random()
        self.cil(x, y, 0.08, -0.34, h * 0.45, "#7a5a3a", "plantas", n=5); self.cil(x, y, h * 0.30, h * 0.4, h * 0.4, c, "plantas", n=10, fase=f); self.cil(x, y, h * 0.2, h * 0.75, h * 0.28, c, "plantas", n=10, fase=f)
    def farol(self, x, y, h=3.5, noche=False):
        self.cil(x, y, 0.05, -0.34, h, COL["poste"], "luz", n=5); self.caja(x - 0.14, y - 0.14, h - 0.05, 0.28, 0.28, 0.3, COL["luz"] if noche else "#eaeaea", "luz", "luz" if noche else "")
        if noche: self.luz(x, y, h + 0.1, 1.8)
    def pergola(self, x, y, w, d, h=2.8, rot=0.0):
        for dx, dy in ((0.1, 0.1), (w - 0.3, 0.1), (0.1, d - 0.3), (w - 0.3, d - 0.3)): self.caja(x + dx, y + dy, -0.34, 0.2, 0.2, h, "#5a4632", "mob", rot=rot, px=x, py=y)
        self.caja(x, y, h - 0.34, w, 0.2, 0.25, "#5a4632", "mob", rot=rot, px=x, py=y); self.caja(x, y + d - 0.2, h - 0.34, w, 0.2, 0.25, "#5a4632", "mob", rot=rot, px=x, py=y)
        k = 0.0
        while k < w: self.caja(x + k, y, h - 0.1, 0.12, d, 0.14, "#5a4632", "mob", rot=rot, px=x, py=y); k += 0.5
    def juegos(self, x, y):
        """Área de juegos de 16 × 11 con piso de hule de colores: columpios, resbaladilla, trepador, sube y baja y casita."""
        r = self.rnd
        self.caja(x, y, -0.36, 16, 11, 0.03, "#5fa8d3", "suelo", "suelo"); self.caja(x + 2, y + 1.5, -0.35, 7, 8, 0.01, "#7bc96f", "suelo", "suelo"); self.caja(x + 10, y + 2, -0.35, 5, 5, 0.01, "#f4a261", "suelo", "suelo")
        for xx, yy in ((x + 2, y + 2), (x + 8, y + 2), (x + 2, y + 7), (x + 8, y + 7)): self.caja(xx, yy, -0.36, 0.14, 0.14, 2.5, "#e63946", "mob")
        self.caja(x + 2, y + 2, 2.4, 6.1, 0.12, 0.12, "#e63946", "mob"); self.caja(x + 2, y + 7, 2.4, 6.1, 0.12, 0.12, "#e63946", "mob"); self.caja(x + 2, y + 2, 2.4, 0.12, 5.1, 0.12, "#e63946", "mob"); self.caja(x + 8, y + 2, 2.4, 0.12, 5.1, 0.12, "#e63946", "mob")
        for xx in (x + 3.5, x + 5.0, x + 6.5):                                                                         # columpios
            self.caja(xx, y + 2.4, 0.15, 0.5, 0.2, 0.05, "#ffd166", "mob"); self.caja(xx + 0.02, y + 2.45, 0.2, 0.025, 0.025, 2.2, "#8a8a8a", "mob"); self.caja(xx + 0.45, y + 2.45, 0.2, 0.025, 0.025, 2.2, "#8a8a8a", "mob")
        self.caja(x + 11, y + 3, -0.36, 1.4, 1.4, 2.0, "#118ab2", "mob"); self.caja(x + 10.9, y + 2.9, 1.9, 1.6, 1.6, 0.1, "#ef476f", "mob")       # torre
        for k in range(5): self.caja(x + 11.2, y + 2.95 - 0.02, -0.36 + 0.3 + k * 0.4, 1.0, 0.04, 0.04, "#ffd166", "mob")                     # escalera
        self.caja(x + 12.4, y + 3.3, 0.9, 2.6, 0.8, 0.12, "#ffd166", "mob"); self.caja(x + 14.8, y + 3.3, -0.36, 0.3, 0.8, 1.2, "#ffd166", "mob")   # resbaladilla
        self.caja(x + 12.4, y + 3.3, 1.0, 2.6, 0.06, 0.25, "#ef476f", "mob"); self.caja(x + 12.4, y + 4.04, 1.0, 2.6, 0.06, 0.25, "#ef476f", "mob")
        self.caja(x + 2, y + 9.2, -0.36, 2.4, 0.3, 0.7, "#06d6a0", "mob"); self.caja(x + 2.2, y + 9.0, 0.3, 2.0, 0.7, 0.1, "#ffd166", "mob")      # sube y baja
        for k in range(6): self.caja(x + 10.5 + k * 0.7, y + 8.5, -0.36, 0.08, 0.08, 1.0 + 0.2 * k, "#118ab2", "mob")                          # trepador de barras
        self.caja(x + 10.5, y + 8.5, 1.5, 4.2, 0.08, 0.08, "#ef476f", "mob")
        self.caja(x + 5, y + 9.5, -0.36, 1.6, 1.4, 1.5, "#f4a261", "mob"); self.caja(x + 4.9, y + 9.4, 1.4, 1.8, 1.6, 0.1, "#e63946", "mob")       # casita
    # ================= objetos de realismo =================
    def poste_senal(self, x, y, tipo="alto", rot=0.0):
        """Señal vertical: alto (octágono rojo), velocidad 30 (círculo blanco), nomenclatura (placa verde), parque (placa café)."""
        self.cil(x, y, 0.03, -0.32, 2.4, "#7a7a7a", "mob", n=5)
        if tipo == "alto": self.cil(x, y + 0.03, 0.35, 2.0, 0.06, "#c8102e", "mob", n=8)
        elif tipo == "velocidad": self.cil(x, y + 0.03, 0.3, 2.0, 0.06, "#f4f4f4", "mob", n=12); self.cil(x, y + 0.03, 0.31, 2.03, 0.02, "#c8102e", "mob", n=12)
        elif tipo == "nomenclatura": self.caja(x - 0.45, y, 2.1, 0.9, 0.03, 0.22, "#1f6f43", "mob", rot=rot, px=x, py=y); self.caja(x - 0.4, y - 0.005, 2.14, 0.8, 0.04, 0.14, "#f4f4f4", "mob", rot=rot, px=x, py=y)
        else: self.caja(x - 0.6, y, 1.4, 1.2, 0.04, 0.8, "#6b4f2a", "mob", rot=rot, px=x, py=y); self.caja(x - 0.55, y - 0.005, 1.45, 1.1, 0.05, 0.7, "#e9e2cf", "mob", rot=rot, px=x, py=y)
    def cruce_peatonal(self, x, y, largo, rot=0.0, ancho=3.0):
        for k in range(int(ancho / 0.8)): self.caja(x, y + k * 0.8, -0.465, largo, 0.4, 0.006, "#f2f2f2", "suelo", "suelo", rot=rot, px=x, py=y)
    def raya_central(self, x0, x1, y, eje="x"):
        k = x0
        while k < x1:
            if eje == "x": self.caja(k, y - 0.06, -0.465, 2.0, 0.12, 0.006, "#f1d35a", "suelo", "suelo")
            else: self.caja(y - 0.06, k, -0.465, 0.12, 2.0, 0.006, "#f1d35a", "suelo", "suelo")
            k += 5.0
    def flecha_piso(self, x, y, rot=0.0):
        self.caja(x, y - 0.15, -0.465, 2.2, 0.3, 0.006, "#f2f2f2", "suelo", "suelo", rot=rot, px=x, py=y); self.caja(x + 2.0, y - 0.6, -0.465, 0.5, 1.2, 0.006, "#f2f2f2", "suelo", "suelo", rot=rot, px=x, py=y)
    def registro(self, x, y, redondo=True, color="#4a4a4a"):
        if redondo: self.cil(x, y, 0.35, -0.466, 0.012, color, "suelo", n=12)
        else: self.caja(x - 0.3, y - 0.3, -0.315, 0.6, 0.6, 0.012, color, "suelo")
    def boca_tormenta(self, x, y, rot=0.0):
        self.caja(x, y, -0.47, 1.0, 0.35, 0.02, "#2a2a2a", "suelo", rot=rot, px=x, py=y)
        for k in range(6): self.caja(x + 0.1 + k * 0.15, y + 0.02, -0.45, 0.05, 0.3, 0.012, "#5a5a5a", "suelo", rot=rot, px=x, py=y)
    def rampa_banqueta(self, x, y, rot=0.0):
        self.caja(x, y, -0.47, 1.5, 1.2, 0.08, "#c0bcb3", "suelo", "suelo", rot=rot, px=x, py=y); self.caja(x + 0.2, y + 0.2, -0.39, 1.1, 0.8, 0.012, "#f1d35a", "suelo", "suelo", rot=rot, px=x, py=y)
    def bolardo(self, x, y, h=0.9, color="#3a3a3a"): self.cil(x, y, 0.07, -0.32, h, color, "mob", n=8); self.cil(x, y, 0.08, -0.32 + h - 0.05, 0.05, "#b3bac1", "mob", n=8)
    def bote(self, x, y, color="#4a4a4a"): self.cil(x, y, 0.3, -0.34, 0.95, color, "mob", n=8); self.cil(x, y, 0.32, 0.55, 0.06, "#2a2a2a", "mob", n=8)
    def tambo(self, x, y, color=None, rot=0.0):
        """Contenedor de basura con ruedas, de 240 l."""
        c = color or self.rnd.choice(["#2f6b3a", "#2a4a7f", "#4a4a4a", "#7a7a7a"]); self.caja(x, y, -0.32 + 0.1, 0.58, 0.72, 0.95, c, "mob", rot=rot, px=x, py=y); self.caja(x - 0.02, y - 0.02, 0.72, 0.62, 0.76, 0.06, c, "mob", rot=rot, px=x, py=y)
        for dx in (0.06, 0.46): self.cil(x + dx, y + 0.1, -0.32, 0.1, 0.2, "#1e1e1e", "mob", n=6)
    def alcorque(self, x, y, r=0.9):
        """Cajete del nogal en la banqueta: cuadro de tierra con borde."""
        self.caja(x - r, y - r, -0.33, 2 * r, 2 * r, 0.015, COL["tierra"], "suelo", "suelo"); 
        for a, b, w, d in ((x - r - 0.08, y - r - 0.08, 2 * r + 0.16, 0.08), (x - r - 0.08, y + r, 2 * r + 0.16, 0.08), (x - r - 0.08, y - r, 0.08, 2 * r), (x + r, y - r, 0.08, 2 * r)): self.caja(a, b, -0.32, w, d, 0.06, "#8a8578", "suelo")
    def pedestal_fibra(self, x, y): self.caja(x - 0.2, y - 0.12, -0.32, 0.4, 0.24, 0.9, "#8a8f94", "mob")
    def medidor_luz(self, x, y, rot=0.0): self.caja(x, y, 1.2, 0.3, 0.12, 0.42, "#9a9a9a", "casa", rot=rot, px=x, py=y); self.caja(x + 0.05, y - 0.01, 1.3, 0.2, 0.02, 0.2, "#2a2a2a", "casa", rot=rot, px=x, py=y)
    def interfon(self, x, y, rot=0.0): self.caja(x, y, 1.3, 0.1, 0.03, 0.18, "#8a8f94", "casa", rot=rot, px=x, py=y)
    def tapete(self, x, y, rot=0.0): self.caja(x, y, -0.29, 0.8, 0.5, 0.02, "#5a4a3a", "casa", rot=rot, px=x, py=y)
    def maceta(self, x, y, r=0.3, h=0.45, color=None, planta=True):
        self.cil(x, y, r, -0.32, h, color or self.rnd.choice(["#b05a3a", "#d9d2c6", "#3a3a3a", "#7a5a3a"]), "mob", n=10)
        if planta: self.cil(x, y, r * 1.1, -0.32 + h, r * 1.6, self.rnd.choice(["#4f7d3a", "#5f8c42", "#6f9a4a"]), "plantas", n=7, fase=self.rnd.random())
    def baliza_jardin(self, x, y): self.cil(x, y, 0.025, -0.32, 0.4, "#2a2a2a", "luz", n=5); self.caja(x - 0.05, y - 0.05, 0.05, 0.1, 0.1, 0.06, "#eaeaea", "luz")
    def llave_manguera(self, x, y): self.cil(x, y, 0.02, -0.32, 0.5, "#8a8f94", "casa", n=5); self.cil(x, y, 0.22, -0.32, 0.12, "#2f6b3a", "casa", n=10)
    def asador(self, x, y, rot=0.0): self.caja(x, y, -0.32, 0.9, 0.5, 0.9, "#2a2a2a", "mob", rot=rot, px=x, py=y); self.caja(x - 0.05, y - 0.05, 0.56, 1.0, 0.6, 0.04, "#8a8f94", "mob", rot=rot, px=x, py=y)
    def mesa_jardin(self, x, y, sillas=4, rot=0.0):
        self.cil(x, y, 0.55, 0.38, 0.03, "#d9d2c6", "mob", n=12); self.cil(x, y, 0.04, -0.32, 0.7, "#5a5a5a", "mob", n=6)
        for k in range(sillas):
            a = rot + k * 6.28 / sillas; sx, sy = x + 0.95 * math.cos(a), y + 0.95 * math.sin(a)
            self.caja(sx - 0.22, sy - 0.22, 0.08, 0.44, 0.44, 0.04, "#5a5a5a", "mob", rot=a, px=sx, py=sy); self.caja(sx + 0.16, sy - 0.22, 0.08, 0.04, 0.44, 0.45, "#5a5a5a", "mob", rot=a, px=sx, py=sy)
            for dx, dy in ((-0.2, -0.2), (0.18, -0.2), (-0.2, 0.18), (0.18, 0.18)): self.caja(sx + dx, sy + dy, -0.32, 0.03, 0.03, 0.4, "#5a5a5a", "mob", rot=a, px=sx, py=sy)
    def sombrilla(self, x, y, r=1.3, color=None):
        self.cil(x, y, 0.025, -0.32, 2.3, "#8a8f94", "mob", n=6); self.cil(x, y, r, 1.9, 0.1, color or self.rnd.choice(["#e9e2cf", "#c8102e", "#2a4a7f", "#2f7a5c"]), "mob", n=10); self.cil(x, y, r * 0.6, 2.0, 0.1, color or "#e9e2cf", "mob", n=10)
    def camastro(self, x, y, rot=0.0): self.caja(x, y, -0.32 + 0.3, 1.9, 0.65, 0.08, "#e9e2cf", "mob", rot=rot, px=x, py=y); self.caja(x, y, 0.06, 0.5, 0.65, 0.45, "#e9e2cf", "mob", rot=rot, px=x, py=y)
    def alberca(self, x, y, w, d, borde=True):
        self.caja(x - 0.4, y - 0.4, -0.33, w + 0.8, d + 0.8, 0.03, "#e4e0d6", "suelo", "suelo") if borde else None
        self.caja(x, y, -0.5, w, d, 0.02, "#3aa3c9", "suelo", "suelo"); self.caja(x, y, -0.48, w, d, 0.16, "#7fd0e8c8", "suelo", "")
        for k in range(3): self.caja(x + w - 0.3, y + 0.2 + k * 0.3, -0.5, 0.3, 0.08, 0.2 + k * 0.1, "#e4e0d6", "suelo")
    def palmera(self, x, y, h=7.0):
        r = self.rnd; self.cil(x, y, 0.22, -0.36, h, "#8a7a62", "arboles", n=7)
        for k in range(14):
            a = k * 0.45 + r.random() * 0.3; d = 1.6 + r.random() * 0.8; t = 0.2 + r.random() * 0.6
            self.cil(x + d * math.cos(a), y + d * math.sin(a), 0.5, -0.36 + h - 0.4 - t, 0.5, r.choice(["#4f8f3c", "#5a9a44", "#3f7a32"]) + "e0", "arboles_lod", n=6)
        self.copa((x, y, -0.36 + h + 0.3), 2.6, 2.6, 1.0, "#4f8f3c")
    def arbol_joven(self, x, y, h=2.6):
        c = self.rnd.choice(["#7fae5a", "#9bbf6a", "#6a9c4e"]); self.cil(x, y, 0.05, -0.34, h * 0.55, "#7a5a3a", "plantas", n=5); self.cil(x, y, h * 0.22, h * 0.5, h * 0.45, c, "plantas", n=8, fase=self.rnd.random())
        for dx, dy in ((-0.3, 0), (0.3, 0)): self.cil(x + dx, y + dy, 0.02, -0.34, h * 0.5, "#c9b08a", "plantas", n=4)     # tutores
        self.caja(x - 0.3, y - 0.012, h * 0.3, 0.6, 0.024, 0.024, "#c9b08a", "plantas")
    def agave(self, x, y, r=0.6):
        for k in range(10):
            a = k * 0.63 + self.rnd.random() * 0.3; self.caja(x, y - 0.06, -0.33, r, 0.12, 0.25 + 0.2 * (k % 3), "#7a9a7a", "plantas", rot=a, px=x, py=y)
        self.cil(x, y, 0.25, -0.33, 0.7, "#6f8f6f", "plantas", n=6)
    def arbusto_bola(self, x, y, r=0.5): self.cil(x, y, r, -0.34, r * 1.4, self.rnd.choice(["#3f7a32", "#4f8f3c"]), "plantas", n=10, fase=self.rnd.random())
    def seto(self, x, y, largo, rot=0.0, h=1.0): self.caja(x, y, -0.34, largo, 0.5, h, self.rnd.choice(["#3f7a32", "#4a8a3a"]), "plantas", rot=rot, px=x, py=y)
    def grava_jardin(self, x, y, w, d): self.caja(x, y, -0.325, w, d, 0.01, "#b9b3a8", "suelo", "suelo")
    def panel_solar(self, x, y, rot=0.0): self.caja(x, y, 6.9, 1.6, 1.0, 0.05, "#1f3a5f", "casa", rot=rot, px=x, py=y); self.caja(x, y + 0.9, 6.9, 1.6, 0.06, 0.45, "#8a8f94", "casa", rot=rot, px=x, py=y)
    def antena(self, x, y): self.cil(x, y, 0.02, 6.9, 1.0, "#8a8f94", "casa", n=4); self.cil(x, y, 0.35, 7.6, 0.06, "#d8d8d8", "casa", n=10)
    def domo(self, x, y): self.caja(x - 0.5, y - 0.5, 6.9, 1.0, 1.0, 0.35, "#bcd9e8b0", "casa")
    def columpio_patio(self, x, y):
        for dx in (0, 2.0): self.caja(x + dx, y, -0.32, 0.08, 0.08, 2.2, "#4a4a4a", "mob")
        self.caja(x, y, 2.1, 2.08, 0.08, 0.08, "#4a4a4a", "mob"); self.caja(x + 0.75, y + 0.05, 0.15, 0.5, 0.2, 0.05, "#e63946", "mob")
        for dx in (0.77, 1.21): self.caja(x + dx, y + 0.1, 0.2, 0.025, 0.025, 1.9, "#8a8a8a", "mob")
    def trampolin(self, x, y): self.cil(x, y, 1.6, 0.5, 0.06, "#1e1e1e", "mob", n=14); self.cil(x, y, 1.62, 0.52, 0.04, "#2a4a7f", "mob", n=14)
    def bebedero(self, x, y): self.caja(x - 0.2, y - 0.2, -0.32, 0.4, 0.4, 0.85, "#8a8f94", "mob"); self.cil(x, y, 0.04, 0.5, 0.15, "#b3bac1", "mob", n=5)
    def ciclopuerto(self, x, y, n=4, rot=0.0):
        for k in range(n): self.caja(x + k * 0.8, y, -0.32, 0.05, 0.7, 0.8, "#8a8f94", "mob", rot=rot, px=x, py=y); self.caja(x + k * 0.8, y, 0.4, 0.05, 0.7, 0.05, "#8a8f94", "mob", rot=rot, px=x, py=y)
    def bicicleta(self, x, y, rot=0.0, color=None):
        c = color or self.rnd.choice(["#c8102e", "#2a4a7f", "#1e1e1e", "#f4a261"])
        for dx in (0, 1.0): self.caja(x + dx, y - 0.02, -0.32, 0.7, 0.04, 0.7, "#1e1e1e", "mob", rot=rot, px=x, py=y)
        self.caja(x + 0.3, y, 0.15, 1.1, 0.04, 0.05, c, "mob", rot=rot, px=x, py=y); self.caja(x + 0.5, y, 0.1, 0.05, 0.04, 0.6, c, "mob", rot=rot, px=x, py=y); self.caja(x + 1.2, y - 0.2, 0.55, 0.05, 0.45, 0.04, "#1e1e1e", "mob", rot=rot, px=x, py=y)
    def aparato_ejercicio(self, x, y, rot=0.0):
        self.cil(x, y, 0.06, -0.32, 1.4, "#2a4a7f", "mob", n=6); self.caja(x - 0.5, y - 0.03, 1.3, 1.0, 0.06, 0.06, "#2a4a7f", "mob", rot=rot, px=x, py=y)
        for dx in (-0.45, 0.45): self.caja(x + dx, y - 0.15, 0.1, 0.1, 0.3, 0.05, "#f4a261", "mob", rot=rot, px=x, py=y); self.cil(x + dx + 0.05, y, 0.025, 0.15, 1.15, "#8a8f94", "mob", n=5)
    def estacion_pista(self, x, y, km, rot=0.0):
        self.caja(x, y, -0.32, 0.15, 0.15, 1.6, "#2f6b3a", "mob", rot=rot, px=x, py=y); self.caja(x - 0.25, y + 0.02, 1.2, 0.65, 0.04, 0.4, "#e9e2cf", "mob", rot=rot, px=x, py=y); self.banca(x + 0.8, y, rot)
    def fuente(self, x, y, r=3.0):
        self.cil(x, y, r, -0.34, 0.45, "#c9c5bc", "mob", n=18); self.cil(x, y, r - 0.3, -0.34 + 0.45, 0.02, "#7fd0e8d0", "mob", n=18); self.cil(x, y, 0.5, -0.34, 1.4, "#c9c5bc", "mob", n=10); self.cil(x, y, 0.9, 1.0, 0.1, "#c9c5bc", "mob", n=10)
    def kiosco(self, x, y, r=3.5):
        for k in range(8):
            a = k * 0.785; self.caja(x + r * math.cos(a) - 0.1, y + r * math.sin(a) - 0.1, -0.33, 0.2, 0.2, 3.0, "#e9e2cf", "edif")
        self.cil(x, y, r + 0.3, -0.34, 0.3, "#c9c5bc", "suelo", n=8); self.cil(x, y, r + 0.5, 2.9, 0.25, "#8a5a2c", "edif", n=8); self.cil(x, y, r * 0.7, 3.15, 0.5, "#7a4a1c", "edif", n=8); self.cil(x, y, r * 0.35, 3.65, 0.5, "#7a4a1c", "edif", n=8)
    def mesa_picnic(self, x, y, rot=0.0):
        self.caja(x, y, 0.4, 1.8, 0.7, 0.05, COL["madera"], "mob", rot=rot, px=x, py=y)
        for dy in (-0.55, 0.95): self.caja(x, y + dy, 0.1, 1.8, 0.3, 0.05, COL["madera"], "mob", rot=rot, px=x, py=y)
        for dx in (0.2, 1.5): self.caja(x + dx, y - 0.5, -0.32, 0.08, 1.7, 0.42, COL["madera"], "mob", rot=rot, px=x, py=y)
    def cerca_baja(self, x, y, largo, rot=0.0, h=1.0):
        k = 0
        while k < largo: self.caja(x + k, y, -0.32, 0.06, 0.06, h, "#6a5a4a", "mob", rot=rot, px=x, py=y); k += 2.0
        self.caja(x, y + 0.02, -0.32 + h - 0.1, largo, 0.03, 0.06, "#6a5a4a", "mob", rot=rot, px=x, py=y); self.caja(x, y + 0.02, -0.32 + h * 0.45, largo, 0.03, 0.06, "#6a5a4a", "mob", rot=rot, px=x, py=y)
    def cancha_basquet(self, x, y):
        self.caja(x, y, -0.3, 28, 15, 0.04, "#2a7a5c", "suelo", "suelo"); self.caja(x + 1, y + 1, -0.25, 26, 0.08, 0.005, "#f1f1f1", "suelo", "suelo"); self.caja(x + 1, y + 14, -0.25, 26, 0.08, 0.005, "#f1f1f1", "suelo", "suelo"); self.caja(x + 14, y + 1, -0.25, 0.08, 13, 0.005, "#f1f1f1", "suelo", "suelo")
        for xx in (x + 1.2, x + 26.8): self.cil(xx, y + 7.5, 0.08, -0.3, 3.5, "#4a4a4a", "mob", n=6); self.caja(xx - 0.9 if xx > x + 10 else xx, y + 7.5 - 0.9, 2.6, 0.06, 1.8, 1.05, "#f4f4f4", "mob"); self.cil(xx - 0.45 if xx > x + 10 else xx + 0.45, y + 7.5, 0.23, 2.75, 0.03, "#f4a261", "mob", n=10)
    def porteria(self, x, y, rot=0.0):
        for dy in (0, 3.0): self.caja(x, y + dy, -0.32, 0.08, 0.08, 2.0, "#f4f4f4", "mob", rot=rot, px=x, py=y)
        self.caja(x, y, 1.95, 0.08, 3.08, 0.08, "#f4f4f4", "mob", rot=rot, px=x, py=y)
    def gradas(self, x, y, largo, filas=3, rot=0.0):
        for k in range(filas): self.caja(x, y + k * 0.8, -0.32, largo, 0.8, 0.4 * (k + 1), "#c9c5bc", "mob", rot=rot, px=x, py=y)
    def malla_sombra(self, x, y, w, d, h=4.5):
        for dx, dy in ((0, 0), (w, 0), (0, d), (w, d)): self.cil(x + dx, y + dy, 0.06, -0.32, h, "#4a4a4a", "mob", n=6)
        self.caja(x - 0.5, y - 0.5, h - 0.4, w + 1, d + 1, 0.05, "#2f4f3fa0", "mob")
    def asta(self, x, y, h=9.0, bandera="#006847"): self.cil(x, y, 0.05, -0.32, h, "#b3bac1", "mob", n=6); self.caja(x, y - 0.01, h - 1.6, 1.4, 0.02, 0.9, bandera, "mob")
    def pajaros(self, x, y, z, n=5):
        for k in range(n): px, py = x + self.rnd.uniform(-6, 6), y + self.rnd.uniform(-4, 4); self.caja(px, py, z + self.rnd.uniform(-1, 1), 0.35, 0.05, 0.04, "#2a2a2a", "mob"); self.caja(px + 0.3, py - 0.15, z, 0.3, 0.05, 0.04, "#2a2a2a", "mob", rot=0.5, px=px + 0.3, py=py)
    def techo_cochera(self, x, y, w=5.85, d=5.5, rot=0.0, px=None, py=None):
        """Pérgola sobre la cochera: dos columnas al frente y vigas de madera."""
        for dx in (0.15, w - 0.35): self.caja(x + dx, y + 0.15, -0.3, 0.2, 0.2, 2.9, "#5a4632", "casa", rot=rot, px=px, py=py)
        self.caja(x, y, 2.6, w, 0.22, 0.25, "#5a4632", "casa", rot=rot, px=px, py=py)
        k = 0.3
        while k < w: self.caja(x + k, y, 2.75, 0.12, d, 0.12, "#5a4632", "casa", rot=rot, px=px, py=py); k += 0.6
    def banca(self, x, y, rot=0.0):
        self.caja(x, y, -0.32 + 0.4, 1.8, 0.45, 0.05, COL["madera"], "mob", rot=rot, px=x, py=y); self.caja(x, y + 0.4, -0.32 + 0.45, 1.8, 0.05, 0.45, COL["madera"], "mob", rot=rot, px=x, py=y)
        for dx in (0.1, 1.6): self.caja(x + dx, y + 0.05, -0.32, 0.08, 0.35, 0.4, COL["poste"], "mob", rot=rot, px=x, py=y)
    # ---- la casa con su fachada (coordenadas locales: x 0..9 a lo ancho, y 0 al frente hacia atrás, z 0 piso) ----
    def casa(self, fachada, x0, y0, rot=0.0, noche=False, detalle=True):
        E = Escena("tmp"); E.rnd = self.rnd; pb, pa = FACH.get(fachada, FACH["Concreto"])
        vent = COL["ventana_noche"] if noche else COL["vidrio"]; mat_v = "luz" if noche else ""
        E.caja(0, 0, -0.3, W, PB_D, 3.6, pb, "casa"); E.caja(0, 0, 3.3, W, PA_D, 3.3, pa, "casa")
        E.caja(-0.1, -0.1, 6.6, W + 0.2, PA_D + 0.2, 0.3, COL["azotea"], "casa")
        for xx, yy, ww, dd in ((-0.1, -0.1, W + 0.2, 0.2), (-0.1, PA_D - 0.1, W + 0.2, 0.2), (-0.1, -0.1, 0.2, PA_D + 0.2), (W - 0.1, -0.1, 0.2, PA_D + 0.2)): E.caja(xx, yy, 6.9, ww, dd, 0.45, COL["pretil"], "casa")
        E.caja(0, PB_D, 2.95, W, PA_D - PB_D, 0.35, COL["losa"], "casa")                                    # losa sobre el portal
        for xx in (0.75, 8.25): E.caja(xx - 0.15, PA_D - 0.3, 0, 0.3, 0.3, 2.95, pb, "casa")                 # columnas del portal
        E.caja(0, PB_D, -0.3, W, PA_D - PB_D, 0.3, COL["andador"], "casa")                                      # piso del portal
        def ventana(a, b, z0, z1, y=-0.02, marco=COL["marco"]):
            E.caja(a, y, z0, b - a, 0.06, z1 - z0, vent, "casa", mat_v)
            E.caja((a + b) / 2 - 0.02, y - 0.01, z0, 0.04, 0.05, z1 - z0, marco, "casa")                 # parteluz
            if detalle:
                E.caja(a - 0.1, y - 0.1, z0 - 0.1, b - a + 0.2, 0.16, 0.05, "#d8d3c8", "casa")           # repisa
                for xx in (a - 0.06, b): E.caja(xx, y - 0.03, z0 - 0.06, 0.06, 0.1, z1 - z0 + 0.12, marco, "casa")
                for zz in (z0 - 0.06, z1): E.caja(a - 0.06, y - 0.03, zz, b - a + 0.12, 0.1, 0.06, marco, "casa")
        def puerta(a=4.25, b=5.35, color=COL["madera"]):
            E.caja(a, -0.03, 0, b - a, 0.06, 2.2, color, "casa")
            E.caja(a + 0.08, -0.05, 0.2, 0.04, 0.02, 1.8, "#2a2a2a", "casa"); E.caja(b - 0.12, -0.05, 0.2, 0.04, 0.02, 1.8, "#2a2a2a", "casa")   # jambas de la puerta
            E.caja(b - 0.3, -0.045, 1.02, 0.02, 0.015, 0.3, "#b3bac1", "casa")                                                                     # manija
            for xx in (a - 0.4, b + 0.3): E.caja(xx - 0.08, -0.12, 2.0, 0.16, 0.12, 0.25, COL["luz"] if noche else "#e6e6e6", "luz", "luz" if noche else "")   # lámparas junto a la puerta
            E.caja(a - 0.45, -0.02, 1.55, 0.2, 0.01, 0.14, "#2a2a2a", "casa")                                                                     # número de la casa
            if noche: E.luz(4.8, -0.6, 2.4, 1.4)
        if fachada == "Horizonte":
            E.caja(-0.6, -0.6, 3.2, W + 1.2, 0.6, 0.25, COL["losa"], "casa"); E.caja(-0.6, -0.6, 3.2, 0.6, PA_D + 0.6, 0.25, COL["losa"], "casa"); E.caja(W, -0.6, 3.2, 0.6, PA_D + 0.6, 0.25, COL["losa"], "casa")
            E.caja(-0.6, -0.6, 6.6, W + 1.2, 0.6, 0.35, COL["losa"], "casa"); E.caja(-0.6, -0.6, 6.6, 0.6, PA_D + 0.6, 0.35, COL["losa"], "casa"); E.caja(W, -0.6, 6.6, 0.6, PA_D + 0.6, 0.35, COL["losa"], "casa")
            E.caja(0.3, -0.04, 4.0, W - 0.6, 0.06, 2.25, COL["ventana_noche"] if noche else "#34506cb8", "casa", mat_v)
            ventana(0.6, 3.3, 0.9, 2.6); ventana(6.3, 8.4, 0.9, 2.6); puerta()
            E.caja(5.75, -0.6, -0.3, 3.6, 0.6, 0.9, "#b59a79", "casa")
        elif fachada == "Ladrillo":
            ventana(0.6, 3.3, 0.9, 2.6, marco="#f4f1ea"); ventana(6.3, 8.4, 0.9, 2.6, marco="#f4f1ea"); ventana(0.6, 3.3, 4.2, 5.9, marco="#f4f1ea"); ventana(6.1, 8.6, 4.2, 5.9, marco="#f4f1ea"); puerta(color="#2b2b2b")
            if detalle:
                for k in range(4): E.caja(3.6 + k * 0.7, -1.6, 2.5, 0.12, 1.7, 0.12, COL["madera"], "casa")
                E.caja(3.5, -1.6, 2.4, 0.12, 0.12, 0.1, COL["madera"], "casa"); E.caja(3.5, -1.6, 0, 0.12, 0.12, 2.5, COL["madera"], "casa"); E.caja(6.1, -1.6, 0, 0.12, 0.12, 2.5, COL["madera"], "casa")
        elif fachada == "Duela":
            if detalle:
                for k in range(16): E.caja(0, -0.08, 3.4 + k * 0.2, W, 0.06, 0.12, "#9a6a3a", "casa")
            ventana(0.6, 3.3, 0.9, 2.6); ventana(6.3, 8.4, 0.9, 2.6); ventana(0.6, 3.3, 4.2, 5.9); ventana(6.1, 8.6, 4.2, 5.9); puerta()
        elif fachada == "Cantera":
            ventana(0.6, 3.3, 0.9, 2.6, marco="#8b7b5e"); ventana(6.3, 8.4, 0.9, 2.6, marco="#8b7b5e"); ventana(0.6, 3.3, 4.2, 5.9, marco="#8b7b5e"); ventana(6.1, 8.6, 4.2, 5.9, marco="#8b7b5e"); puerta()
            if detalle:
                E.caja(3.9, -2.0, 0, 0.3, 0.3, 2.7, "#bda98a", "casa"); E.caja(5.6, -2.0, 0, 0.3, 0.3, 2.7, "#bda98a", "casa")
                for k in range(5): E.caja(3.7, -2.0 + k * 0.45, 2.7, 2.4, 0.12, 0.15, COL["madera"], "casa")
                E.caja(0.3, -0.6, -0.3, 3.0, 0.6, 0.7, "#bda98a", "casa")
        elif fachada == "Hacienda":
            E.caja(-0.2, -0.2, 6.3, W + 0.4, 0.3, 0.5, "#e8e1d3", "casa")
            ventana(0.6, 3.3, 0.9, 2.6, marco="#5a3e2b"); ventana(6.3, 8.4, 0.9, 2.6, marco="#5a3e2b"); ventana(0.6, 3.3, 4.2, 5.9, marco="#5a3e2b"); ventana(6.1, 8.6, 4.2, 5.9, marco="#5a3e2b"); puerta(4.1, 5.5)
            if detalle:
                for xx in (3.6, 5.9): E.caja(xx, -0.5, 0, 0.5, 0.5, 2.6, "#e8e1d3", "casa")
                E.caja(3.6, -0.5, 2.6, 2.8, 0.5, 0.4, "#e8e1d3", "casa")
        elif fachada == "Marco":
            E.caja(-0.6, -0.7, -0.3, 0.6, 0.7, 7.4, "#3b3b3b", "casa"); E.caja(W, -0.7, -0.3, 0.6, 0.7, 7.4, "#3b3b3b", "casa"); E.caja(-0.6, -0.7, 7.1, W + 1.2, 0.7, 0.5, "#3b3b3b", "casa")
            ventana(0.5, 3.4, 0.6, 2.8); ventana(6.0, 8.5, 0.6, 2.8); ventana(0.5, 8.5, 4.0, 6.1); puerta()
        elif fachada == "Lamas":
            if detalle:
                for k in range(28): E.caja(0.3 + k * 0.3, -0.38, 3.4, 0.08, 0.14, 3.0, COL["madera"], "casa")
            ventana(0.6, 3.3, 0.9, 2.6); ventana(6.3, 8.4, 0.9, 2.6); ventana(0.6, 3.3, 4.2, 5.9); ventana(6.1, 8.6, 4.2, 5.9); puerta()
        elif fachada == "Concreto":
            if detalle:
                for zz in (1.1, 2.2, 4.4, 5.5): E.caja(0, -0.015, zz, W, 0.03, 0.05, "#8c8c87", "casa")
            ventana(0.5, 3.6, 0.5, 2.9); ventana(6.0, 8.6, 0.5, 2.9); ventana(0.5, 3.6, 3.9, 6.2); ventana(6.0, 8.6, 3.9, 6.2); puerta(color="#1e1e1e")
        else:  # Celosía
            if detalle:
                for i in range(20):
                    for j in range(7): E.caja(0.15 + i * 0.45, -0.42, 3.5 + j * 0.45, 0.3, 0.12, 0.3, "#c4704f", "casa")
            ventana(0.6, 3.3, 0.9, 2.6); ventana(6.3, 8.4, 0.9, 2.6); ventana(0.6, 3.3, 4.2, 5.9); ventana(6.1, 8.6, 4.2, 5.9); puerta()
        if detalle:
            E.cil(W - 1.2, PA_D - 1.4, 0.55, 6.9, 1.3, "#2f2f2f", "casa", n=10)                               # tinaco
            E.caja(W - 0.12, 0.3, -0.3, 0.1, 0.1, 6.9, "#d8d3c8", "casa"); E.caja(0.02, PA_D - 0.4, -0.3, 0.1, 0.1, 6.9, "#d8d3c8", "casa")   # bajadas de agua
            E.caja(-0.02, -0.02, 6.55, W + 0.04, 0.08, 0.08, "#8a8a8a", "casa")                             # canalón del frente
        if noche: E.luz(2.0, -0.4, 2.0, 1.1, "#ffe0a8"); E.luz(7.3, -0.4, 2.0, 1.1, "#ffe0a8")
        for p in E.P: self.P.append([girar(p[0], rot, 0, 0, x0, y0), p[1], p[2], p[3], p[4], p[5]])
        for l in E.luces: px, py = girar([(l[0], l[1])], rot, 0, 0, x0, y0)[0]; self.luces.append([px, py, l[2], l[3], l[4]])
    def lote(self, fachada, x0, y0, rot=0.0, noche=False, auto=None, detalle=True, bardas=True, w=LOTE_W, d=LOTE_D):
        """Lote de w × d (12.7 × 25.8 típico) con su casa, cochera, andador, jardín, bardas de colindancia y equipos; el frente en y0 (local), la calle hacia -y local."""
        E = Escena("tmp"); E.rnd = self.rnd; r = self.rnd; LOTE_W, LOTE_D = w, d
        E.suelo(0, 0, LOTE_W, LOTE_D, -0.32, r.choice([COL["pasto"], COL["pasto2"]]))
        E.suelo(LOTE_W - 0.3 - 5.85, 0, LOTE_W - 0.3, FRENTE, -0.3, COL["cochera"]); E.suelo(0.3, 0, 1.5, FRENTE, -0.3, COL["andador"])
        for k in range(int(FRENTE / 1.1)): E.caja(LOTE_W - 0.3 - 5.85, 0.55 + k * 1.1, -0.3, 5.85, 0.03, 0.005, "#b9b5ac", "suelo", "suelo")     # juntas del piso de la cochera
        E.casa(fachada, (LOTE_W - W) / 2, FRENTE, 0, noche, detalle)
        if auto: E.auto(LOTE_W - 0.3 - 5.85 + 0.6, 0.6, math.pi / 2 + 0.0, auto if isinstance(auto, str) else None)
        if bardas:                                                     # bardas de colindancia de 2.4 m detrás del paramento, y la del fondo
            E.caja(0, FRENTE + 1.0, -0.32, 0.15, LOTE_D - FRENTE - 1.0, 2.4, "#d9d5cd", "casa"); E.caja(0, LOTE_D - 0.15, -0.32, LOTE_W, 0.15, 2.4, "#d9d5cd", "casa")
            E.caja(LOTE_W - 0.15, FRENTE + 1.0, -0.32, 0.15, LOTE_D - FRENTE - 1.0, 2.4, "#d9d5cd", "casa")
            E.caja(0.3, FRENTE + 0.2, -0.32, 1.2, 0.05, 1.6, "#3a3a3a", "casa")                            # reja del patio lateral
            E.caja(LOTE_W - 0.3 - 1.4, FRENTE - 0.05, -0.32, 1.4, 0.05, 1.8, "#3a3a3a", "casa")           # reja de servicio
        if detalle:
            for k in range(r.randint(2, 4)): E.arbusto(1.9 + r.random() * 2.2, 0.5 + r.random() * 2.6, 0.35 + r.random() * 0.3, 0.4 + r.random() * 0.5)
            if r.random() < 0.5: E.arbolito(2.0 + r.random() * 1.5, 1.2 + r.random() * 2.0, 2.6 + r.random() * 1.2)
            E.caja((LOTE_W - W) / 2 + 0.6, FRENTE + 1.0, 6.9, 0.9, 0.4, 0.55, "#d8d8d8", "casa"); E.caja((LOTE_W - W) / 2 + 1.7, FRENTE + 1.0, 6.9, 0.9, 0.4, 0.55, "#d8d8d8", "casa")   # equipos de aire
            E.caja((LOTE_W - W) / 2 + 5.2, FRENTE + 9.0, 6.9, 2.0, 1.0, 0.3, "#3a4d6a", "casa"); E.caja((LOTE_W - W) / 2 + 5.4, FRENTE + 10.1, 6.9, 1.6, 0.6, 0.6, "#c9c9c9", "casa")   # calentador solar
            E.caja(1.5, 0.3, -0.32, 0.12, 0.12, 1.1, "#3a3a3a", "casa"); E.caja(1.4, 0.2, 0.78, 0.32, 0.32, 0.22, "#2a2a2a", "casa")   # buzón y número
            for k in range(3): E.arbusto(LOTE_W - 2.5 + r.random() * 2.0, FRENTE + 16 + r.random() * 8, 0.5, 0.6)
            E.arbusto(1.0 + r.random() * 2, LOTE_D - 3 - r.random() * 4, 0.6, 0.8)
            if r.random() < 0.6: E.flores(1.6, 0.3, 2.4, 1.0, 8)
            if r.random() < 0.4: E.flores(LOTE_W - 2.8, FRENTE + 16 + r.random() * 6, 2.0, 1.2, 8)
            # frente: pérgola de cochera, medidores, interfón, tapete, macetas, balizas, llave, grava o agaves, seto, tambo de basura
            if r.random() < 0.55: E.techo_cochera(LOTE_W - 0.3 - 5.85, 0.0)
            E.medidor_luz((LOTE_W - W) / 2 + 0.2, FRENTE - 0.1); E.interfon((LOTE_W - W) / 2 + 4.05, FRENTE - 0.05); E.tapete((LOTE_W - W) / 2 + 4.4, FRENTE - 0.6)
            E.maceta((LOTE_W - W) / 2 + 3.6, FRENTE - 0.5, 0.25, 0.45); E.maceta((LOTE_W - W) / 2 + 5.8, FRENTE - 0.5, 0.25, 0.45)
            for k in range(3): E.baliza_jardin(1.65, 0.6 + k * 1.6)
            E.llave_manguera(0.2, FRENTE + 0.6)
            if r.random() < 0.3: E.grava_jardin(1.6, 0.2, 2.8, 2.6); E.agave(3.0, 1.4, 0.6)
            elif r.random() < 0.5: E.arbusto_bola(2.4, 1.0, 0.45); E.arbusto_bola(3.6, 1.0, 0.45)
            if r.random() < 0.5: E.seto(0.18, FRENTE + 1.2, 6.0, math.pi / 2 if False else 1.5708, 0.9)
            if r.random() < 0.35: E.tambo(LOTE_W - 0.3 - 5.85 - 0.75, 0.3, rot=0.2)
            # patio trasero: mesa y sillas, asador, sombrilla, juegos, trampolín, alberca, árbol frutal, perro
            py0 = FRENTE + PA_D + 0.5
            E.mesa_jardin((LOTE_W - W) / 2 + 2.5, py0 + 2.5, 4, r.random())
            if r.random() < 0.5: E.asador((LOTE_W - W) / 2 + 7.5, py0 + 0.6)
            if r.random() < 0.4: E.sombrilla((LOTE_W - W) / 2 + 2.5, py0 + 2.5, 1.3)
            if r.random() < 0.18: E.columpio_patio((LOTE_W - W) / 2 + 5.5, py0 + 4.5)
            elif r.random() < 0.12: E.trampolin((LOTE_W - W) / 2 + 6.0, py0 + 5.5)
            if r.random() < 0.12 and LOTE_D - py0 > 7: E.alberca((LOTE_W - W) / 2 + 1.0, py0 + 4.0, 3.0, 5.0)
            if r.random() < 0.3: E.arbol_joven((LOTE_W - W) / 2 + 7.8, LOTE_D - 3.5, 2.6 + r.random())
            if r.random() < 0.12: E.perro((LOTE_W - W) / 2 + 4.0, py0 + 5.0)
            # azotea: panel solar, antena, domo
            if r.random() < 0.35: E.panel_solar((LOTE_W - W) / 2 + 1.0, FRENTE + 4.0); E.panel_solar((LOTE_W - W) / 2 + 2.8, FRENTE + 4.0)
            if r.random() < 0.4: E.antena((LOTE_W - W) / 2 + 8.4, FRENTE + 1.2)
            if r.random() < 0.3: E.domo((LOTE_W - W) / 2 + 4.5, FRENTE + 7.5)
        for p in E.P: self.P.append([girar(p[0], rot, 0, 0, x0, y0), p[1], p[2], p[3], p[4], p[5]])
        for l in E.luces: px, py = girar([(l[0], l[1])], rot, 0, 0, x0, y0)[0]; self.luces.append([px, py, l[2], l[3], l[4]])
        for rm in E.ramas: (ax, ay), (bx, by) = girar([(rm[0], rm[1]), (rm[3], rm[4])], rot, 0, 0, x0, y0); self.ramas.append([ax, ay, rm[2], bx, by, rm[5], rm[6], rm[7], rm[8]])
        for cp in E.copas: (ax, ay), = girar([(cp[0], cp[1])], rot, 0, 0, x0, y0); self.copas.append([ax, ay] + cp[2:])
    def calle(self, x0, x1, y=0.0, noche=False, lotes=True, arbotantes=True, fachadas=SEQ, autos=0.4, gente=3, n_ini=0, arboles=True):
        """Calle tipo de 11 m con eje en y, lotes a los dos lados (frente en y ± 5.5), nogales cada 12.7 m en la orilla de la banqueta."""
        self.suelo(x0, y - 3.5, x1, y + 3.5, -0.47, COL["asfalto"]); self.caja(x0, y - 3.5, -0.47, x1 - x0, 7, 0.02, COL["asfalto"], "suelo", "suelo")
        for s in (-1, 1):
            self.suelo(x0, y + s * 3.5 if s > 0 else y - 5.5, x1, y + 5.5 if s > 0 else y - 3.5, -0.32, COL["banqueta"])
            self.caja(x0, y + s * 3.5 - (0.15 if s < 0 else 0), -0.47, x1 - x0, 0.15, 0.17, COL["guarnicion"], "suelo")
        n = int((x1 - x0) / LOTE_W); k = 0
        for i in range(n):
            xa = x0 + i * LOTE_W
            for s, rot, yy in ((1, 0.0, y + 5.5), (-1, math.pi, y - 5.5)):
                if lotes:
                    f = fachadas[(k + n_ini + (4 if s < 0 else 0)) % len(fachadas)]
                    self.lote(f, xa if s > 0 else xa + LOTE_W, yy, rot, noche, auto=self.rnd.random() < autos)
                if arboles: self.nogal(xa, yy + s * 0.9, 1.0, iluminado=noche and i % 2 == 0)
            k += 1
        if arboles: self.nogal(x0 + n * LOTE_W, y + 6.4); self.nogal(x0 + n * LOTE_W, y - 6.4)
        if arbotantes:
            for i, xx in enumerate(range(int(x0) + 12, int(x1) - 4, 25)):
                s = 1 if i % 2 == 0 else -1; self.arbotante(xx, y + s * 4.6, 6.0, 1.3, -s, noche=noche)
        for g in range(gente):
            self.persona(self.rnd.uniform(x0 + 5, x1 - 5), y + self.rnd.choice([-4.5, 4.5]) + self.rnd.uniform(-0.4, 0.4))

def girar(pts, rot, px, py, tx=0.0, ty=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(round(px + (x - px) * c - (y - py) * s + tx, 3), round(py + (x - px) * s + (y - py) * c + ty, 3)) for x, y in pts]

PARTE_MAX = 9_000_000      # bytes por archivo: Cloudflare no publica archivos de más de 25 MiB, y partes chicas cargan en paralelo
def escribir_escena(nombre, d):
    """Escribe la escena; si pesa más de PARTE_MAX, reparte prismas, ramas y copas en archivos <nombre>.pN.json y deja la lista en `partes`."""
    import glob
    for viejo in glob.glob(os.path.join(OUT, nombre + ".p*.json")): os.remove(viejo)
    txt = json.dumps(d, separators=(",", ":"), ensure_ascii=False)
    if len(txt.encode("utf-8")) <= PARTE_MAX:
        open(os.path.join(OUT, nombre + ".json"), "w", encoding="utf-8").write(txt); return 0
    partes = []; base = {k: v for k, v in d.items() if k not in ("prismas", "ramas", "copas")}
    for clave in ("prismas", "ramas", "copas"):
        lista = d.get(clave) or []; i = 0
        while i < len(lista):
            trozo = []; peso = 0
            while i < len(lista) and peso < PARTE_MAX:
                trozo.append(lista[i]); peso += len(json.dumps(lista[i], separators=(",", ":"))) + 1; i += 1
            f = f"{nombre}.p{len(partes) + 1}.json"; partes.append(f)
            json.dump({clave: trozo}, open(os.path.join(OUT, f), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    base.update(prismas=[], ramas=[], copas=[], partes=partes)
    json.dump(base, open(os.path.join(OUT, nombre + ".json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    return len(partes)
def guardar(E, meta):
    d = dict(prismas=E.P, luces=E.luces, ramas=E.ramas, copas=E.copas, **meta)
    escribir_escena(E.nombre, d)
    return dict(id=E.nombre, prismas=len(E.P), **{k: v for k, v in meta.items() if k != "vistas"}, vistas=meta.get("vistas", {}))

INDICE = []
def cam(az, el, zoom, dist, cx, cy, cz): return dict(az=az, el=el, zoom=zoom, dist=dist, cx=cx, cy=cy, cz=cz)
def ojo(o, m, fov=50.0):
    """Cámara desde el ojo `o` mirando al punto `m`, con campo horizontal `fov` grados (para 1920 × 1080)."""
    dx, dy, dz = m[0] - o[0], m[1] - o[1], m[2] - o[2]; d = math.sqrt(dx * dx + dy * dy + dz * dz)
    fx, fy, fz = dx / d, dy / d, dz / d
    az = math.atan2(fx, fy); el = math.asin(max(-1, min(1, -fz)))
    fw = 2 * d * math.tan(math.radians(fov / 2)); zoom = math.log((1920 / fw) / (1080 / 32)) / math.log(1.15)
    return dict(az=round(az, 4), el=round(el, 4), zoom=round(zoom, 2), dist=round(d, 2), cx=m[0], cy=m[1], cz=m[2])

# ---------- 1 · Calle entre nogales ----------
E = Escena("calle"); E.suelo(-120, -80, 120, 80, -0.5, COL["tierra"])
E.calle(-63.5, 63.5, 0.0, autos=0.45, gente=4)
E.auto(-20, -1.6, 0.0, "#d8d8d8"); E.auto(22, 1.0, math.pi, "#1f3a5f")
INDICE.append(guardar(E, dict(titulo="La calle bajo los nogales", porque="Es lo que nadie más puede ofrecer en Torreón: una calle de casas nuevas ya sombreada por nogales de 10 m. Vende el lugar antes que la casa.",
    hora="dia", centro=[0, 0, 2.0], dist=40, suelo_z=-0.32, contornos=0.6, bruma=[60, 180], cam=ojo((-34, 0.6, 1.7), (40, 0, 3.0), 58),
    vistas=dict(peaton=ojo((-34, 0.6, 1.7), (40, 0, 3.0), 58), banqueta=ojo((-30, 4.2, 1.7), (30, -2, 3.0), 60), alta=ojo((-50, -30, 22), (10, 2, 2), 55), frente=ojo((2, -14, 1.7), (-6, 16, 4), 60)))))

# ---------- 2 · La casa Modelo Nogal (fachada Horizonte), con vecinas ----------
E = Escena("casa"); E.suelo(-80, -60, 80, 80, -0.5, COL["tierra"])
E.calle(-38.1, 38.1, 0.0, lotes=False, gente=2, arboles=False)
for i in range(7):
    xa = -38.1 + i * LOTE_W
    E.nogal(xa, 6.4, 0.85 if i in (2, 3) else 1.0, alza=1.8 if i in (2, 3) else 0.0); E.nogal(xa, -6.4, 1.0)
for i, f in enumerate(["Ladrillo", "Lamas", None, "Duela", "Cantera", "Hacienda"]):
    xa = -38.1 + i * LOTE_W
    if f: E.lote(f, xa, 5.5, 0.0, auto=i in (0, 4))
for i, f in enumerate(["Marco", "Concreto", "Celosía", "Horizonte", "Ladrillo", "Lamas"]): E.lote(f, -38.1 + (i + 1) * LOTE_W, -5.5, math.pi, auto=i in (1, 4))
for p in C3D.MODELO["prismas"]:
    if p[4] in ("arboles",): continue
    E.P.append([[[x + (-38.1 + 2 * LOTE_W), y + 5.5] for x, y in p[0]], p[1], p[2], p[3], "casa", p[5]])
E.auto(-38.1 + 2 * LOTE_W + 6.9, 6.1, math.pi / 2, "#f2f2f2"); E.persona(-38.1 + 2 * LOTE_W + 1.0, 4.2); E.persona(-38.1 + 2 * LOTE_W + 1.6, 4.0, 1.2, "#e9c46a")
INDICE.append(guardar(E, dict(titulo="Modelo Nogal · fachada Horizonte", porque="La casa que se vende: 4 recámaras con baño, 243 m², y la fachada que la hace distinta de la de al lado. Con la vecina de ladrillo y la de duela se ve que no hay dos iguales.",
    hora="tarde", centro=[-6.35, 10, 3], dist=34, suelo_z=-0.32, contornos=0.55, bruma=[50, 160], cam=ojo((6.3, -11, 1.6), (-6.35, 11, 3.6), 50),
    vistas=dict(calle=ojo((6.3, -11, 1.6), (-6.35, 11, 3.6), 50), frente=ojo((-6.35, -12, 1.7), (-6.35, 12, 3.4), 50), esquina=ojo((14, -16, 9), (-6.35, 12, 3), 48), vecinas=ojo((20, -6, 1.7), (-10, 12, 3.4), 60)))))

# ---------- 3 · Vista aérea del fraccionamiento (geometría real) ----------
FC = json.load(open(f"{DAT}/confort.geojson")); SV = json.load(open(f"{DAT}/servicios.json")); ARB = json.load(open(f"{DAT}/arboles_confort.json"))
LIM = next(f for f in FC["features"] if f["properties"]["capa"] == "limite"); _cs = LIM["geometry"]["coordinates"][0]
_lon0 = sum(c[0] for c in _cs) / len(_cs); _lat0 = sum(c[1] for c in _cs) / len(_cs); _t = math.radians(SV["geo"]["th"])
def uv(lon, lat):
    x = (lon - _lon0) * math.cos(math.radians(_lat0)) * 111320.0; y = (lat - _lat0) * 110574.0
    return x * math.cos(_t) + y * math.sin(_t), -x * math.sin(_t) + y * math.cos(_t)
def poly(f): return [uv(*c) for c in f["geometry"]["coordinates"][0]]
rot = [f for f in FC["features"] if f["properties"]["capa"] == "rotulo"]
V_CALLE = {}
for f in rot:
    if f["properties"]["eje"] == "largo": V_CALLE.setdefault(f["properties"]["nombre"].replace("Bulevar ", ""), []).append(uv(*f["geometry"]["coordinates"])[1])
V_CALLE = {k: sorted(v)[len(v) // 2] for k, v in V_CALLE.items()}
E = Escena("aerea")
lim = poly(LIM); E.prisma(lim, -0.5, 0.1, COL["tierra"], "suelo", "suelo")
E.suelo(-900, -600, 900, 600, -0.6, "#d8cdb3")
capas_col = {"vial": (COL["asfalto"], -0.47, 0.05), "bulevar": (COL["banqueta"], -0.4, 0.05), "arroyo": (COL["asfalto"], -0.47, 0.06), "sendero": (COL["andador"], -0.34, 0.03), "pista": ("#e2ded4", -0.38, 0.05),
             "parque": (COL["pasto"], -0.36, 0.04), "comunal": (COL["pasto2"], -0.36, 0.04), "plaza_acceso": (COL["andador"], -0.36, 0.04), "ptar": ("#9a9a9a", -0.36, 0.04), "estacionamiento": (COL["cochera"], -0.36, 0.05),
             "salon": ("#e4d9c6", -0.3, 7.0), "tenis": (COL["cancha"], -0.3, 0.06), "padel": ("#2f7a5c", -0.3, 0.06), "caseta": ("#55534f", -0.3, 3.4), "comercio": ("#d6c6a4", -0.3, 4.5), "isla": (COL["pasto"], -0.3, 0.05)}
for f in FC["features"]:
    c = f["properties"]["capa"]
    if c in capas_col and f["geometry"]["type"] == "Polygon":
        col, z, h = capas_col[c]; E.prisma(poly(f), z, h, col, "suelo" if h < 0.1 else "edif", "suelo" if h < 0.1 else "")
for f in FC["features"]:
    p = f["properties"]
    if p["capa"] != "lote": continue
    pts = poly(f); us = [q[0] for q in pts]; vs = [q[1] for q in pts]; u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    cu = (u0 + u1) / 2; vc = V_CALLE.get(p["dir"].rsplit(" ", 1)[0], v0 - 10); ancho = u1 - u0
    E.prisma(pts, -0.36, 0.04, COL["pasto"] if (p["n"] % 3) else COL["pasto2"], "suelo", "suelo")
    if (v0 + v1) / 2 > vc: y0, s = v0 + FRENTE, 1          # frente al sur del lote (la calle está abajo)
    else: y0, s = v1 - FRENTE, -1
    pb, pa = FACH[p["fachada"]]
    xa = cu - W / 2
    E.caja(xa, y0 if s > 0 else y0 - PB_D, -0.3, W, PB_D, 3.6, pb, "casa"); E.caja(xa, y0 if s > 0 else y0 - PA_D, 3.3, W, PA_D, 3.3, pa, "casa")
    E.caja(xa - 0.1, (y0 if s > 0 else y0 - PA_D) - 0.1, 6.6, W + 0.2, PA_D + 0.2, 0.35, COL["azotea"], "casa")
    E.suelo(cu + W / 2 - 5.85 + (0 if s > 0 else 0), y0 - FRENTE if s > 0 else y0, cu + W / 2 + 0.0, y0 if s > 0 else y0 + FRENTE, -0.3, COL["cochera"])
for a in ARB:
    if a[2]: continue
    u, v = uv(a[0], a[1]); E.nogal_simple(u, v, a[3])
# barda perimetral, acceso, calzada, autos y las huertas vecinas alrededor
for a, b in zip(lim[:-1], lim[1:]):
    L_ = math.dist(a, b)
    if L_ < 1: continue
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); E.caja(a[0], a[1] - 0.1, -0.36, L_, 0.2, 3.0, "#e4d9c6", "edif", rot=ang, px=a[0], py=a[1])
def dentro(x, y, poly=lim):
    c = False; n = len(poly) - 1
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[i + 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
umin, umax = min(p[0] for p in lim), max(p[0] for p in lim); vmin, vmax = min(p[1] for p in lim), max(p[1] for p in lim)
E.suelo(umin - 200, vmin - 46, umax + 200, vmin - 18, -0.52, COL["asfalto"])                          # calzada
cu = SV["calles"]["u_acceso"]
E.caja(cu - 16, vmin + 7, -0.3, 32, 0.8, 6.4, "#55534f", "edif")                                        # pórtico
ii = 0
for gi in range(int((umin - 140) / 12.62), int((umax + 140) / 12.62)):
    for gj in range(int((vmin - 140) / 12.62), int((vmax + 140) / 12.62)):
        x, y = gi * 12.62 + 3.0, gj * 12.62 + 1.0; ii += 1
        if dentro(x, y) or min(math.dist((x, y), p) for p in lim[::1]) < 7 and dentro(x, y): continue
        if E.rnd.random() < 0.72 and not dentro(x, y): E.nogal_simple(x, y, 9.0 + E.rnd.random() * 2.5)
for f in FC["features"]:
    if f["properties"]["capa"] == "vial" and f["geometry"]["type"] == "Polygon":
        pts = poly(f); us = [q[0] for q in pts]; vs = [q[1] for q in pts]
        if max(us) - min(us) > 200:
            for k in range(int((max(us) - min(us)) / 45)):
                if E.rnd.random() < 0.6: E.auto(min(us) + 10 + k * 45 + E.rnd.random() * 20, (min(vs) + max(vs)) / 2 - 2.5 + E.rnd.choice([0, 3.4]), 0.0 if E.rnd.random() < 0.5 else math.pi)
INDICE.append(guardar(E, dict(titulo="La Nogalera desde el aire", porque="Las 1,105 casas entre 1,943 nogales, el bulevar, el club, los parques y la pista alrededor: el comprador entiende el tamaño y el orden del lugar en una sola imagen.",
    hora="tarde", centro=[-40, -20, 0], dist=1400, suelo_z=-0.32, contornos=0.3, bruma=[900, 2200], cam=cam(0.55, 0.62, -22, 1400, -40, -20, 0),
    vistas=dict(oriente=cam(0.55, 0.62, -22, 1400, -40, -20, 0), acceso=cam(0.05, 0.5, -20, 1200, -300, -150, 0), club=cam(0.9, 0.55, -17, 900, -250, -40, 0), cenital=cam(0.0, 1.5, -22, 1400, -40, -20, 0)))))

# ---------- 4 · El acceso al atardecer ----------
import n6_acceso_calc as ACC, n6_acceso as ACP
E = Escena("acceso"); A0, A1 = ACC.ANCHO; CV = ACC.CASETA_V
E.suelo(-200, -80, 200, 140, -0.62, COL["tierra"])
E.suelo(-200, -34, 200, -18, -0.5, COL["asfalto"]); E.suelo(-200, -18, 200, 0, -0.42, COL["banqueta"])          # calzada y franja
E.suelo(A0, -18, A1, CV + 30, -0.47, COL["asfalto"]); E.suelo(-200, 0, 200, 5, -0.4, "#e2ded4")                   # carriles y pista
E.suelo(-180, 5, A0 - 1, 100, -0.36, COL["pasto"]); E.suelo(A1 + 1, 5, 180, 100, -0.36, COL["pasto"]); E.suelo(-5.5, CV + 12, 5.5, 120, -0.47, COL["asfalto"])
for n, a, b, t in ACC.CARRILES:
    if t == "isla":
        for ya, yb in ((ACC.ISLA_V0, ACC.RETORNO[0]), (ACC.RETORNO[1], CV + 6)): E.caja(a, ya, -0.47, b - a, yb - ya, 0.32, COL["pasto"], "suelo", "suelo")
        if "visitas" in n: E.caja(a + 0.2, CV - 3, -0.15, b - a - 0.4, 6, 3.4, "#55534f", "edif"); E.caja(a + 0.35, CV - 2.6, 0.9, b - a - 0.7, 5.2, 1.6, COL["ventana_noche"], "edif", "luz")
        else: E.caja(a + 0.5, CV - 1.5, -0.15, b - a - 1.0, 3, 3.2, "#55534f", "edif"); E.caja(a + 0.65, CV - 1.2, 0.9, b - a - 1.3, 2.4, 1.5, COL["ventana_noche"], "edif", "luz")
    elif t == "peaton": E.caja(a, -18, -0.4, b - a, CV + 30, 0.08, COL["banqueta"], "suelo", "suelo"); E.caja(a + 0.5, CV - 0.6, -0.32, b - a - 1.0, 1.2, 1.1, COL["acero"], "edif")
    else:
        E.caja(a + 0.2, CV - 0.1, 0.6, 0.1, 0.1, 0.5, COL["poste"], "edif"); E.caja(a + 0.2, CV - 0.05, 0.95, b - a - 0.6, 0.08, 0.08, "#f0f0f0", "edif")
# muro de identidad, reja, nombre, pórtico, postes
E.caja(-180, -0.1, -0.32, 180 + A0 - 40, 0.2, 3.3, "#e4d9c6", "edif"); E.caja(A1 + 40, -0.1, -0.32, 140, 0.2, 3.3, "#e4d9c6", "edif")
for xx in list(range(-180, int(A0 - 40), 6)) + list(range(int(A1 + 40), 180, 6)): E.caja(xx, -0.2, -0.32, 0.4, 0.4, 3.5, "#d9d5cd", "edif")
E.caja(A0 - 54, -0.35, 1.1, 13, 0.1, 1.2, "#2a2a2a", "edif"); E.caja(A0 - 53.6, -0.3, 1.25, 12.2, 0.02, 0.9, COL["luz"], "edif", "luz"); E.luz(A0 - 47.5, -0.8, 1.8, 4.0, "#fff0cc")
for a, b in ((A0 - 40, A0), (A1, A1 + 40)):
    E.caja(a, -0.1, -0.32, b - a, 0.2, 0.9, "#e4d9c6", "edif"); E.caja(a, -0.05, 2.95, b - a, 0.1, 0.1, COL["poste"], "edif")
    x = a + 0.2
    while x < b: E.caja(x, -0.03, 0.58, 0.05, 0.06, 2.4, COL["poste"], "edif"); x += 0.36
for xx in (A0 - 1.0, A1 + 0.2): E.caja(xx, ACP.PORTICO_V - 0.4, -0.32, 0.8, 0.8, ACP.PORTICO_H + 1.2, "#55534f", "edif")
E.caja(A0 - 1.0, ACP.PORTICO_V - 0.4, ACP.PORTICO_H, A1 - A0 + 2.0, 0.8, 0.9, "#55534f", "edif"); E.caja(A0 + 6, ACP.PORTICO_V - 0.46, ACP.PORTICO_H + 0.2, A1 - A0 - 12, 0.04, 0.5, COL["luz"], "edif", "luz")
for xx in (A0 - 1.2, A1 - 1.5): E.arbotante(xx, 12, 9.0, 1.6, 1 if xx < 0 else -1, noche=True)
for xx in (A0 - 1.2, A1 - 1.5): E.arbotante(xx, 48, 9.0, 1.6, 1 if xx < 0 else -1, noche=True)
E.caja(A0 - 48, 8, -0.3, 44, 22, 5.0, "#d6c6a4", "edif"); E.caja(A0 - 46, 7.9, 0.3, 40, 0.08, 3.0, COL["ventana_noche"], "edif", "luz"); E.caja(A0 - 49, 7.0, 4.6, 46, 1.2, 0.5, COL["losa"], "edif")  # súper
E.suelo(A1 + 4, 8, A1 + 51, 28, -0.38, COL["cochera"])
for k in range(5): E.auto(A1 + 8 + k * 6, 10, math.pi / 2)
for xx, yy in ((A0 - 30, 40), (A0 - 14, 48), (A0 - 42, 54), (A1 + 20, 40), (A1 + 36, 48), (A1 + 10, 56), (A1 + 50, 56), (A0 - 20, 70), (A1 + 30, 72), (-60, -10), (60, -10), (-110, -9), (110, -9)): E.nogal(xx, yy, 1.0, iluminado=True)
E.auto(A0 + 4.2, 30, math.pi / 2, "#d8d8d8"); E.auto_luces(A0 + 4.2, 30, math.pi / 2); E.auto(A0 + 7.5, 20, math.pi / 2, "#1f3a5f"); E.auto(A0 + 17, 44, math.pi / 2, "#8c1c13")
E.auto(A0 + 1.2, 40, -math.pi / 2, "#f2f2f2"); E.auto_luces(A0 + 1.2, 40, -math.pi / 2)
E.persona(A1 + 1.6, 20); E.persona(A1 + 2.4, 34, 1.7, "#f4f1de")
INDICE.append(guardar(E, dict(titulo="El acceso al atardecer", porque="La primera impresión: el pórtico, el nombre iluminado, la reja con los nogales atrás y la caseta encendida. Dice «seguro» y «cuidado» sin decirlo.",
    hora="atardecer", centro=[0, 12, 3], dist=70, suelo_z=-0.32, contornos=0.45, bruma=[90, 240], cam=ojo((-14, -30, 2.4), (2, 30, 4.2), 62),
    vistas=dict(calzada=ojo((-14, -30, 2.4), (2, 30, 4.2), 62), frontal=ojo((0, -60, 2.0), (0, 30, 4), 50), alta=ojo((-40, -70, 26), (0, 30, 3), 55), adentro=ojo((0, 95, 2.0), (0, 20, 4), 60)))))

# ---------- 5 · Bulevar Nogal ----------
E = Escena("bulevar"); E.suelo(-120, -90, 120, 90, -0.5, COL["tierra"])
x0, x1 = -63.5, 63.5
E.suelo(x0, -15, x1, 15, -0.4, COL["banqueta"])
for ya, yb in ((-9.8, -2.8), (2.8, 9.8)): E.suelo(x0, ya, x1, yb, -0.47, COL["asfalto"])
E.suelo(x0, -2.8, x1, 2.8, -0.42, COL["grava"]); E.suelo(x0, -1.2, x1, 1.2, -0.34, COL["andador"])
for k in range(int((x1 - x0) / 2.2)):
    xx = x0 + 1.1 + k * 2.2
    for yy in (-2.0, 2.0): E.cil(xx + E.rnd.uniform(-0.3, 0.3), yy + E.rnd.uniform(-0.4, 0.4), E.rnd.uniform(0.2, 0.4), -0.42, E.rnd.uniform(0.2, 0.55), E.rnd.choice(["#6f9a4a", "#8aa85e", "#5f8c42"]), "plantas", n=6)
for i in range(10):
    xa = x0 + i * LOTE_W
    E.lote(SEQ[(i + 2) % 9], xa, 15, 0.0, auto=i % 3 == 0); E.lote(SEQ[(i + 6) % 9], xa + LOTE_W, -15, math.pi, auto=i % 3 == 1)
    E.nogal(xa, 15.9); E.nogal(xa, -15.9)
for xx in range(int(x0) + 3, int(x1) - 5, 28): E.arbotante(xx, -2.3, 8.0, 1.4, 1, doble=True)
E.auto(-30, -6.5, 0.0, "#f2f2f2"); E.auto(10, -7.5, 0.0, "#8c1c13"); E.auto(25, 6.5, math.pi, "#1f3a5f")
for k in range(5): E.persona(E.rnd.uniform(x0 + 8, x1 - 8), E.rnd.choice([-0.5, 0.5, 12.5, -12.5]))
E.cil(-12, 0.4, 0.3, -0.34, 0.5, "#3d5a80", "gente", n=6); E.cil(-12, 0.4, 0.18, 0.16, 0.9, "#f4f1de", "gente", n=6); E.cil(-11.3, 0.4, 0.35, -0.34, 0.7, "#222222", "gente", n=8); E.cil(-12.7, 0.4, 0.35, -0.34, 0.7, "#222222", "gente", n=8)
INDICE.append(guardar(E, dict(titulo="Bulevar Nogal", porque="La calle principal con camellón que es jardín de lluvia y sendero: el paseo del fraccionamiento, donde se camina, se corre y se saluda. Da la escala de un lugar con vida de barrio.",
    hora="dia", centro=[0, 0, 2], dist=48, suelo_z=-0.32, contornos=0.55, bruma=[70, 190], cam=ojo((-30, 0.8, 1.7), (40, 0.5, 3.0), 60),
    vistas=dict(sendero=ojo((-30, 0.8, 1.7), (40, 0.5, 3.0), 60), banqueta=ojo((-28, 13.5, 1.7), (30, 5, 3), 60), alta=ojo((-50, -40, 24), (10, 0, 2), 55)))))

# ---------- 6 · Parque Garza ----------
E = Escena("parque"); E.suelo(-120, -90, 120, 90, -0.5, COL["tierra"])
E.suelo(-45, -40, 45, 40, -0.36, COL["pasto"])
for k in range(-40, 40, 8): E.suelo(-45, k, 45, k + 4, -0.355, COL["pasto2"])                      # pasto con franjas de corte
for xx, yy, ww, dd in ((-45, -40, 90, 0.8), (-45, 39.2, 90, 0.8), (-45, -40, 0.8, 80), (44.2, -40, 0.8, 80)): E.caja(xx, yy, -0.36, ww, dd, 0.3, COL["bordo"], "suelo")
E.caja(-45, 40, -0.47, 90, 11, 0.02, COL["asfalto"], "suelo", "suelo"); E.suelo(-45, 51, 45, 53, -0.32, COL["banqueta"]); E.suelo(-45, -51, 45, -40, -0.47, COL["asfalto"]); E.suelo(-45, -53, 45, -51, -0.32, COL["banqueta"])
E.caja(-2.5, -53, -0.34, 5, 106, 0.03, "#e2ded4", "suelo", "suelo"); E.caja(-45, -2.5, -0.34, 90, 5, 0.03, "#e2ded4", "suelo", "suelo")  # pista cruza el parque
for a0, a1, cx_, cy_, rr in ((0, 180, 0, 0, 22), (180, 360, 0, 0, 22)):                              # sendero circular de 2 m
    for a in range(a0, a1, 6):
        t = math.radians(a); E.caja(cx_ + rr * math.cos(t) - 1.3, cy_ + rr * math.sin(t) - 1.0, -0.34, 2.6, 2.0, 0.02, COL["andador"], "suelo", "suelo", rot=t + math.pi / 2, px=cx_ + rr * math.cos(t), py=cy_ + rr * math.sin(t))
for i in range(-3, 4):
    for j in range(-3, 4):
        if (i, j) in ((0, 0), (1, 1), (-1, 1), (0, 1)): continue
        E.nogal(i * 12.6 + E.rnd.uniform(-0.5, 0.5), j * 12.6 + E.rnd.uniform(-0.5, 0.5), 1.05)
E.pergola(-8, 8, 10, 5, 2.9); E.suelo(-8.5, 7.5, 2.5, 13.5, -0.33, COL["andador"])
for xx in (-6.5, -2.5, 1.0): E.caja(xx, 9.5, -0.34, 1.8, 0.8, 0.75, COL["madera"], "mob"); E.caja(xx, 8.8, -0.34, 1.8, 0.4, 0.45, COL["madera"], "mob"); E.caja(xx, 10.5, -0.34, 1.8, 0.4, 0.45, COL["madera"], "mob")
for xx, yy, rot in ((8, 20, 0.0), (-20, 16, 1.2), (14, -16, 2.4), (-16, -8, 0.6), (22, 2, 1.57), (-24, -2, -1.57)): E.banca(xx, yy, rot)
for xx, yy in ((10, 22), (-18, 18), (16, -18), (-14, -10)): E.cil(xx, yy, 0.3, -0.34, 0.9, "#4a4a4a", "mob", n=6)
E.caja(14, 14, -0.36, 14, 10, 0.02, COL["arena"], "suelo", "suelo")                                   # juegos
for xx, yy in ((16, 16), (22, 16), (16, 21), (22, 21)): E.caja(xx, yy, -0.36, 0.12, 0.12, 2.4, COL["poste"], "mob")
E.caja(16, 16, 2.3, 6.1, 0.1, 0.1, COL["poste"], "mob"); E.caja(16, 21, 2.3, 6.1, 0.1, 0.1, COL["poste"], "mob")
for xx in (17.5, 19.0, 20.5): E.caja(xx, 16.4, 0.1, 0.5, 0.2, 0.05, "#e9c46a", "mob"); E.caja(xx + 0.02, 16.45, 0.15, 0.03, 0.03, 2.1, "#8a8a8a", "mob"); E.caja(xx + 0.45, 16.45, 0.15, 0.03, 0.03, 2.1, "#8a8a8a", "mob")
E.caja(24, 18, -0.36, 1.2, 1.2, 1.8, "#e76f51", "mob"); E.caja(25.2, 18.2, 0.9, 2.6, 0.8, 0.12, "#2a9d8f", "mob", rot=0.0); E.caja(27.6, 18.2, -0.36, 0.3, 0.8, 1.2, "#2a9d8f", "mob")   # resbaladilla
E.caja(15, 22.5, -0.36, 2.4, 0.3, 0.8, "#e9c46a", "mob"); E.caja(15.2, 22.3, 0.3, 2.0, 0.7, 0.1, "#f4a261", "mob")   # sube y baja
for xx, yy in ((-30, 30), (30, 30), (-30, -30), (30, -30), (0, 36), (0, -36), (36, 0), (-36, 0)): E.farol(xx, yy, 3.5)
for xx, yy in ((-33, 20), (33, -22), (-28, -26), (28, 26)): E.arbusto(xx, yy, 1.0, 0.9); E.arbusto(xx + 1.4, yy + 0.8, 0.7, 0.6)
for k in range(9): E.persona(E.rnd.uniform(-34, 34), E.rnd.uniform(-34, 34), E.rnd.choice([1.7, 1.7, 1.2, 1.0]))
E.persona(0.6, -20, 1.7, "#9b2226"); E.persona(0.9, -12, 1.7, "#2a9d8f"); E.persona(18.5, 17.5, 1.0, "#e9c46a"); E.persona(26, 19.5, 1.1, "#3d5a80")
for i in range(7): E.lote(SEQ[(i + 1) % 9], -44.5 + i * LOTE_W, 58.5, 0.0, auto=i % 2 == 0); E.nogal(-44.5 + i * LOTE_W, 57.8)
for i in range(7): E.lote(SEQ[(i + 5) % 9], -44.5 + (i + 1) * LOTE_W, -58.5, math.pi, auto=i % 2 == 1); E.nogal(-44.5 + i * LOTE_W, -57.8)
INDICE.append(guardar(E, dict(titulo="Parque Garza, bajo la huerta", porque="Un parque que ya tiene árboles grandes el día que se inaugura: pérgola, juegos, bancas, un sendero circular y la pista cruzándolo, con las casas enfrente. Vende familia: niños, sombra y seguridad a la vista.",
    hora="dia", centro=[0, 5, 2], dist=60, suelo_z=-0.32, contornos=0.5, bruma=[80, 220], cam=ojo((-6.3, -47, 1.8), (-4.0, 20, 3.6), 64),
    vistas=dict(entrada=ojo((-6.3, -47, 1.8), (-4.0, 20, 3.6), 64), pista=ojo((-1.0, -50, 1.7), (6, 24, 3.2), 62), juegos=ojo((4, 2, 1.7), (20, 18, 1.8), 60), pergola=ojo((12, -4, 1.6), (-3, 10, 2.0), 62), alta=ojo((-60, -70, 32), (0, 10, 2), 55)))))

# ---------- 7 · La pista al amanecer ----------
E = Escena("pista"); E.suelo(-150, -60, 150, 60, -0.5, COL["tierra"])
E.suelo(-150, -2.5, 150, 2.5, -0.34, "#e2ded4"); E.suelo(-150, 2.5, 150, 40, -0.36, COL["pasto"]); E.suelo(-150, -2.5, 150, -6, -0.36, COL["pasto2"])
E.caja(-150, -6.2, -0.32, 300, 0.2, 3.0, "#e4d9c6", "edif")
for xx in range(-150, 150, 3): E.caja(xx, -6.27, -0.32, 0.15, 0.3, 3.1, "#d9d5cd", "edif")
for k in range(6): E.caja(-150, -6.22, 3.1 + 0.1 * k, 300, 0.02, 0.02, "#555555", "edif")
for xx in range(-140, 150, 60): E.cil(xx, -5.0, 0.08, -0.32, 6.0, COL["poste"], "edif", n=6); E.caja(xx - 0.15, -5.15, 5.8, 0.3, 0.3, 0.25, "#333333", "edif")
for xx in range(-140, 150, 20): E.cil(xx, 3.0, 0.06, -0.32, 0.9, COL["poste"], "luz", n=6); E.caja(xx - 0.08, 2.92, 0.85, 0.16, 0.16, 0.1, COL["luz"], "luz", "luz")
for i, xx in enumerate(range(-140, 150, 13)): E.nogal(xx + E.rnd.uniform(-0.6, 0.6), 2.5 + 2.8 + E.rnd.uniform(-0.5, 0.5), 1.0)
for i in range(11): E.lote(SEQ[(i + 3) % 9], -70 + i * LOTE_W, 14 + 25.8, math.pi, auto=False, detalle=False)
for xx, c in ((-18, "#9b2226"), (-10, "#2a9d8f"), (12, "#f4f1de"), (40, "#3d5a80")): E.persona(xx, E.rnd.uniform(-1.5, 1.5), 1.7, c)
E.cil(28, 0.8, 0.3, -0.34, 0.5, "#e9c46a", "gente", n=6); E.cil(28, 0.8, 0.18, 0.16, 0.9, "#222222", "gente", n=6); E.cil(28.7, 0.8, 0.35, -0.34, 0.7, "#222222", "gente", n=8); E.cil(27.3, 0.8, 0.35, -0.34, 0.7, "#222222", "gente", n=8)
INDICE.append(guardar(E, dict(titulo="La pista, 3.3 km bajo los nogales", porque="Correr o caminar a la sombra, sin salir del fraccionamiento, con la barda y la ronda al lado. Vende el estilo de vida y la seguridad en una sola toma.",
    hora="tarde", centro=[0, 0, 1.8], dist=34, suelo_z=-0.32, contornos=0.55, bruma=[40, 160], cam=ojo((-36, 0.4, 1.7), (40, -0.5, 2.5), 58),
    vistas=dict(corredor=ojo((-36, 0.4, 1.7), (40, -0.5, 2.5), 58), alta=ojo((-40, -30, 20), (10, 4, 2), 55), barda=ojo((-20, 16, 1.7), (20, -4, 2.5), 60)))))

# ---------- 8 · El club ----------
E = Escena("club"); E.suelo(-120, -90, 120, 90, -0.5, COL["tierra"])
E.suelo(-70, -60, 70, 60, -0.36, COL["pasto"]); E.suelo(-70, -5.5, 70, 5.5, -0.47, COL["asfalto"]); E.suelo(-70, 5.5, 70, 7.5, -0.32, COL["banqueta"]); E.suelo(-70, -7.5, 70, -5.5, -0.32, COL["banqueta"])
E.suelo(-40, 8, 40, 20, -0.34, COL["andador"])
E.caja(-30, 20, -0.3, 36, 20, 4.2, "#e4d9c6", "edif"); E.caja(-30, 20, 3.9, 36, 20, 3.6, "#d9d5cd", "edif"); E.caja(-31, 19, 7.5, 38, 22, 0.4, COL["losa"], "edif")
E.caja(-29, 19.9, 0.2, 34, 0.08, 3.2, COL["vidrio"], "edif"); E.caja(-29, 19.9, 4.3, 34, 0.08, 2.6, COL["vidrio"], "edif")
for xx in range(-30, 7, 4): E.caja(xx - 0.2, 17.5, -0.3, 0.4, 0.4, 4.2, COL["losa"], "edif")
E.caja(-30, 17.3, 3.9, 36, 2.9, 0.3, COL["losa"], "edif")
E.caja(12, 20, -0.3, 32, 16, 3.8, "#d2d2cf", "edif"); E.caja(12, 20, 3.5, 32, 16, 3.5, "#d2d2cf", "edif"); E.caja(11, 19, 7.0, 34, 18, 0.4, COL["losa"], "edif")
E.caja(13, 19.9, 0.6, 30, 0.08, 2.2, COL["vidrio_osc"], "edif"); E.caja(13, 19.9, 4.0, 30, 0.08, 2.4, COL["vidrio_osc"], "edif")
for k in range(10): E.caja(12.5 + k * 3.2, -0.42 + 0.0 - 0.0, 3.6, 0.1, 16.5, 0.08, "#8a5a2c", "edif") if False else None
E.suelo(-12, 44, 12, 68, -0.3, COL["cancha"]); E.caja(-12, 44, -0.3, 24, 0.05, 0.05, COL["cancha_l"], "mob")
for xx, yy, ww, dd in ((-12, 44, 0.08, 24), (11.92, 44, 0.08, 24), (-12, 44, 24, 0.08), (-12, 67.92, 24, 0.08)): E.caja(xx, yy, -0.3, ww, dd, 4.0, "#3a3a3a90", "mob")
E.caja(-6, 55.95, -0.3, 12, 0.1, 0.9, "#2a2a2a", "mob")
for xx in (16, 40):
    E.suelo(xx, 44, xx + 20, 54, -0.3, "#2f7a5c")
    for a, b, ww, dd in ((xx, 44, 0.06, 10), (xx + 19.94, 44, 0.06, 10), (xx, 44, 20, 0.06), (xx, 53.94, 20, 0.06)): E.caja(a, b, -0.3, ww, dd, 3.0, "#bcd9e866", "mob")
for xx, yy in ((-20, 10), (0, 10), (20, 10), (-40, 30), (-45, 50), (50, 30), (55, 62), (-30, 70), (30, 72), (-55, 10), (60, 8)): E.nogal(xx, yy, 1.0)
for k in range(4): E.caja(-20 + k * 6, 10, 2.4, 3.2, 3.2, 0.08, "#f4f1de", "mob"); E.cil(-18.4 + k * 6, 11.6, 0.05, -0.34, 2.4, COL["poste"], "mob", n=6)
for k in range(6): E.persona(E.rnd.uniform(-35, 35), E.rnd.uniform(9, 19))
for k in range(5): E.auto(-60 + k * 7, -3.8, 0.0)
INDICE.append(guardar(E, dict(titulo="El club: salón, gimnasio y canchas", porque="Salón con oficinas arriba, gimnasio de dos niveles, tenis y pádel entre nogales. Vende lo que la cuota paga y lo que una casa sola no tiene.",
    hora="tarde", centro=[8, 25, 3], dist=80, suelo_z=-0.32, contornos=0.55, bruma=[90, 240], cam=ojo((-44, -24, 5), (8, 26, 4), 60),
    vistas=dict(plaza=ojo((-44, -24, 5), (8, 26, 4), 60), canchas=ojo((30, 80, 8), (4, 48, 2), 60), alta=ojo((-40, -60, 40), (8, 35, 3), 55)))))

# ---------- 9 · Interior: sala, comedor y cocina abiertos al portal ----------
E = Escena("interior"); HX, HY = C3D.HX, C3D.HY
for p in C3D.MODELO["prismas"]: E.P.append(p)
E.suelo(-60, -40, 80, 80, -0.5, COL["pasto"])
for xx, yy in ((HX - 4, HY + 30), (HX + 14, HY + 30), (HX + 5, HY + 36), (-4, 13.4), (16.7, 13.4)): E.nogal(xx, yy, 1.0)
E.persona(HX + 6.9, HY + 9.4, 1.7, "#3d5a80"); E.persona(HX + 1.8, HY + 9.0, 1.7, "#e9c46a")
INDICE.append(guardar(E, dict(titulo="Sala, comedor y cocina abiertos al portal", porque="Desde adentro se ve el portal y los nogales del fondo: es la foto que hace que el comprador se imagine viviendo ahí. Medidas reales, muebles reales.",
    hora="tarde", centro=[HX + 4.5, HY + 11.5, 1.5], dist=9, suelo_z=-0.32, contornos=0.45, bruma=[0, 0], cam=ojo((HX + 1.2, HY + 7.9, 1.6), (HX + 6.0, HY + 14.5, 1.5), 72),
    vistas=dict(portal=ojo((HX + 1.2, HY + 7.9, 1.6), (HX + 6.0, HY + 14.5, 1.5), 72), comedor=ojo((HX + 0.8, HY + 11.2, 1.6), (HX + 8.5, HY + 9.0, 1.3), 72), cocina=ojo((HX + 5.3, HY + 9.5, 1.6), (HX + 7.5, HY + 3.5, 1.3), 70), sala=ojo((HX + 4.8, HY + 7.8, 1.6), (HX + 0.5, HY + 10.5, 1.2), 72)))))

# ---------- 10 · El portal y el jardín al atardecer ----------
E = Escena("portal"); E.suelo(-60, -40, 80, 90, -0.5, COL["pasto2"])
for p in C3D.MODELO["prismas"]: E.P.append(p)
for xx, yy in ((-1.5, 25.8), (14.2, 25.8), (4, 36), (-4, 13.4), (16.7, 13.4), (14, 44)): E.nogal(xx, yy, 0.95, iluminado=True)
E.luz(HX + 1.8, HY + 13.8, 2.6, 1.6); E.luz(HX + 7.0, HY + 13.8, 2.6, 1.6)
for xx in (HX + 0.3, HX + 8.7): E.caja(xx - 0.05, HY + 12.3, 2.5, 0.1, 0.1, 0.1, COL["luz"], "luz", "luz")
E.persona(HX + 3.2, HY + 14.2, 1.7, "#f4f1de"); E.persona(HX + 6.6, HY + 13.3, 1.7, "#9b2226"); E.persona(HX + 4.5, HY + 17, 1.1, "#2a9d8f")
INDICE.append(guardar(E, dict(titulo="El portal y el jardín al atardecer", porque="La vida de atrás: el portal techado con el asador, el jardín y los nogales iluminados. Es la imagen de fin de semana que cierra la venta.",
    hora="atardecer", centro=[HX + 4.5, HY + 15, 2], dist=22, suelo_z=-0.32, contornos=0.45, bruma=[30, 140], cam=ojo((HX + 10.5, HY + 27, 1.7), (HX + 4.0, HY + 13.5, 2.6), 58),
    vistas=dict(jardin=ojo((HX + 10.5, HY + 27, 1.7), (HX + 4.0, HY + 13.5, 2.6), 58), fondo=ojo((HX + 4.5, HY + 32, 1.7), (HX + 4.5, HY + 13, 3.0), 50), portal=ojo((HX + 8.5, HY + 17.5, 1.6), (HX + 1.5, HY + 13.2, 1.5), 68), alta=ojo((HX + 20, HY + 30, 12), (HX + 4.5, HY + 13, 2), 55)))))

# ---------- 11 · La calle de noche, con los nogales iluminados ----------
E = Escena("noche"); E.suelo(-120, -80, 120, 80, -0.5, COL["tierra"])
E.calle(-63.5, 63.5, 0.0, noche=True, autos=0.4, gente=2, n_ini=3)
E.auto(-10, 1.0, math.pi, "#2b2b2b"); E.auto_luces(-10, 1.0, math.pi)
INDICE.append(guardar(E, dict(titulo="La calle de noche", porque="Los nogales iluminados desde abajo, los arbotantes y las ventanas encendidas: la seguridad y el cuidado se ven. Nadie en Torreón vende una calle así de noche.",
    hora="noche", centro=[0, 0, 2.0], dist=40, suelo_z=-0.32, contornos=0.35, bruma=[40, 160], cam=ojo((-34, 0.6, 1.7), (40, 0, 3.0), 58),
    vistas=dict(peaton=ojo((-34, 0.6, 1.7), (40, 0, 3.0), 58), banqueta=ojo((-30, 4.2, 1.7), (30, -2, 3.0), 60), alta=ojo((-50, -30, 22), (10, 2, 2), 55)))))

# ---------- 12 · Las nueve fachadas, una por lote, para los renders de concurso ----------
E = Escena("fachadas"); E.suelo(-120, -80, 120, 80, -0.5, COL["tierra"])
E.calle(-57.15, 57.15, 0.0, lotes=False, arbotantes=False, gente=0, arboles=False)
VF = {}
for i, f in enumerate(SEQ):
    xa = -57.15 + i * LOTE_W
    E.lote(f, xa, 5.5, 0.0, auto=False)
    E.nogal(xa, 6.4, 0.9 + 0.1 * (i % 2), alza=1.4)                    # el nogal en la esquina del lote, con la copa alzada para despejar la fachada
    cx = xa + LOTE_W / 2
    VF["f%d_%s" % (i + 1, f.lower().replace("í", "i"))] = ojo((cx + 13, -9.5, 1.6), (cx - 0.5, 5.5 + 5.0, 3.4), 40)
    VF["frente_%d" % (i + 1)] = ojo((cx, -16, 1.7), (cx, 5.5 + 6, 3.4), 36)
E.nogal(57.15, 6.4, 1.0, alza=1.4)
for i in range(9): E.lote(SEQ[(i + 4) % 9], -57.15 + (i + 1) * LOTE_W, -5.5, math.pi, auto=False); E.nogal(-57.15 + i * LOTE_W, -6.4, 1.0)
E.nogal(57.15, -6.4, 1.0)
for xx in (-45, -20, 5, 30, 55): E.arbotante(xx, -4.6, 6.0, 1.3, 1)
VF["lejos"] = ojo((-96, -4.2, 2.0), (20, 6.5, 3.6), 26)                # la cuadra de lejos, desde la banqueta de enfrente con lente larga
VF["cuadra"] = ojo((-51, -1.5, 7.5), (12, 9, 3.2), 42)                   # la cuadra en escorzo, desde la calle y un poco en alto
VF["alta"] = ojo((-60, -55, 38), (0, 10, 2.0), 40)
INDICE.append(guardar(E, dict(titulo="Las nueve fachadas", porque="Una cuadra con las nueve fachadas seguidas, de frente y en escorzo, de cerca y de lejos: la imagen de concurso de cada una.",
    hora="tarde", centro=[0, 8, 3], dist=40, suelo_z=-0.32, contornos=0.5, bruma=[60, 180], cam=VF["f9_horizonte"], vistas=VF)))

json.dump(INDICE, open(os.path.join(OUT, "index.json"), "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    for e in INDICE: print(e["id"], e["prismas"], "prismas")
