"""N6 · tercer parque (Parque Quetzal) y bahías de estacionamiento de visitas. Ajuste sobre el diseño ya calculado.

El diseño original (n6_confort.py) dejó dos parques, los dos en la mitad poniente: la mitad oriente quedaba hasta a 650 m de un área verde.
Este paso convierte en parque la manzana entre Olmo y Pino, de Perico a Quetzal (24 lotes), marca como «frente a parque» los lotes que lo
rodean, deja en su sitio los nogales que esos lotes obligaban a reubicar y agrega bahías de visitas en batería en los dos costados largos
de cada parque. Actualiza el resumen (lotes, venta, costo, áreas, reubicación) con las mismas fórmulas de n6_confort.py.

Se corre después de la cadena pesada (n6_servicios.py) y antes de sitio.py; es idempotente (si ya se aplicó, no hace nada):
    python3 scripts/n6_parque3.py [../public/datos]
Para deshacerlo hay que volver a correr la cadena pesada. MANZANA y BAHIA son los parámetros."""
import os, sys, json, math, statistics

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "datos")
MANZANA = dict(sur="Olmo", norte="Pino", cuadra=7, nombre="Parque Quetzal")     # lotes impares de la calle sur y pares de la calle norte
BAHIA = dict(largo=60.0, fondo=5.0, cajon=2.5)                                    # bahía en batería, centrada en cada costado largo de cada parque
COSTO_PARQUE, PREMIO_PARQUE, PREMIO_BULEVAR, BLANDOS, REUBICA = 2.5e6, 1.08, 1.05, 0.12, 12000.0

FC = json.load(open(f"{OUT}/confort.geojson")); R = FC["resumen"]; feats = FC["features"]
if R.get("parque3"):
    print("n6_parque3: ya aplicado (", R["parque3"]["nombre"], ")"); sys.exit(0)
SV = json.load(open(f"{OUT}/servicios.json")); ARB = json.load(open(f"{OUT}/arboles_confort.json")); ETA = json.load(open(f"{OUT}/etapas.json"))
LIM = next(f for f in feats if f["properties"]["capa"] == "limite"); cs = LIM["geometry"]["coordinates"][0]
lon0 = sum(c[0] for c in cs) / len(cs); lat0 = sum(c[1] for c in cs) / len(cs); t = math.radians(SV["geo"]["th"]); kx = math.cos(math.radians(lat0)) * 111320.0; ky = 110574.0
def uv(lon, lat):
    x = (lon - lon0) * kx; y = (lat - lat0) * ky; return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
def ll(u, v):
    x = u * math.cos(t) - v * math.sin(t); y = u * math.sin(t) + v * math.cos(t); return [round(lon0 + x / kx, 7), round(lat0 + y / ky, 7)]
def caja(f):
    p = [uv(*c) for c in f["geometry"]["coordinates"][0]]; return min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
def rect(u0, u1, v0, v1): return {"type": "Polygon", "coordinates": [[ll(u0, v0), ll(u1, v0), ll(u1, v1), ll(u0, v1), ll(u0, v0)]]}
def dist(a, b): return math.hypot(max(0.0, a[0] - b[1], b[0] - a[1]), max(0.0, a[2] - b[3], b[2] - a[3]))      # entre dos cajas (u0, u1, v0, v1)
def precio(p): return 3400 - 2 * (p["m2"] - 300)
def factor(p): return PREMIO_PARQUE if p["premio"] == "parque" else PREMIO_BULEVAR if p["premio"] == "bulevar" else 1.0

# 1) los lotes de la manzana
def es(p):
    calle, num = p["dir"].rsplit(" ", 1); num = int(num)
    return num // 100 == MANZANA["cuadra"] and ((calle == MANZANA["sur"] and num % 2 == 1) or (calle == MANZANA["norte"] and num % 2 == 0))
quita = [f for f in feats if f["properties"]["capa"] == "lote" and es(f["properties"])]
assert 18 <= len(quita) <= 30, len(quita)
cj = [caja(f) for f in quita]; PQ = (min(c[0] for c in cj), max(c[1] for c in cj), min(c[2] for c in cj), max(c[3] for c in cj)); area = (PQ[1] - PQ[0]) * (PQ[3] - PQ[2])
venta_quita = sum(f["properties"]["m2"] * precio(f["properties"]) * factor(f["properties"]) for f in quita); m2_quita = sum(f["properties"]["m2"] for f in quita)
ids = {f["properties"]["n"] for f in quita}
feats[:] = [f for f in feats if f not in quita]
# 2) nogales: los que estaban marcados para reubicar dentro de la manzana se quedan
dentro = [a for a in ARB if PQ[0] <= uv(a[0], a[1])[0] <= PQ[1] and PQ[2] <= uv(a[0], a[1])[1] <= PQ[3]]
regresan = sum(1 for a in dentro if a[2])
for a in dentro: a[2] = 0
feats.append({"type": "Feature", "properties": {"capa": "parque", "nombre": MANZANA["nombre"], "arboles": len(dentro)}, "geometry": rect(*PQ)})
# 3) premio de frente a parque para los lotes que lo rodean
sube = 0.0; nuevos = 0
for f in feats:
    p = f["properties"]
    if p["capa"] == "lote" and p["premio"] != "parque" and dist(caja(f), PQ) <= 16.0:
        sube += p["m2"] * precio(p) * (PREMIO_PARQUE - factor(p)); p["premio"] = "parque"; nuevos += 1
# 4) bahías de visitas en los parques y cajones de los estacionamientos que ya había
cajones = []
for f in [f for f in feats if f["properties"]["capa"] == "estacionamiento"]:
    u0, u1, v0, v1 = caja(f); n = int((u1 - u0) / BAHIA["cajon"]) * (2 if (v1 - v0) > 15 else 1); f["properties"]["cajones"] = n
    cajones.append((("Acceso, antes de las plumas (visitas y súper)" if f["properties"]["nombre"] == "Visitas" else ["Club social (salón y gimnasio)", "Club deportivo (canchas)"][min(1, sum(1 for c in cajones if c[0].startswith("Club")))]), n))
for f in [f for f in feats if f["properties"]["capa"] == "parque"]:
    u0, u1, v0, v1 = caja(f); cu = (u0 + u1) / 2; n = int(BAHIA["largo"] / BAHIA["cajon"])
    for va, vb, lado in ((v0, v0 + BAHIA["fondo"], "sur"), (v1 - BAHIA["fondo"], v1, "norte")):
        feats.append({"type": "Feature", "properties": {"capa": "estacionamiento", "nombre": f"Visitas · {f['properties']['nombre']}", "cajones": n, "lado": lado}, "geometry": rect(cu - BAHIA["largo"] / 2, cu + BAHIA["largo"] / 2, va, vb)})
    cajones.append((f["properties"]["nombre"] + " (dos bahías en batería)", 2 * n))
# 5) resumen
lotes = [f["properties"] for f in feats if f["properties"]["capa"] == "lote"]; area_total = R["vendible_m2"] / (R["pct_vendible"] / 100.0)
d_venta = -venta_quita + sube; d_costo = BLANDOS * d_venta + COSTO_PARQUE - REUBICA * regresan
am = {("3 parques" if k == "2 parques" else k): (v + COSTO_PARQUE if k == "2 parques" else v) for k, v in R["amenidades_detalle"].items()}
verdes = [caja(f) for f in feats if f["properties"]["capa"] in ("parque", "comunal")]
dv = [min(dist(caja(f), g) for g in verdes) for f in feats if f["properties"]["capa"] == "lote"]
R.update(lotes=len(lotes), vendible_m2=R["vendible_m2"] - m2_quita, pct_vendible=round(100 * (R["vendible_m2"] - m2_quita) / area_total, 1), lote_mediana=round(statistics.median(p["m2"] for p in lotes)),
         lotes_premio_parque=sum(1 for p in lotes if p["premio"] == "parque"), lotes_bulevar=sum(1 for p in lotes if p["premio"] == "bulevar"), verde_pct=round(R["verde_pct"] + 100 * area / area_total, 1),
         reubicar=R["reubicar"] - regresan, reubicar_casas=R["reubicar_casas"] - regresan, arboles_parques=R["arboles_parques"] + len(dentro),
         venta=round(R["venta"] + d_venta), costo=round(R["costo"] + d_costo), amenidades=round(sum(am.values())), amenidades_detalle=am, parque_m2=round(R["parque_m2"] + area),
         dist_verde_max_m=round(max(dv)), dist_verde_media_m=round(sum(dv) / len(dv)))
R["margen"] = R["venta"] - R["costo"]; R["roi"] = round(100 * R["margen"] / R["costo"], 1)
R["servicios"]["poblacion"] = round(len(lotes) * SV["HAB"])
R["visitas"] = dict(cajones=sum(n for _, n in cajones), detalle=cajones, calle=len(lotes) // 2)
R["parque3"] = dict(nombre=MANZANA["nombre"], lotes=len(quita), m2=round(area), venta_menos=round(venta_quita), premio_mas=round(sube), lotes_premio=nuevos, nogales=len(dentro), nogales_que_se_quedan=regresan)
# 6) lo que depende del número de casas fuera del diseño
SV["N"] = len(lotes); SV["POB"] = float(len(lotes) * SV["HAB"])
for n in ids: ETA.pop(str(n), None)
json.dump(FC, open(f"{OUT}/confort.geojson", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(SV, open(f"{OUT}/servicios.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump(ARB, open(f"{OUT}/arboles_confort.json", "w"), separators=(",", ":"))
json.dump(ETA, open(f"{OUT}/etapas.json", "w"), separators=(",", ":"))
print(f"n6_parque3: {MANZANA['nombre']} · {len(quita)} lotes → {round(area)} m² de parque · venta −{venta_quita/1e6:.1f} M, premio +{sube/1e6:.1f} M ({nuevos} lotes) · {len(dentro)} nogales, {regresan} ya no se reubican")
print("  lotes", R["lotes"], "· venta", round(R["venta"] / 1e6, 1), "M · más lejos de un área verde:", R["dist_verde_max_m"], "m (media", R["dist_verde_media_m"], "m) · cajones de visitas", R["visitas"]["cajones"])
