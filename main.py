"""
main.py
Busca la mejor ruta entre dos estaciones leyendo una KB en kb.txt
Uso: python main.py ORIGEN DESTINO
Ejemplo: python main.py PortalNorte Jimenez
"""

import sys
import math
import heapq

KB_FILE = "kb.txt"

def leer_kb(path):
    edges = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # esperamos formato: edge(PortalNorte,Calle100,25,10.5)
            if line.startswith("edge(") and line.endswith(")"):
                inside = line[len("edge("):-1]
                parts = [p.strip() for p in inside.split(",")]
                if len(parts) >= 4:
                    origen, destino = parts[0], parts[1]
                    try:
                        tiempo = float(parts[2])
                        kms = float(parts[3])
                    except:
                        continue
                    edges.append((origen, destino, tiempo, kms))
    return edges

def construir_grafo(edges):
    graph = {}
    coords = {}  # agregar heurística basada en coordenadas
    for u,v,t,k in edges:
        graph.setdefault(u, []).append((v, t, k))
    return graph

# Heurística simple: si no hay coordenadas, usamos 0 (A* -> Dijkstra)
def heuristica(node, goal):
    return 0.0

def a_star(graph, start, goal, cost_fn="tiempo"):
    # cost_fn: "tiempo" o "kms"
    pq = []
    heapq.heappush(pq, (0 + heuristica(start, goal), 0, start, [start]))  # (f, g, node, path)
    visited_cost = {start: 0}
    while pq:
        f, g, node, path = heapq.heappop(pq)
        if node == goal:
            return {"path": path, "cost": g}
        for (neighbor, tiempo, kms) in graph.get(node, []):
            edge_cost = tiempo if cost_fn == "tiempo" else kms
            new_g = g + edge_cost
            if neighbor not in visited_cost or new_g < visited_cost[neighbor]:
                visited_cost[neighbor] = new_g
                new_f = new_g + heuristica(neighbor, goal)
                heapq.heappush(pq, (new_f, new_g, neighbor, path + [neighbor]))
    return None

def imprimir_resultado(res, metric):
    if not res:
        print("No se encontró ruta.")
        return
    print("Ruta encontrada:")
    print(" -> ".join(res["path"]))
    print(f"Costo total ({metric}): {res['cost']}")

def main():
    if len(sys.argv) < 3:
        print("Uso: python main.py ORIGEN DESTINO [metric]\nmetric: tiempo (default) o kms")
        return
    origen = sys.argv[1]
    destino = sys.argv[2]
    metric = sys.argv[3] if len(sys.argv) >= 4 else "tiempo"

    edges = leer_kb(KB_FILE)
    graph = construir_grafo(edges)
    print("Nodos cargados:", ", ".join(sorted(graph.keys())))
    res = a_star(graph, origen, destino, cost_fn=metric)
    imprimir_resultado(res, metric)

if __name__ == "__main__":
    main()
