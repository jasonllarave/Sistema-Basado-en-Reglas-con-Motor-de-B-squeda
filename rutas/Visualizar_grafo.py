import json
import networkx as nx
import matplotlib.pyplot as plt
from heapq import heappop, heappush
from collections import defaultdict

# === 1. Cargo Base de Conocimiento ===
with open(r"D:\proyecto sistema basado en reglas\rutas\BaseConocimiento.json", "r", encoding="utf-8") as f:
    BaseConocimiento = json.load(f)

# === 2. Filtro conexiones abiertas ===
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

# === 3. Construyo grafo bidireccional ===
def build_graph(conexiones):
    grafo = defaultdict(list)
    for c in conexiones:
        grafo[c["from"]].append((c["to"], c["time"], c["line"]))
        grafo[c["to"]].append((c["from"], c["time"], c["line"]))  
    return grafo

grafo = build_graph(conexiones_abiertas)

# === 4. Heurística ===
def heuristic(u, v):
    return 0  # igual a Dijkstra por ahora

# === 5. Algoritmo A* con penalización ===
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

    return None, None

# === 6. Probar búsqueda ===
inicio, fin = "A", "D"
ruta, tiempo = astar_reglas(inicio, fin)
print("Ruta encontrada:", ruta)
print("Tiempo total:", tiempo)

# === 7. Visualización con networkx ===
G = nx.Graph()
for c in conexiones_abiertas:
    G.add_edge(c["from"], c["to"], weight=c["time"], line=c["line"])

pos = nx.spring_layout(G, seed=42)

plt.figure(figsize=(8,6))

# Dibujar grafo base
nx.draw(G, pos, with_labels=True, node_size=800, node_color="lightblue", font_size=10, font_weight="bold")
labels = nx.get_edge_attributes(G, "weight")
nx.draw_networkx_edge_labels(G, pos, edge_labels=labels)

# Si hay ruta -> resaltar en rojo
if ruta:
    edges_ruta = list(zip(ruta, ruta[1:]))  # pares de nodos consecutivos
    nx.draw_networkx_edges(G, pos, edgelist=edges_ruta, edge_color="red", width=2.5)

plt.title(f"Ruta {inicio} → {fin} (tiempo: {tiempo})")
plt.show()

