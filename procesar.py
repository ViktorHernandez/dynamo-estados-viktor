import boto3
import json
import os
import datetime

TABLA   = "EstadosMX"
REGION  = "us-east-1"
VERSION = os.environ.get("VERSION", "v1.0")

timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

print(f"Conectando a DynamoDB tabla '{TABLA}' en {REGION}...")
dynamo = boto3.resource("dynamodb", region_name=REGION)
tabla  = dynamo.Table(TABLA)

resp  = tabla.scan()
items = resp["Items"]
while "LastEvaluatedKey" in resp:
    resp  = tabla.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
    items += resp["Items"]

estados = sorted([{
    "Estado":            e["Estado"],
    "Temperatura":       float(e["Temperatura"]),
    "Humedad":           float(e["Humedad"]),
    "Costo_Alojamiento": float(e["Costo_Alojamiento"]),
    "Costo_Transporte":  float(e["Costo_Transporte"]),
    "Costo_Total":       float(e["Costo_Total"]),
    "Dias_Promedio":     float(e["Dias_Promedio"]),
    "Tiempo_Traslado":   float(e["Tiempo_Traslado"])
} for e in items], key=lambda x: x["Estado"])

calientes  = [e for e in estados if e["Temperatura"] >= 28]
humidos    = [e for e in estados if e["Humedad"] >= 70]
economicos = sorted(estados, key=lambda x: x["Costo_Total"])[:5]
caros      = sorted(estados, key=lambda x: x["Costo_Total"], reverse=True)[:5]
cercanos   = [e for e in estados if e["Tiempo_Traslado"] <= 5]
avg_temp   = sum(e["Temperatura"] for e in estados) / len(estados)
avg_costo  = sum(e["Costo_Total"]  for e in estados) / len(estados)
max_temp   = max(estados, key=lambda x: x["Temperatura"])
min_costo  = min(estados, key=lambda x: x["Costo_Total"])

lines = [
    "=" * 60,
    "  REPORTE DE ESTADOS DE MEXICO — FUENTE: DynamoDB EstadosMX",
    f"  Generado : {timestamp}  |  Version: {VERSION}",
    "=" * 60,
    f"\nTotal estados leidos    : {len(estados)}",
    f"Temperatura promedio    : {avg_temp:.1f} grados C",
    f"Costo promedio          : ${avg_costo:,.0f} MXN",
    f"Estado mas calido       : {max_temp['Estado']} ({max_temp['Temperatura']} grados)",
    f"Estado mas economico    : {min_costo['Estado']} (${min_costo['Costo_Total']:,.0f} MXN)",
    f"\n--- ESTADOS CALIDOS (>= 28 grados) ---",
]
for e in sorted(calientes, key=lambda x: x["Temperatura"], reverse=True):
    lines.append(f"  {e['Estado']:<25} {e['Temperatura']} grados")

lines.append(f"\n--- ALTA HUMEDAD (>= 70%) ---")
for e in sorted(humidos, key=lambda x: x["Humedad"], reverse=True):
    lines.append(f"  {e['Estado']:<25} {e['Humedad']}%")

lines.append(f"\n--- TOP 5 MAS ECONOMICOS ---")
for i, e in enumerate(economicos, 1):
    lines.append(f"  {i}. {e['Estado']:<23} ${e['Costo_Total']:,.0f} MXN")

lines.append(f"\n--- TOP 5 MAS CAROS ---")
for i, e in enumerate(caros, 1):
    lines.append(f"  {i}. {e['Estado']:<23} ${e['Costo_Total']:,.0f} MXN")

lines.append(f"\n--- CERCANOS A CDMX (<= 5 horas) ---")
for e in sorted(cercanos, key=lambda x: x["Tiempo_Traslado"]):
    lines.append(f"  {e['Estado']:<25} {e['Tiempo_Traslado']} horas")

lines.append(f"\n--- DETALLE COMPLETO ---")
lines.append(f"  {'Estado':<25}{'Temp':>5}{'Hum':>5}{'Aloj':>7}{'Trans':>7}{'Total':>8}{'Dias':>5}{'Hrs':>5}")
lines.append(f"  {'-'*25}{'-'*5}{'-'*5}{'-'*7}{'-'*7}{'-'*8}{'-'*5}{'-'*5}")
for e in estados:
    lines.append(f"  {e['Estado']:<25}{e['Temperatura']:>5.0f}{e['Humedad']:>5.0f}"
                 f"{e['Costo_Alojamiento']:>7.0f}{e['Costo_Transporte']:>7.0f}"
                 f"{e['Costo_Total']:>8.0f}{e['Dias_Promedio']:>5.0f}{e['Tiempo_Traslado']:>5.0f}")
lines.append("\n" + "=" * 60)

resultado_txt = "\n".join(lines)
with open("resultado.txt", "w", encoding="utf-8") as f:
    f.write(resultado_txt)
print(resultado_txt)

resultado_json = {
    "timestamp": timestamp, "version": VERSION,
    "fuente": f"DynamoDB tabla {TABLA} region {REGION}",
    "total": len(estados),
    "avg_temp": round(avg_temp, 1),
    "avg_costo": round(avg_costo),
    "estado_mas_calido": max_temp["Estado"],
    "estado_mas_economico": min_costo["Estado"],
    "calientes":  [{"estado": e["Estado"], "temperatura": e["Temperatura"]} for e in sorted(calientes,  key=lambda x: x["Temperatura"], reverse=True)],
    "humidos":    [{"estado": e["Estado"], "humedad":     e["Humedad"]}     for e in sorted(humidos,    key=lambda x: x["Humedad"],     reverse=True)],
    "economicos": [{"estado": e["Estado"], "costo_total": e["Costo_Total"]} for e in economicos],
    "caros":      [{"estado": e["Estado"], "costo_total": e["Costo_Total"]} for e in caros],
    "cercanos":   [{"estado": e["Estado"], "horas":       e["Tiempo_Traslado"]} for e in sorted(cercanos, key=lambda x: x["Tiempo_Traslado"])],
    "todos": estados
}
with open("resultado.json", "w", encoding="utf-8") as f:
    json.dump(resultado_json, f, ensure_ascii=False, indent=2)

build_id = os.environ.get("CODEBUILD_BUILD_ID", "local")
commit   = os.environ.get("CODEBUILD_RESOLVED_SOURCE_VERSION", "local")[:8]
log = f"""
========================================
BACKUP LOG - {timestamp}
========================================
Version        : {VERSION}
Fuente         : DynamoDB tabla '{TABLA}'
Build ID       : {build_id}
Commit         : {commit}
Estados leidos : {len(estados)}
Calidos        : {len(calientes)} estados >= 28 grados
Humidos        : {len(humidos)} estados >= 70% humedad
Cercanos CDMX  : {len(cercanos)} estados <= 5 horas
Estado calido  : {max_temp['Estado']} ({max_temp['Temperatura']} grados)
Mas economico  : {min_costo['Estado']} (${min_costo['Costo_Total']:,.0f} MXN)
----------------------------------------
"""
with open("backup.log", "a", encoding="utf-8") as f:
    f.write(log)

print(f"\nArchivos generados: resultado.txt  resultado.json  backup.log")
