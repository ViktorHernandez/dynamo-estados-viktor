import csv
import json

DATA_FILE   = "Estados.txt"
OUTPUT_FILE = "estados_dynamo.json"

with open(DATA_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    estados = list(reader)

items = []
for e in estados:
    costo_total = int(e["Costo_Alojamiento"]) + int(e["Costo_Transporte"])
    item = {
        "PutRequest": {
            "Item": {
                "Estado":            {"S": e["Estado"]},
                "Temperatura":       {"N": e["Temperatura"]},
                "Humedad":           {"N": e["Humedad"]},
                "Costo_Alojamiento": {"N": e["Costo_Alojamiento"]},
                "Costo_Transporte":  {"N": e["Costo_Transporte"]},
                "Costo_Total":       {"N": str(costo_total)},
                "Dias_Promedio":     {"N": e["Dias_Promedio"]},
                "Tiempo_Traslado":   {"N": e["Tiempo_Traslado"]}
            }
        }
    }
    items.append(item)

dynamo_json = {"EstadosMX": items}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(dynamo_json, f, ensure_ascii=False, indent=2)

print(f"Archivo generado : {OUTPUT_FILE}")
print(f"Estados convertidos: {len(items)}")
print(f"\nEjemplo primer registro:")
print(json.dumps(items[0], ensure_ascii=False, indent=2))
