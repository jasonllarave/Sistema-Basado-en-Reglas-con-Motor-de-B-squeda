import json
from collections import defaultdict
from heapq import heappop, heappush
import os

with open(r"D:\proyecto sistema basado en reglas\rutas\BaseConocimiento.json", "r", encoding="utf-8") as f:
    BaseConocimiento = json.load(f)


#4 Filtro Conexiones abiertas segun reglas

conexiones_abiertas = []

for conexion in BaseConocimiento["conexiones"]:
    cerrar = False
    for regla in BaseConocimiento["reglas"]:
        if regla["type"] == "cerrar_conexion":
            if conexion["from"] == regla["desde"] and conexion["to"] == regla["hasta"]:
                if not regla["activo"]:
                    cerrar = True
    if conexion["open"] and not cerrar:
        conexiones_abiertas.append(conexion)



 #5 Construyo grafo bidireccional

def build_graph(conexiones):
    grafo = defaultdict(list)
    for c in conexiones:
        grafo[c ["from"]].append((c["to"], c["time"], c["line"]))
        grafo[c["to"]].append((c["from"], c["time"], c["line"]))  #hacerlo bidireccional (cada estacion apunta a sus vecinos con desgtino, tiempo, linea)
    return grafo

grafo = build_graph(conexiones_abiertas)


#6 defino heuristica (temporal simple)

def heuristic(u,y):
#usaria Coordenadas para distancia estimada
    #=>igual que dijkstra por ahora uso 0 para que funcione como dijkstra
    return 0 


#7 implemento funcion A* con reglas de panalizacion
def astar_reglas(inicio, fin):
    heap = []
    heappush(heap, (0 + heuristic(inicio, fin), 0, inicio, [inicio], None))

    visitado_mejor = {}

    while heap:
        f, g, nodo, ruta, linea_actual = heappop(heap)
        if nodo == fin:
            return ruta, g
        if nodo in visitado_mejor and g >= visitado_mejor[nodo]:
            continue
        visitado_mejor[nodo] = g

        for vecino, tiempo, linea in grafo.get(nodo, []):
            tiempo_nuevo = g + tiempo
            
            if linea_actual and linea_actual != linea:
                for regla in BaseConocimiento["reglas"]:
                    if regla["type"] == "penalizacion_transferencia":
                        tiempo_nuevo += regla["penalizacion"]

            nueva_ruta = ruta + [vecino]
            heappush(heap, (tiempo_nuevo + heuristic(vecino, fin), tiempo_nuevo, vecino, nueva_ruta, linea))

    return None

# Probar la búsqueda
ruta, tiempo = astar_reglas("A", "D")
print("Ruta:", ruta)
print("Tiempo total:", tiempo)




