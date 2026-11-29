"""N6 · refuerzo del alumbrado de calle: ningún tramo con más de 31 m sin arbotante. Ajuste sobre luces.json, después de n6_paseo.py.

El cálculo original (n6_luz.py) pone un arbotante cada 25.4 m a tresbolillo, pero quita los que quedan a menos de 12 m de una esquina y no
alumbra las transversales donde cruzan el bulevar; al pasarlos a la franja de servicio (n6_paseo.py) algunos se corren para librar cocheras.
Quedaban tramos de 35 a 59 m a oscuras. Este paso mide los huecos sobre cada calle (contando los arbotantes de las esquinas y los postes del
acceso) y reparte en cada hueco los que hagan falta, alternando acera, en la franja de servicio, fuera de cocheras y lejos de troncos.
Idempotente:  python3 scripts/n6_luz2.py [../public/datos]"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n6_marco as M, n6_urbano as U
OUT = sys.argv[1] if len(sys.argv) > 1 else M.DAT
HUECO, PASO = 31.0, 27.0
FC, SV, uv, ll = M.marco(OUT); R = FC["resumen"]; feats = FC["features"]
if "luminarias_refuerzo" in R.get("paseo", {}):
    print("n6_luz2: ya aplicado"); sys.exit(0)
assert R.get("paseo"), "primero n6_paseo.py"
LZ = json.load(open(f"{OUT}/luces.json")); SG = json.load(open(f"{OUT}/servicios.geojson")); ARB = json.load(open(f"{OUT}/arboles_confort.json")); TIP = LZ["tipos"]
VC, UC, UA, VL = M.ejes(FC, uv); lim = [uv(*c) for c in next(f for f in feats if f["properties"]["capa"] == "limite")["geometry"]["coordinates"][0]]
T = U.Trazo(None, feats, SG["features"], uv, VC, UC, UA, VL, lim, []); S = M.V_FRANJA; H2 = M.ROW / 2
TR = [uv(a[0], a[1]) for a in ARB if not a[2]]
def tronco(u, v, r=1.2): return any(abs(t[0] - u) < r and abs(t[1] - v) < r for t in TR)
L = [uv(p[0], p[1]) for p in LZ["p"] if TIP[p[2]] in ("calle", "bulevar", "acceso")]; nuevas = []
def huecos(pos, a, b):
    q = [a - 12] + sorted(x for x in pos if a - 1 <= x <= b + 1) + [b + 12]; o = []
    for i in range(len(q) - 1):
        g = q[i + 1] - q[i]
        if g > HUECO:
            k = math.ceil(g / PASO) - 1; o += [q[i] + g * (j + 1) / (k + 1) for j in range(k)]
    return o
n_alt = 0
for nl, tr in T.largas.items():
    vc = VC[nl]
    for a, b in tr:
        for x in huecos([p[0] for p in L if abs(p[1] - vc) < 8.5], a, b):
            if not (a + 2 < x < b - 2): continue
            for uc in UC.values():                                   # fuera de la esquina: ahí van las rampas y los macetones
                if abs(x - uc) < H2 + 1.6: x = uc + (H2 + 1.6) * (1 if x >= uc else -1)
            n_alt += 1; s = 1 if n_alt % 2 else -1; oc = T.COCH.get((nl, s), [])
            xs = next((x + d * sg for d in [k * 0.25 for k in range(0, 29)] for sg in (1, -1) if not any(c0 - 0.6 < x + d * sg < c1 + 0.6 for c0, c1 in oc) and not tronco(x + d * sg, vc + s * S)), x)
            nuevas.append((xs, vc + s * S, f"{nl} · acera {'norte' if s > 0 else 'sur'} · refuerzo de tramo")); L.append((xs, vc + s * S))
for nx, tr in T.cruces.items():
    uc = UC[nx]
    for a, b in tr:
        if nx == "Garza": a = max(a, T.acc_norte)
        for y in huecos([p[1] for p in L if abs(p[0] - uc) < 8.5], a, b):
            if not (a + 2 < y < b - 2) or (T.bul and T.bul[2] - 1 < y < T.bul[3] + 1): continue      # dentro del bulevar alumbran sus arbotantes dobles
            if any(abs(y - vc) < H2 + 1.6 for n, vc in VC.items() if n != "Nogal"): continue
            n_alt += 1; s = 1 if n_alt % 2 else -1
            ys = next((y + d * sg for d in [k * 0.25 for k in range(0, 17)] for sg in (1, -1) if not tronco(uc + s * S, y + d * sg)), y)
            nuevas.append((uc + s * S, ys, f"{nx} · acera {'oriente' if s > 0 else 'poniente'} · refuerzo de tramo")); L.append((uc + s * S, ys))
ult = max(int(p[3].split("-")[1]) for p in LZ["p"] if TIP[p[2]] == "calle")
for u, v, desc in nuevas:
    ult += 1; LZ["p"].append(ll(u, v) + [TIP.index("calle"), f"C-{ult:03d}", desc])
# números
RL = LZ["resumen"]; tipos = RL["tipos"]; KWH, MANT = 5.0, 0.04; inv0, cuota0 = RL["inversion"], RL["cuota_casa_mes"]
for t in tipos: tipos[t]["n"] = sum(1 for p in LZ["p"] if TIP[p[2]] == t)
inv = {t: x["n"] * x["costo"] for t, x in tipos.items()}; kwh = sum(x["n"] * x["watts"] * x["horas"] * 365 / 1000 for x in tipos.values())
RL.update(puntos=len(LZ["p"]), cuenta={t: x["n"] for t, x in tipos.items()}, inversion=sum(inv.values()), inversion_calles=inv["calle"], inversion_paisaje=sum(inv.values()) - inv["calle"], kwh_anual=round(kwh),
          energia_anual=round(kwh * KWH), mantenimiento_anual=round(MANT * sum(inv.values())))
RL["cuota_casa_mes"] = round((RL["energia_anual"] + RL["mantenimiento_anual"]) / R["lotes"] / 12, 1)
R["iluminacion"] = RL; R["paseo"]["luminarias_refuerzo"] = len(nuevas); R["paseo"]["hueco_max_m"] = HUECO; R["paseo"]["luz_calle_costo_mas"] = RL["inversion"] - inv0
R.update(costo=round(R["costo"] + RL["inversion"] - inv0), cuota_casa_mes=round(R["cuota_casa_mes"] + RL["cuota_casa_mes"] - cuota0)); R["margen"] = R["venta"] - R["costo"]; R["roi"] = round(100 * R["margen"] / R["costo"], 1)
json.dump(FC, open(f"{OUT}/confort.geojson", "w"), separators=(",", ":"), ensure_ascii=False); json.dump(LZ, open(f"{OUT}/luces.json", "w"), separators=(",", ":"), ensure_ascii=False)
print(f"n6_luz2: {len(nuevas)} arbotantes de refuerzo · {RL['puntos']} puntos · inversión {RL['inversion'] / 1e6:.2f} M (+{(RL['inversion'] - inv0) / 1e6:.2f}) · cuota {RL['cuota_casa_mes']}")
