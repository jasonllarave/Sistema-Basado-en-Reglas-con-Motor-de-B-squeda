import json
from collections import defaultdict
from heapq import heappop, heappush

# 1️ Cargar base de conocimiento
with open(r"D:\proyecto sistema basado en reglas\rutas\BaseConocimiento.json", "r", encoding="utf-8") as f:
    BaseConocimiento = json.load(f)

# 2️ Preparar conexiones abiertas
conexiones_abiertas = defaultdict(list)
for conexion in BaseConocimiento["conexiones"]:
    cerrar = False
    for regla in BaseConocimiento["reglas"]:
        if regla["type"] == "close_connection":
            if conexion["from"] == regla["from"] and conexion["to"] == regla["to"]:
                if not regla["active"]:
                    cerrar = True
    if conexion["open"] and not cerrar:
        conexiones_abiertas[conexion["from"]].append(conexion)

# 3️ Función de búsqueda
def mejor_ruta(inicio, fin):
    heap = []
    heappush(heap, (0, inicio, [inicio], None))

    while heap:
        tiempo_total, estacion, ruta, linea_actual = heappop(heap)

        if estacion == fin:
            return ruta, tiempo_total
        
        for conexion in conexiones_abiertas.get(estacion, []):
            siguiente = conexion["to"]
            tiempo = conexion["time"]
            nueva_ruta = ruta + [siguiente]

            nueva_linea = conexion["line"]
            if linea_actual and nueva_linea != linea_actual:
                for regla in BaseConocimiento["reglas"]:
                    if regla["type"] == "transfer_penalty":
                        tiempo += regla["penalty"]

            heappush(heap, (tiempo_total + tiempo, siguiente, nueva_ruta, nueva_linea))

# Probar la búsqueda
ruta, tiempo = mejor_ruta("A", "D")
print("Ruta:", ruta)
print("Tiempo total:", tiempo)
