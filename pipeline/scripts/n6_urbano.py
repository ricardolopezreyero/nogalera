"""N6 · la calle bien hecha para el modelo 3D: arroyo, guarnición, franja de servicio, banqueta libre, esquinas con radio, rampas de cochera,
orejas alrededor de los nogales que quedan en el paso, bulevar con camellón, la pista perimetral continua y los macetones con el nombre
de cada calle en todos los cruces. Lo usa n6_completo.py. Todo sale del plano (confort.geojson) en el marco alineado de n6_marco.py."""
import math
import n6_marco as M
Z_ASF, Z_BQ = -0.47, -0.32                                   # nivel del asfalto y de la banqueta (guarnición de 15 cm)
C_BQ, C_GUARN, C_FRANJA, C_ASF, C_PISTA, C_MESA = "#c6c2b9", "#8f8b84", "#a79c8b", "#5c5c5c", "#b4563c", "#d0cdc5"
R_ESQ = M.ROW / 2 - M.A2                                     # radio de la esquina: la banqueta completa (2.47 m)
H2 = M.ROW / 2

class Trazo:
    def __init__(self, E, feats, sg, uv, VC, UC, UA, VL, lim, troncos, acceso_x=(-19.6, 19.6), acceso_y=85.17):
        self.E, self.uv, self.VC, self.UC, self.UA, self.VL, self.lim = E, uv, VC, UC, UA, VL, lim
        self.adentro = M.meter(lim, M.PISTA["banda"]); self.T = troncos; self.rot = []; self.bahias = {}
        self.bul = next((M.caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]]) for f in feats if f["properties"]["capa"] == "bulevar"), None)
        self.bul_arr = sorted(M.caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]]) for f in feats if f["properties"]["capa"] == "arroyo")
        B = []
        for f in feats:
            if f["properties"]["capa"] in ("lote", "parque", "comunal", "plaza_acceso", "comercio", "ptar"): B.append([uv(*c) for c in f["geometry"]["coordinates"][0]])
        for f in sg:
            if f["properties"].get("capa") in ("agua_pozo", "agua_tanque", "acopio", "ptar_planta", "vaso"): B.append([uv(*c) for c in f["geometry"]["coordinates"][0]])
        B.append([(UA + acceso_x[0], VL - 3), (UA + acceso_x[1], VL - 3), (UA + acceso_x[1], VL + acceso_y), (UA + acceso_x[0], VL + acceso_y)])
        self.acc_norte = VL + acceso_y
        self.B = [(M.caja_de(p), p if len(p) != 5 else None) for p in B]; self.bins = {}
        for i, (b, _) in enumerate(self.B):
            for gx in range(int(b[0] // 40), int(b[1] // 40) + 1):
                for gy in range(int(b[2] // 40), int(b[3] // 40) + 1): self.bins.setdefault((gx, gy), []).append(i)
        self.COCH = M.cocheras(dict(features=feats), uv, VC)
        self._ejes()
    def libre(self, x, y, margen=0.0):
        """¿El punto es calle (no cae en lote, parque, club, plaza ni fuera de la barda)?"""
        if not M.dentro(x, y, self.adentro): return False
        for i in self.bins.get((int(x // 40), int(y // 40)), []):
            b, p = self.B[i]
            if b[0] - margen < x < b[1] + margen and b[2] - margen < y < b[3] + margen and (p is None or M.dentro(x, y, p)): return False
        return True
    def _tramos(self, f, a, b, minimo):
        o = []; x = a; ini = None
        while x <= b:
            if f(x):
                if ini is None: ini = x
            elif ini is not None:
                if x - 0.5 - ini >= minimo: o.append((self._fino(f, ini, -1), self._fino(f, x - 0.5, 1)))
                ini = None
            x += 0.5
        if ini is not None and b - ini >= minimo: o.append((self._fino(f, ini, -1), self._fino(f, b, 1)))
        return o
    def _fino(self, f, x, s):
        for k in range(1, 11):
            if not f(x + s * k * 0.05): return x + s * (k - 1) * 0.05
        return x + s * 0.5
    def _ejes(self):
        us = [p[0] for p in self.lim]; vs = [p[1] for p in self.lim]
        self.largas = {n: self._tramos(lambda x, v=v: self.libre(x, v), min(us), max(us), 20) for n, v in self.VC.items() if n != "Nogal"}
        self.cruces = {n: self._tramos(lambda y, u=u: self.libre(u, y), min(vs), max(vs), 12) for n, u in self.UC.items()}
    def sigue_larga(self, nombre, uc, sx): vc = self.VC[nombre]; return any(a < uc + sx * 9 < b for a, b in self.largas.get(nombre, []))
    def sigue_cruce(self, nombre, v, sy):
        if nombre == "Garza" and sy < 0 and abs(v - (self.acc_norte + H2)) < 1.0: return True     # Encino con el acceso: Garza sigue al sur como la calle de entrada
        return any(a < v + sy * (H2 + 3.5) < b for a, b in self.cruces.get(nombre, []))
    # ---------- piezas ----------
    def losa(self, x0, y0, x1, y1, color=C_BQ, mat=""): 
        if x1 - x0 > 0.02 and y1 - y0 > 0.02: self.E.caja(x0, y0, Z_ASF - 0.03, x1 - x0, y1 - y0, Z_BQ - Z_ASF + 0.03, color, "suelo", mat or "suelo")
    def tapa(self, x0, y0, x1, y1, color, mat="suelo", dz=0.004):
        if x1 - x0 > 0.02 and y1 - y0 > 0.02: self.E.caja(x0, y0, Z_BQ, x1 - x0, y1 - y0, dz, color, "suelo", mat)
    def asfalto(self, x0, y0, x1, y1): self.E.caja(x0, y0, Z_ASF - 0.05, x1 - x0, y1 - y0, 0.05, C_ASF, "suelo", "suelo")
    def esquina(self, cx, cy, sx, sy, r=R_ESQ):
        """Cuarto de círculo de banqueta con centro en la esquina del lote, abierto hacia el cruce; con su guarnición y su franja podotáctil."""
        E = self.E; a0 = math.atan2(-sy, -sx); pts = [(cx, cy)]; n = 8
        a1 = math.atan2(-sy, 0); a2 = math.atan2(0, -sx)
        if abs(a2 - a1) > math.pi: a2 += 2 * math.pi * (1 if a1 > a2 else -1)
        arco = [(cx + r * math.cos(a1 + (a2 - a1) * k / n), cy + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
        self.asfalto(min(cx, cx - sx * r), min(cy, cy - sy * r), max(cx, cx - sx * r), max(cy, cy - sy * r))       # el asfalto llega hasta la curva
        E.prisma(pts + arco, Z_ASF - 0.03, Z_BQ - Z_ASF + 0.03, C_BQ, "suelo", "suelo")
        for (xa, ya), (xb, yb) in zip(arco[:-1], arco[1:]):                                     # guarnición por tramos, por dentro de la curva
            l = math.hypot(xb - xa, yb - ya) + 0.02; mx, my = (xa + xb) / 2, (ya + yb) / 2; k = (r - M.GUARN / 2 - 0.02) / math.hypot(mx - cx, my - cy); mx, my = cx + (mx - cx) * k, cy + (my - cy) * k
            E.caja(mx - l / 2, my - M.GUARN / 2, Z_BQ, l, M.GUARN, 0.006, C_GUARN, "suelo", "suelo", rot=math.atan2(yb - ya, xb - xa), px=mx, py=my)
        for k in (2, 6):                                                                         # dos rampas: una hacia cada cruce peatonal, con su franja amarilla podotáctil
            a = a1 + (a2 - a1) * k / n; px, py = cx + (r - 0.55) * math.cos(a), cy + (r - 0.55) * math.sin(a)
            E.caja(px - 0.6, py - 0.3, Z_BQ, 1.2, 0.6, 0.008, "#e2c044", "suelo", "suelo", rot=a + math.pi / 2, px=px, py=py)
    def banda(self, eje, c, s, a, b, nombre=None, a_arroyo=M.A2, ancho=None, franja=True):
        """Banqueta de un lado de una calle: eje 'u' (calle larga, c = v del eje) o 'v' (transversal, c = u del eje); s = +1 o −1; de a a b sobre el eje."""
        if b - a < 0.3: return
        w = ancho or (H2 - a_arroyo); g0, g1 = c + s * a_arroyo, c + s * (a_arroyo + w); lo, hi = min(g0, g1), max(g0, g1)
        coch = sorted((max(a, x0), min(b, x1)) for x0, x1 in self.COCH.get((nombre, s), []) if x1 > a and x0 < b) if eje == "u" and nombre else []
        if eje == "u": self.losa(a, lo, b, hi)
        else: self.losa(lo, a, hi, b)
        # guarnición y franja de servicio: corridas, salvo frente a las cocheras (ahí la guarnición baja y la banqueta pasa lisa)
        libres = []; x = a
        for x0, x1 in coch:
            if x0 - x > 0.2: libres.append((x, x0))
            x = max(x, x1)
        if b - x > 0.2: libres.append((x, b))
        gq = (g0, g0 + s * M.GUARN); fq = (g0 + s * M.GUARN, g0 + s * (M.GUARN + M.FRANJA))
        for x0, x1 in libres:
            if eje == "u":
                self.tapa(x0, min(gq), x1, max(gq), C_GUARN, dz=0.006)
                if franja: self.tapa(x0, min(fq), x1, max(fq), C_FRANJA, "adoquin")
            else:
                self.tapa(min(gq), x0, max(gq), x1, C_GUARN, dz=0.006)
                if franja: self.tapa(min(fq), x0, max(fq), x1, C_FRANJA, "adoquin")
        for x0, x1 in coch:                                                                      # rampa de cochera: escalón a media altura del lado del arroyo
            self.E.caja(x0, min(g0, g0 - s * 0.4), Z_ASF, x1 - x0, 0.4, 0.075, "#b9b5ac", "suelo", "suelo")
        return libres
    def oreja(self, u, v, vc, s, nombre):
        """El nogal queda en el paso: la banqueta sale 1.2 m al arroyo, 4 m de largo, y el peatón lo rodea por el lado de la calle."""
        L, sal = M.OREJA["largo"], M.OREJA["saliente"]; x0, x1 = u - L / 2, u + L / 2
        for a, b in self.COCH.get((nombre, s), []):
            if a < u < b: return False                        # frente a una cochera no cabe: se reporta aparte
            if a < x1 and b > u: x1 = min(x1, a)
            if b > x0 and a < u: x0 = max(x0, b)
        if x1 - x0 < 2.2: return False
        g = vc + s * M.A2; y0, y1 = sorted((g, g - s * sal))
        self.losa(x0, y0, x1, y1); self.tapa(x0, y0 if s > 0 else y1 - M.GUARN, x1, y0 + M.GUARN if s > 0 else y1, C_GUARN, dz=0.006)
        for xx in (x0, x1 - M.GUARN): self.tapa(xx, y0, xx + M.GUARN, y1, C_GUARN, dz=0.006)
        for xx in (x0 + 0.35, x1 - 0.35): self.E.cil(xx, g - s * (sal - 0.3), 0.06, Z_BQ, 0.75, "#3a3a3a", "mob", n=6); self.E.cil(xx, g - s * (sal - 0.3), 0.065, Z_BQ + 0.6, 0.08, "#f1d35a", "mob", n=6)   # bolardos con banda reflejante
        return True
    def rejilla(self, u, v, r=0.75):
        """Alcorque a nivel: rejilla de acero que se puede pisar alrededor del tronco."""
        E = self.E; E.caja(u - r, v - r, Z_BQ, 2 * r, 2 * r, 0.006, "#5a554d", "suelo", "metal")
        for k in range(5): E.caja(u - r + 0.1 + k * (2 * r - 0.2) / 4 - 0.02, v - r + 0.08, Z_BQ + 0.006, 0.04, 2 * r - 0.16, 0.003, "#2e2b27", "suelo", "metal")
        E.cil(u, v, 0.42, Z_BQ + 0.004, 0.006, "#6b5a45", "suelo", "tierra", n=10)
    def maceton(self, x, y, eje, texto, largo=1.5):
        """Macetón de nomenclatura en la franja de servicio: jardinera baja de concreto con flores y la placa con el nombre de la calle por sus dos caras."""
        E = self.E; a, f = largo, 0.5; h = 0.52
        x0, y0, w, d = (x - a / 2, y - f / 2, a, f) if eje == "u" else (x - f / 2, y - a / 2, f, a)
        E.caja(x0, y0, Z_BQ, w, d, h, "#d9d5cd", "mob", "concreto_liso"); E.caja(x0 + 0.06, y0 + 0.06, Z_BQ + h - 0.03, w - 0.12, d - 0.12, 0.04, "#5a4632", "suelo", "tierra")
        for k in range(4):
            t = (k + 0.5) / 4; px, py = (x0 + t * w, y) if eje == "u" else (x, y0 + t * d)
            E.cil(px, py, 0.17, Z_BQ + h, 0.2, E.rnd.choice(["#4f7d3a", "#5f8c42"]), "plantas", n=6, fase=E.rnd.random()); E.cil(px + 0.03, py, 0.09, Z_BQ + h + 0.2, 0.07, E.rnd.choice(["#9b5de5", "#f4a261", "#f8f4e3", "#ef476f"]), "plantas", n=6)
        for s in (1, -1):
            if eje == "u": self.rot.append([texto, round(x, 2), round(y + s * (f / 2 + 0.012), 3), Z_BQ + 0.12, a - 0.16, 0.3, round(s * math.pi / 2, 4), "calle"])
            else: self.rot.append([texto, round(x + s * (f / 2 + 0.012), 3), round(y, 2), Z_BQ + 0.12, a - 0.16, 0.3, 0.0 if s > 0 else round(math.pi, 4), "calle"])
    # ---------- las calles ----------
    def calles(self):
        E, VC, UC = self.E, self.VC, self.UC; A2 = M.A2; n_esq = n_mac = n_ore = 0; sin_oreja = 0
        cruza = {}                                             # (larga, cruce) → {(sx, sy)} cuadrantes con esquina
        for nl, tr in self.largas.items():
            vc = VC[nl]
            for a, b in tr:
                self.asfalto(a, vc - A2, b, vc + A2)
                for s in (1, -1):
                    cortes = sorted([(UC[nx] - H2, UC[nx] + H2) for nx in UC if a < UC[nx] < b and self.sigue_cruce(nx, vc, s)] + self.bahias.get((nl, s), []))
                    x = a
                    for c0, c1 in cortes + [(b, b)]:
                        if c0 - x > 0.3: self.banda("u", vc, s, x, min(c0, b), nl)
                        x = max(x, c1)
                # raya central discontinua, registros y bocas de tormenta
                E.raya_central(a + 8, b - 8, vc)
                for k in range(int((b - a) / 70)): xx = a + 35 + k * 70; E.registro(xx, vc + 1.2); E.boca_tormenta(xx + 12, vc + A2 - 0.36); E.boca_tormenta(xx + 12, vc - A2 + 0.01)
                for fin, s in ((a, -1), (b, 1)):               # la calle termina en la pista: guarnición de cierre y tres bolardos
                    if not self.libre(fin + s * 1.0, vc): 
                        if not M.dentro(fin + s * 1.5, vc, self.adentro):
                            for dy in (-1.8, 0, 1.8): E.bolardo(fin - s * 0.4, vc + dy)
        for nx, tr in self.cruces.items():
            uc = UC[nx]
            for a, b in tr:
                if nx == "Garza": a = max(a, self.acc_norte)   # al sur de Encino, Garza es el acceso (lo dibuja n6_completo)
                if b - a < 4: continue
                self.asfalto(uc - A2, a, uc + A2, b)
                for s in (1, -1):
                    cortes = sorted((VC[nl] - H2, VC[nl] + H2) for nl in self.largas if a - 1 < VC[nl] < b + 1 and self.sigue_larga(nl, uc, s))
                    if self.bul and a < self.bul[3] and b > self.bul[2]: cortes = sorted(cortes + [(self.bul[2], self.bul[3])])
                    y = a
                    for c0, c1 in cortes + [(b, b)]:
                        if c0 - y > 0.3: self.banda("v", uc, s, y, min(c0, b), None)
                        y = max(y, c1)
                k = a + 8
                while k < b - 8:
                    if not (self.bul and self.bul[2] - 2 < k < self.bul[3]): E.caja(uc - 0.06, k, Z_ASF + 0.004, 0.12, 2.0, 0.006, "#f1d35a", "suelo", "suelo")
                    k += 5.0
        # esquinas, cruces peatonales, altos y macetones de nomenclatura
        for nl in self.largas:
            vc = VC[nl]
            for nx, uc in UC.items():
                if not any(a - H2 - 0.6 <= uc <= b + H2 + 0.6 for a, b in self.largas[nl]): continue
                q = [(sx, sy) for sx in (1, -1) for sy in (1, -1) if self.sigue_larga(nl, uc, sx) and self.sigue_cruce(nx, vc, sy)]
                if not q: continue
                cruza[(nl, nx)] = q
                for sx, sy in q: self.esquina(uc + sx * H2, vc + sy * H2, sx, sy); n_esq += 1
                lados_y = {sy for _, sy in q}; lados_x = {sx for sx, _ in q}
                for sy in lados_y: E.cruce_peatonal(uc + A2, vc + (3.4 if sy > 0 else -5.8), 2.4, math.pi / 2, 2 * A2)        # cebra para cruzar la transversal (rayas en el sentido de los autos)
                for sx in lados_x: E.cruce_peatonal(uc + (3.4 if sx > 0 else -5.8), vc - A2, 2.4, 0.0, 2 * A2)                # cebra para cruzar la calle larga
                for sx, sy in q:
                    if sx == sy:                              # nomenclatura en las esquinas noreste y suroeste (las luminarias van en la noroeste y la sureste)
                        xm = M.libre_en(uc + sx * (H2 + 1.9), [(a - 0.9, b + 0.9) for a, b in self.COCH.get((nl, sy), [])], margen=0.0)
                        self.maceton(xm, vc + sy * M.V_FRANJA, "u", nl.upper()); self.maceton(uc + sx * M.V_FRANJA, vc + sy * (H2 + 1.9), "v", nx.upper()); n_mac += 2
                    else: E.poste_senal(uc + sx * M.V_FRANJA, vc + sy * (H2 + 0.9), "alto")
                if len(q) < 4:                               # cruce en T: que no falte el nombre de ninguna de las dos calles
                    if not any(sx == sy for sx, sy in q):
                        sx, sy = q[0]; self.maceton(M.libre_en(uc + sx * (H2 + 1.9), [(a - 0.9, b + 0.9) for a, b in self.COCH.get((nl, sy), [])], margen=0.0), vc + sy * M.V_FRANJA, "u", nl.upper()); self.maceton(uc + sx * M.V_FRANJA, vc + sy * (H2 + 1.9), "v", nx.upper()); n_mac += 2
        # nogales en la banqueta: rejilla a nivel; si el tronco deja menos de 1.2 m por los dos lados, oreja
        for (u, v) in self.T:
            for nl, vc in VC.items():
                if nl == "Nogal" or not any(a < u < b for a, b in self.largas.get(nl, [])): continue
                dd = abs(v - vc); s = 1 if v > vc else -1
                if A2 + M.GUARN < dd < H2:
                    if any(abs(u - UC[nx]) < H2 for nx in UC): break
                    self.rejilla(u, v, min(0.75, max(0.45, H2 - dd + 0.2, dd - A2 - M.GUARN)))
                    if M.V_LIBRE + 0.27 < dd < H2 - 0.27:
                        if self.oreja(u, v, vc, s, nl): n_ore += 1
                        else: sin_oreja += 1
                    break
        self.cruza = cruza
        return dict(esquinas=n_esq, macetones=n_mac, orejas=n_ore, sin_oreja=sin_oreja)
    # ---------- el bulevar ----------
    def bulevar(self, feats):
        E, UC = self.E, self.UC
        if not self.bul: return 0
        u0, u1, v0, v1 = self.bul; (a0, a1, s0, s1), (b0, b1, n0, n1) = self.bul_arr[0], self.bul_arr[1]; n_mac = 0
        cam = (s1, n0)                                         # camellón entre los dos arroyos
        self.asfalto(max(a0, u0), s0, min(a1, u1), s1); self.asfalto(max(b0, u0), n0, min(b1, u1), n1)
        pasa = {nx: (any(a < v0 - 4 < b for a, b in self.cruces[nx]), any(a < v1 + 4 < b for a, b in self.cruces[nx])) for nx in UC}
        xs = sorted(UC[nx] for nx in UC if u0 < UC[nx] < u1 and any(pasa[nx]))
        for lado, (g0, g1, s) in (("sur", (v0, s0, -1)), ("norte", (n1, v1, 1))):
            cortes = sorted((UC[nx] - H2, UC[nx] + H2) for nx in UC if u0 < UC[nx] < u1 and pasa[nx][0 if s < 0 else 1])
            x = u0
            for c0, c1 in cortes + [(u1, u1)]:
                if c0 - x > 0.3:
                    self.losa(x, g0, c0, g1)
                    gq = (s0 - M.GUARN, s0) if s < 0 else (n1, n1 + M.GUARN); fq = (s0 - M.GUARN - M.FRANJA, s0 - M.GUARN) if s < 0 else (n1 + M.GUARN, n1 + M.GUARN + M.FRANJA)
                    xx = x
                    for q0, q1 in sorted((max(x, a_), min(c0, b_)) for a_, b_ in self.COCH.get(("Nogal", s), []) if b_ > x and a_ < c0) + [(c0, c0)]:
                        if q0 - xx > 0.2: self.tapa(xx, gq[0], q0, gq[1], C_GUARN, dz=0.006); self.tapa(xx, fq[0], q0, fq[1], C_FRANJA, "adoquin")
                        if q1 > q0: E.caja(q0, (s0 if s < 0 else n1 - 0.4), Z_ASF, q1 - q0, 0.4, 0.075, "#b9b5ac", "suelo", "suelo")
                        xx = max(xx, q1)
                x = max(x, c1)
            for nx in UC:
                uc = UC[nx]
                if not (u0 < uc < u1 and pasa[nx][0 if s < 0 else 1]): continue
                for sx in (1, -1):                              # esquina: tramo recto de la banqueta de la transversal y cuarto de círculo
                    yc = (s0 - R_ESQ) if s < 0 else (n1 + R_ESQ)
                    self.losa(min(uc + sx * M.A2, uc + sx * H2), min(yc, v0 if s < 0 else v1), max(uc + sx * M.A2, uc + sx * H2), max(yc, v0 if s < 0 else v1))
                    self.esquina(uc + sx * H2, yc, sx, s)
                    if sx == s:
                        self.maceton(uc + sx * (H2 + 2.2), (s0 - M.GUARN - M.FRANJA / 2) if s < 0 else (n1 + M.GUARN + M.FRANJA / 2), "u", "BULEVAR NOGAL", 2.2)
                        self.maceton(uc + sx * M.V_FRANJA, (v0 + 1.6) if s < 0 else (v1 - 1.6), "v", nx.upper()); n_mac += 2
                self.asfalto(uc - M.A2, v0 if s < 0 else n1, uc + M.A2, s0 if s < 0 else v1)
                E.cruce_peatonal(uc - M.A2, (s0 - R_ESQ - 2.6) if s < 0 else (n1 + R_ESQ + 0.2), 2 * M.A2, 0.0, 2.4)
        # camellón: jardín de lluvia con sendero de 2.4 m; se abre en cada transversal y el sendero cruza los arroyos por mesas a nivel
        x = u0 + 1
        for uc in xs + [u1 + H2]:
            c0 = uc - M.A2 - 1.2
            if c0 - x > 3:
                self.losa(x, cam[0], c0, cam[1], "#86b35f"); cy = (cam[0] + cam[1]) / 2
                E.caja(x + 1.2, cy - 1.2, Z_BQ, c0 - x - 2.4, 2.4, 0.012, "#dad7d0", "suelo", "suelo")
                for xx, yy, ww, dd in ((x, cam[0], c0 - x, M.GUARN), (x, cam[1] - M.GUARN, c0 - x, M.GUARN), (x, cam[0], M.GUARN, cam[1] - cam[0]), (c0 - M.GUARN, cam[0], M.GUARN, cam[1] - cam[0])): self.tapa(xx, yy, xx + ww, yy + dd, C_GUARN, dz=0.02)
                k = x + 2.0
                while k < c0 - 2:
                    for yy in (cam[0] + 0.75, cam[1] - 0.75): E.cil(k + E.rnd.uniform(-0.3, 0.3), yy + E.rnd.uniform(-0.15, 0.15), E.rnd.uniform(0.25, 0.42), Z_BQ, E.rnd.uniform(0.3, 0.6), E.rnd.choice(["#6f9a4a", "#8aa85e", "#5f8c42"]), "plantas", n=6)
                    k += 2.4
                self.rot.append(["BULEVAR NOGAL", round(c0 - 1.3, 2), round(cy, 2), Z_BQ + 0.1, 2.0, 0.3, 0.0, "calle"]); self.rot.append(["BULEVAR NOGAL", round(x + 1.3, 2), round(cy, 2), Z_BQ + 0.1, 2.0, 0.3, round(math.pi, 4), "calle"])
                for xx in (c0 - 1.3, x + 1.3): E.caja(xx - 0.06, cy - 1.1, Z_BQ, 0.12, 2.2, 0.52, "#d9d5cd", "mob", "concreto_liso")
            if uc < u1:
                self.asfalto(uc - M.A2 - 1.2, cam[0], uc + M.A2 + 1.2, cam[1])
            x = uc + M.A2 + 1.2
        return n_mac
    # ---------- la pista ----------
    def pista(self):
        """Pista de 3 m, roja, con raya central y orillas, sobre su eje; en cada nogal que queda en el carril se abre a toda la banda y lo rodea."""
        E = self.E; P = M.eje_pista(self.lim, self.UA, self.VL); w = M.PISTA["ancho"]; n = len(P); abre = 0
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; l = math.dist(a, b); ang = math.atan2(b[1] - a[1], b[0] - a[0])
            E.caja(a[0], a[1] - w / 2, Z_BQ - 0.06, l, w, 0.062, C_PISTA, "suelo", "tartan", rot=ang, px=a[0], py=a[1])
            E.cil(a[0], a[1], w / 2, Z_BQ - 0.06, 0.062, C_PISTA, "suelo", "tartan", n=14)
            for off, ww in ((-w / 2 + 0.05, 0.08), (w / 2 - 0.13, 0.08)): E.caja(a[0], a[1] + off, Z_BQ + 0.002, l, ww, 0.004, "#f4f1ea", "suelo", "suelo", rot=ang, px=a[0], py=a[1])
            k = 0.0
            while k < l - 1.5: E.caja(a[0] + k, a[1] - 0.04, Z_BQ + 0.002, 1.5, 0.08, 0.004, "#f4f1ea", "suelo", "suelo", rot=ang, px=a[0], py=a[1]); k += 4.5
        for (u, v) in self.T:                                  # nogales en el carril
            for i in range(n):
                a, b = P[i], P[(i + 1) % n]; l2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; t = max(0, min(1, ((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / l2))
                qx, qy = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
                if math.hypot(u - qx, v - qy) < w / 2 + M.TRONCO:
                    ang = math.atan2(b[1] - a[1], b[0] - a[0]); B = M.PISTA["banda"]
                    E.caja(qx - 4, qy - B / 2, Z_BQ - 0.06, 8, B, 0.063, C_PISTA, "suelo", "tartan", rot=ang, px=qx, py=qy)
                    E.cil(u, v, 0.62, Z_BQ + 0.003, 0.05, "#8a8578", "suelo", n=12); E.cil(u, v, 0.52, Z_BQ + 0.006, 0.05, "#6b5a45", "suelo", "tierra", n=12); abre += 1; break
        d = 0.0; L = M.largo_de(P); km = 0                     # marcas de distancia cada 100 m: placa baja y número pintado en el piso
        while d < L - 50:
            (x, y), rumbo = M.punto_en(P, d); nx, ny = -math.sin(rumbo), math.cos(rumbo); txt = "KM 0 · SALIDA" if d == 0 else (f"{d / 1000:.1f} KM")
            px, py = x - nx * (w / 2 + 0.45), y - ny * (w / 2 + 0.45)
            E.caja(px - 0.35, py - 0.06, Z_BQ, 0.7, 0.12, 0.5, "#d9d5cd", "mob", "concreto_liso", rot=rumbo, px=px, py=py)
            self.rot.append([txt, round(px + nx * 0.07, 3), round(py + ny * 0.07, 3), Z_BQ + 0.14, 0.62, 0.26, round(rumbo + math.pi / 2, 4), "pista"])
            self.rot.append([txt, round(x, 2), round(y, 2), Z_BQ + 0.008, 1.6, 0.42, round(rumbo, 4), "piso"])
            d += 100.0
        self.eje = P
        return dict(largo=round(L), abre=abre)
    # ---------- lo que no es calle, lote ni parque: jardín ----------
    def es_calle(self, x, y, m=0.4):
        for n, tr in self.largas.items():
            if abs(y - self.VC[n]) < H2 + m and any(a - m < x < b + m for a, b in tr): return True
        for n, tr in self.cruces.items():
            if abs(x - self.UC[n]) < H2 + m and any(a - m < y < b + m for a, b in tr): return True
        if self.bul and self.bul[0] - m < x < self.bul[1] + m and self.bul[2] - m < y < self.bul[3] + m: return True
        return False
    def jardines(self, pasto="#7aa855"):
        """Rellena de jardín (pasto, arbustos, flores, árboles jóvenes) todo lo que queda dentro de la barda y no es calle, lote, parque, club ni plaza."""
        E = self.E; r = E.rnd; us = [p[0] for p in self.lim]; vs = [p[1] for p in self.lim]; n = 0; m2 = 0.0
        def resto(x, y): return self.libre(x, y, 0.05) and not self.es_calle(x, y)
        def celda(x, y, t):
            nonlocal n, m2
            pts = [(x + t / 2, y + t / 2), (x + 0.02, y + 0.02), (x + t - 0.02, y + 0.02), (x + t - 0.02, y + t - 0.02), (x + 0.02, y + t - 0.02)]; k = sum(1 for p in pts if resto(*p))
            if k == 5:
                E.caja(x, y, -0.5, t, t, 0.17, pasto, "suelo", "suelo"); n += 1; m2 += t * t
                if t >= 3.5:
                    q = r.random()
                    if q < 0.30:
                        for _ in range(3): E.arbusto(x + r.random() * t, y + r.random() * t, 0.4 + r.random() * 0.35, 0.5 + r.random() * 0.5)
                    elif q < 0.42: E.flores(x + 0.5, y + 0.5, t - 1, t - 1, 14)
                    elif q < 0.52: E.arbol_joven(x + t / 2, y + t / 2, 2.6 + r.random() * 1.4)
                    elif q < 0.58: E.agave(x + t / 2, y + t / 2, 0.6); E.grava_jardin(x + t / 2 - 1.2, y + t / 2 - 1.2, 2.4, 2.4)
            elif k > 0 and t > 1.8:
                for dx in (0, t / 2):
                    for dy in (0, t / 2): celda(x + dx, y + dy, t / 2)
        x = math.floor(min(us) / 7) * 7
        while x < max(us):
            y = math.floor(min(vs) / 7) * 7
            while y < max(vs): celda(x, y, 7.0); y += 7.0
            x += 7.0
        return dict(celdas=n, m2=round(m2))
    def banda_perimetral(self, salta, pasto="#7aa855"):
        """La banda de 5 m junto a la barda (y 2.5 m más hacia adentro, para cerrar contra los jardines): pasto con un seto bajo del lado de la barda.
        `salta(x, y)` dice dónde no va (la boca del acceso)."""
        E = self.E; L = self.lim[:-1] if self.lim[0] == self.lim[-1] else self.lim; I = M.meter(self.lim, 7.5); S = M.meter(self.lim, 0.9); n = len(L)
        for i in range(n):
            a, b, ia, ib, sa, sb = L[i], L[(i + 1) % n], I[i], I[(i + 1) % n], S[i], S[(i + 1) % n]; l = math.dist(a, b); k = max(1, int(l / 12))
            for j in range(k):
                t0, t1 = j / k, (j + 1) / k; P = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                q = [P(a, b, t0), P(a, b, t1), P(ia, ib, t1), P(ia, ib, t0)]
                if salta(sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4): continue
                E.prisma(q, -0.5, 0.165, pasto, "suelo", "suelo")
                for t in (t0 + (t1 - t0) * 0.25, t0 + (t1 - t0) * 0.75):
                    px, py = P(sa, sb, t); E.cil(px, py, 0.42, -0.34, 0.55 + E.rnd.random() * 0.2, E.rnd.choice(["#3f7a32", "#4a8a3a", "#4f7d3a"]), "plantas", n=7, fase=E.rnd.random())
