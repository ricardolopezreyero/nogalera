"""N6 · banquetas libres, pista continua, entrada y luz. Ajuste sobre el diseño ya calculado (como n6_parque3.py).

Lo que cambia en los datos:
1. Sección de calle: 6 m de arroyo y banquetas de 2.47 m (guarnición, franja de servicio de 60 cm y 1.72 m libres). Los arbotantes de calle
   estaban a 4.6 m del eje, a media banqueta: pasan a la franja de servicio, fuera de las cocheras y lejos de los troncos.
2. El mini súper quedaba fuera del terreno (cruzaba el lindero poniente): se mete a la plaza del acceso.
3. Luz que faltaba: el Parque Quetzal y las bahías de visitas (son posteriores al cálculo de luz), andadores y juegos de los tres parques,
   el paseo peatonal de la entrada, las piernas de la pista en el acceso, la mesa de cruce y los nombres de la entrada.
4. La pista ya no cruza los carriles del acceso en el lindero: sube por las orillas y cruza por una mesa detrás de las plumas.
Actualiza luces.json (inventario y resumen), confort.geojson (súper, resumen) y arboles_confort.json. Idempotente:
    python3 scripts/n6_paseo.py [../public/datos]"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n6_marco as M
import n6_acceso_calc as ACC
OUT = sys.argv[1] if len(sys.argv) > 1 else M.DAT
FC, SV, uv, ll = M.marco(OUT); R = FC["resumen"]; feats = FC["features"]
if R.get("paseo"):
    print("n6_paseo: ya aplicado"); sys.exit(0)
LZ = json.load(open(f"{OUT}/luces.json")); ARB = json.load(open(f"{OUT}/arboles_confort.json"))
VC, UC, UA, VL = M.ejes(FC, uv); TIP = LZ["tipos"]; S = M.V_FRANJA
lim = [uv(*c) for c in next(f for f in feats if f["properties"]["capa"] == "limite")["geometry"]["coordinates"][0]]
adentro = M.meter(lim, M.PISTA["banda"])
def capa(c): return [f for f in feats if f["properties"]["capa"] == c]
def caja(f): return M.caja_de([uv(*c) for c in f["geometry"]["coordinates"][0]])
def rect(u0, u1, v0, v1): return {"type": "Polygon", "coordinates": [[ll(u0, v0), ll(u1, v0), ll(u1, v1), ll(u0, v1), ll(u0, v0)]]}
T = [(uv(a[0], a[1]), a) for a in ARB if not a[2]]                                  # nogales que se quedan
def tronco_cerca(u, v, r): return any(abs(t[0][0] - u) < r and abs(t[0][1] - v) < r and math.hypot(t[0][0] - u, t[0][1] - v) < r for t in T)
def signo(x): return 1 if x > 0 else -1

# 1) el mini súper, adentro del terreno: el rectángulo del mismo tamaño que tape menos nogales, pegado al andador poniente del acceso
sup = next(f for f in capa("comercio") if "súper" in f["properties"].get("nombre", "")); u0, u1, v0, v1 = caja(sup); w, d = u1 - u0, v1 - v0
fuera = not all(M.dentro(x, y, adentro) for x in (u0, u1) for y in (v0, v1))
quita_sup = 0
if fuera:
    mejor = None
    for k in range(0, 30):
        for j in range(0, 12):
            a, b = UA - 21.5 - j * 0.5 - w, VL + 34 + k * 0.5
            if b + d > VL + 62 or not all(M.dentro(x, y, adentro) for x in (a, a + w) for y in (b, b + d)): continue
            n = sum(1 for t in T if a - 1 < t[0][0] < a + w + 1 and b - 1 < t[0][1] < b + d + 1)
            if mejor is None or n < mejor[0]: mejor = (n, a, b)
    n, a, b = mejor; sup["geometry"] = rect(a, a + w, b, b + d)
    for t in T:
        if a - 1 < t[0][0] < a + w + 1 and b - 1 < t[0][1] < b + d + 1: t[1][2] = 1; quita_sup += 1
    T = [t for t in T if not t[1][2]]

# 2) arbotantes de calle: a la franja de servicio, fuera de cocheras y lejos de troncos
COCH = M.cocheras(FC, uv, VC)
def calle_de(v): return min(VC, key=lambda k: abs(VC[k] - v))
def cruce_de(u): return min(UC, key=lambda k: abs(UC[k] - u))
def acomoda_u(u, v, calle, lado, rango=7.0):
    """Sobre la franja de una calle larga: el punto más cercano que no cae en cochera ni a menos de 1.2 m de un tronco."""
    oc = COCH.get((calle, lado), [])
    for k in range(int(rango / 0.25) + 1):
        for s in (1, -1):
            x = u + s * k * 0.25
            if not any(a - 0.6 < x < b + 0.6 for a, b in oc) and not tronco_cerca(x, v, 1.2): return x
    return u
movidas = 0
for p in LZ["p"]:
    if TIP[p[2]] != "calle": continue
    u, v = uv(p[0], p[1]); desc = p[4]; nc, nx = calle_de(v), cruce_de(u)
    if nc == "Nogal": continue
    if "esquina" in desc:                                    # en la esquina: sobre la franja de la calle larga, pasando la curva de la guarnición
        sx, sy = signo(u - UC[nx]), signo(v - VC[nc]); v2 = VC[nc] + sy * S; u2 = acomoda_u(UC[nx] + sx * (M.ROW / 2 + 1.6), v2, nc, sy, 3.0)
    elif "acera norte" in desc or "acera sur" in desc:
        sy = signo(v - VC[nc]); v2 = VC[nc] + sy * S; u2 = acomoda_u(u, v2, nc, sy)
    else:                                                    # transversales: no tienen cocheras; sólo troncos
        sx = signo(u - UC[nx]); u2 = UC[nx] + sx * S; v2 = v
        for k in range(0, 17):
            hit = next((v + s * k * 0.25 for s in (1, -1) if not tronco_cerca(u2, v + s * k * 0.25, 1.2)), None)
            if hit is not None: v2 = hit; break
    p[0], p[1] = ll(u2, v2); movidas += 1

# 3) luz nueva
nuevas = []
def pon(u, v, tipo, desc):
    if M.dentro(u, v, lim): nuevas.append((u, v, tipo, desc))
parques = [(f["properties"]["nombre"], caja(f)) for f in capa("parque")]
for p in LZ["p"]:                                            # los parques cambiaron de nombre con las calles: que el inventario diga el actual
    u, v = uv(p[0], p[1])
    if p[4].startswith("Parque "):
        nom = min(parques, key=lambda q: math.hypot((q[1][0] + q[1][1]) / 2 - u, (q[1][2] + q[1][3]) / 2 - v))[0]; resto = p[4].split(" · ", 1); p[4] = nom + (" · " + resto[1] if len(resto) > 1 else "")
ya = {p[4].split(" · ")[0] for p in LZ["p"]}
for nom, (a, b, c, e) in parques:
    cu, cv = (a + b) / 2, (c + e) / 2
    if nom not in ya:                                        # parque sin luz (el Quetzal): foco de piso a cada nogal y postes en la orilla cada 30 m, como los otros
        for t in T:
            if a + 0.5 < t[0][0] < b - 0.5 and c + 0.5 < t[0][1] < e - 0.5: pon(t[0][0], t[0][1], "nogal", nom)
        per = [(a + 1.5, c + 1.5), (b - 1.5, c + 1.5), (b - 1.5, e - 1.5), (a + 1.5, e - 1.5)]; L = M.largo_de(per); k = 5.0
        while k < L: (x, y), _ = M.punto_en(per, k); pon(x, y, "peatonal", f"{nom} · orilla"); k += 30.0
    for x in (a + 18, a + 36, cu - 16, cu + 16, b - 36, b - 18): pon(x, cv + 1.8, "peatonal", f"{nom} · andador central")       # los andadores en cruz
    for y in (c + 9, e - 9): pon(cu + 1.8, y, "peatonal", f"{nom} · andador transversal")
    for x, y in ((b - 28, c + 4), (b - 18, c + 12)): pon(x, y, "peatonal", f"{nom} · juegos")
    if "Quetzal" in nom:
        for x, y in ((a + 9, c + 5), (a + 27, c + 19.5), (a + 45, c + 5), (a + 16, e - 8), (a + 43, e - 9)): pon(x, y, "peatonal", f"{nom} · juegos bajo la malla")
for f in capa("estacionamiento"):                            # bahías de visitas de los parques: dos postes por bahía, en la orilla del parque
    p = f["properties"]
    if "lado" not in p: continue
    a, b, c, e = caja(f); y = e + 0.8 if p["lado"] == "sur" else c - 0.8
    for x in (a + 15, b - 15): pon(x, y, "estac", f"{p['nombre']} · bahía {p['lado']}")
# la entrada (metros desde el eje del acceso y el lindero)
A0, A1 = ACC.ANCHO; XP, MESA = M.PISTA["x_pierna"], M.PISTA["mesa"]
for p in LZ["p"]:                                            # los postes de la orilla oriente estaban sobre el paseo peatonal: a su franja, entre el carril y el paseo
    u, v = uv(p[0], p[1])
    if TIP[p[2]] == "acceso" and "orilla oriente" in p[4]: p[0], p[1] = ll(UA + 11.6, v)
    if TIP[p[2]] == "acceso" and "orilla poniente" in p[4]: p[0], p[1] = ll(UA + A0 - 0.7, v)
    if TIP[p[2]] == "letrero": p[0], p[1] = ll(UA + (30.0 if u > UA else -17.0), VL - 2.2); p[4] = "Acceso · nombre en el muro " + ("oriente" if u > UA else "poniente")
    if TIP[p[2]] == "peatonal" and "andador del súper" in p[4]:
        su = caja(sup); k = sum(1 for q in nuevas if "súper" in q[3]); pon(su[1] + 1.4, su[2] + 4 + k * 7, "peatonal", "Acceso · frente del súper"); p[4] = "__quitar__"
LZ["p"] = [p for p in LZ["p"] if p[4] != "__quitar__"]
pon(UA - 1.7, VL + 4.6, "letrero", "Acceso · nombre en el pórtico"); pon(UA + 13.5, VL + 58.5, "letrero", "Acceso · puerta peatonal")
for k in range(9): pon(UA + 15.3, VL + 5 + k * 9.0, "peatonal", "Acceso · paseo peatonal")
for x in (A0 - 1.0, 11.6): pon(UA + x, VL + MESA, "peatonal", "Acceso · mesa de cruce de la pista")
for x in (A0 - 0.8, -5.5, 3.6, 11.6): pon(UA + x, VL + 38, "peatonal", "Acceso · cruce al súper (refugio en las islas)")
# 4) la pista: balizas cada 20 m sobre el eje nuevo (cada 10 m en las piernas del acceso); las que había se quitan y se vuelven a contar
EJE = M.eje_pista(lim, UA, VL); Lp = M.largo_de(EJE)
LZ["p"] = [p for p in LZ["p"] if TIP[p[2]] != "baliza"]
d = 0.0
while d < Lp:
    (x, y), rumbo = M.punto_en(EJE, d); pierna = abs(x - UA) < XP + 1 and y < VL + MESA + 1 and y > VL + 4
    nx, ny = -math.sin(rumbo), math.cos(rumbo)                # a la izquierda del sentido: hacia adentro del terreno
    lado = -1 if not pierna else 1                            # en la banda van del lado de la barda; en las piernas, del lado del jardín
    bx, by = x + lado * nx * (M.PISTA["ancho"] / 2 + 0.3) * (1 if not pierna else -1), y + lado * ny * (M.PISTA["ancho"] / 2 + 0.3) * (1 if not pierna else -1)
    if not (abs(x - UA) < XP - 1 and abs(y - (VL + MESA)) < 1): nuevas.append((bx, by, "baliza", f"Pista · km {d / 1000:.2f}"))
    d += 10.0 if pierna else 20.0

# 4b) hidrantes y transformadores estaban sobre la banqueta libre: los hidrantes pasan a la franja de servicio y los transformadores a un nicho
#     en el jardín del frente del lote más cercano (servidumbre de 1.7 × 1.3 m), fuera del paso
SG = json.load(open(f"{OUT}/servicios.geojson")); lotes = [(f["properties"], caja(f)) for f in capa("lote")]; mov_h = mov_t = 0
for f in SG["features"]:
    c = f["properties"].get("capa")
    if c not in ("hidrante", "trafo"): continue
    u, v = uv(*f["geometry"]["coordinates"]); nc = calle_de(v); dv = abs(v - VC[nc]); sy = signo(v - VC[nc])
    if nc == "Nogal" or not (M.A2 < dv < M.ROW / 2 + 0.2): continue
    if c == "hidrante": f["geometry"]["coordinates"] = ll(acomoda_u(u, VC[nc] + sy * S, nc, sy), VC[nc] + sy * S); mov_h += 1
    else:
        cerca = [(abs((b[0] + b[1]) / 2 - u), b) for p, b in lotes if p["dir"].rsplit(" ", 1)[0] == nc and p["frente"] != "bulevar" and signo((b[2] + b[3]) / 2 - VC[nc]) == sy]
        if not cerca: continue
        b = min(cerca)[1]; f["geometry"]["coordinates"] = ll((b[0] + 3.2) if sy > 0 else (b[1] - 3.2), VC[nc] + sy * (M.ROW / 2 + 0.75)); mov_t += 1
json.dump(SG, open(f"{OUT}/servicios.geojson", "w"), separators=(",", ":"), ensure_ascii=False)

# claves nuevas, siguiendo la numeración de cada tipo
PREF = {"calle": "C", "bulevar": "B", "acceso": "A", "peatonal": "P", "baliza": "Z", "nogal": "N", "estac": "E", "cancha": "Q", "caseta": "K", "letrero": "L"}
ult = {t: max([int(p[3].split("-")[1]) for p in LZ["p"] if TIP[p[2]] == t] or [0]) for t in TIP}
ult["baliza"] = 0
antes = dict(LZ["resumen"]["cuenta"])
for u, v, t, desc in nuevas:
    ult[t] += 1; LZ["p"].append(ll(u, v) + [TIP.index(t), f"{PREF[t]}-{ult[t]:03d}", desc])

# 5) números de la luz
RL = LZ["resumen"]; tipos = RL["tipos"]; KWH, MANT = 5.0, 0.04; paisaje0 = RL["inversion_paisaje"]; cuota0 = RL["cuota_casa_mes"]
for t in tipos: tipos[t]["n"] = sum(1 for p in LZ["p"] if TIP[p[2]] == t)
inv = {t: x["n"] * x["costo"] for t, x in tipos.items()}; kwh = sum(x["n"] * x["watts"] * x["horas"] * 365 / 1000 for x in tipos.values())
RL.update(puntos=len(LZ["p"]), cuenta={t: x["n"] for t, x in tipos.items()}, inversion=sum(inv.values()), inversion_calles=inv["calle"], inversion_paisaje=sum(inv.values()) - inv["calle"], kwh_anual=round(kwh),
          energia_anual=round(kwh * KWH), mantenimiento_anual=round(MANT * sum(inv.values())), nogales_iluminados=tipos["nogal"]["n"], pista_m=round(Lp), km0_pista=ll(*EJE[0]))
RL["cuota_casa_mes"] = round((RL["energia_anual"] + RL["mantenimiento_anual"]) / R["lotes"] / 12, 1)
R["iluminacion"] = RL

# 6) nogales en el paso de la banqueta: ahí la banqueta sale al arroyo (oreja) y rodea el tronco
orejas = 0; frente_cochera = 0
for (u, v), a in T:
    for nombre, vc in VC.items():
        if nombre == "Nogal": continue
        dd = abs(v - vc)
        if M.V_LIBRE + 0.27 < dd < M.ROW / 2 - 0.27:
            orejas += 1
            if any(x0 - 0.4 < u < x1 + 0.4 for x0, x1 in COCH.get((nombre, signo(v - vc)), [])): frente_cochera += 1
            break
en_pista = sum(1 for (u, v), a in T if min(math.hypot(u - (p[0] + (q[0] - p[0]) * max(0, min(1, ((u - p[0]) * (q[0] - p[0]) + (v - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)))),
                                                             v - (p[1] + (q[1] - p[1]) * max(0, min(1, ((u - p[0]) * (q[0] - p[0]) + (v - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)))))
                                                  for p, q in zip(EJE, EJE[1:] + EJE[:1])) < M.PISTA["ancho"] / 2 + M.TRONCO)
d_costo = RL["inversion_paisaje"] - paisaje0 + 12000.0 * quita_sup
R.update(costo=round(R["costo"] + d_costo), reubicar=R["reubicar"] + quita_sup, reubicar_comunal=R.get("reubicar_comunal", 0) + quita_sup, pista_km=round(Lp / 1000, 1),
         cuota_casa_mes=round(R["cuota_casa_mes"] + RL["cuota_casa_mes"] - cuota0))
R["margen"] = R["venta"] - R["costo"]; R["roi"] = round(100 * R["margen"] / R["costo"], 1)
R["paseo"] = dict(seccion=dict(row=M.ROW, arroyo=M.ARROYO, guarnicion=M.GUARN, franja=M.FRANJA, libre=round(M.LIBRE, 2), banqueta=round(M.ROW / 2 - M.A2, 2)), pista_m=round(Lp), pista_cruces=2,
                  luminarias_movidas=movidas, luminarias_nuevas={t: tipos[t]["n"] - antes.get(t, 0) for t in tipos if tipos[t]["n"] != antes.get(t, 0)}, luz_costo_mas=round(RL["inversion_paisaje"] - paisaje0),
                  hidrantes_movidos=mov_h, transformadores_a_nicho=mov_t, orejas=orejas, nogales_frente_cochera=frente_cochera, nogales_en_pista=en_pista, super_movido=bool(fuera), super_nogales=quita_sup)
json.dump(FC, open(f"{OUT}/confort.geojson", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(LZ, open(f"{OUT}/luces.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(ARB, open(f"{OUT}/arboles_confort.json", "w"), separators=(",", ":"))
print("n6_paseo:", json.dumps(R["paseo"], ensure_ascii=False))
print("  luz:", RL["puntos"], "puntos ·", RL["cuenta"], "· inversión", round(RL["inversion"] / 1e6, 2), "M · cuota", RL["cuota_casa_mes"])
