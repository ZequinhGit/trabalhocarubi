import sys
import math
import heapq

# Otimização: Aumentar o limite de recursão não é necessário aqui, 
# mas usamos sys.stdin.read para I/O rápido.

def dijkstra(n, adj, src):
    """
    Executa Dijkstra a partir de um nó 'src' para encontrar distâncias para todos os outros.
    Retorna uma lista de distâncias.
    """
    dist = [float('inf')] * n
    dist[src] = 0.0
    pq = [(0.0, src)]
    
    while pq:
        d, u = heapq.heappop(pq)
        
        if d > dist[u]:
            continue
        
        for v, w in adj[u]:
            nd = d + w
            # Pequena tolerância para float
            if nd < dist[v] - 1e-12:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist

def solve():
    # Ler toda a entrada de uma vez para velocidade
    input_data = sys.stdin.read().split()
    if not input_data:
        return

    iterator = iter(input_data)
    out_lines = []
    
    # Constante de tolerância conforme o problema pode exigir precisão
    EPS = 1e-8

    while True:
        try:
            val_n = next(iterator)
            val_m = next(iterator)
        except StopIteration:
            break
            
        N = int(val_n)
        M = int(val_m)
        
        if N == 0 and M == 0:
            break
        
        # Leitura de Coordenadas [cite: 21, 22]
        coords = []
        for _ in range(N):
            coords.append((float(next(iterator)), float(next(iterator))))
            
        # Construção do Grafo e Matriz de Adjacência
        adj = [[] for _ in range(N)]
        # Matriz booleana para verificar existência de estrada rapidamente [cite: 15]
        exists = [[False] * N for _ in range(N)]
        
        for _ in range(M):
            u = int(next(iterator)) - 1
            v = int(next(iterator)) - 1
            
            # Evitar arestas duplicadas se houver
            if not exists[u][v]:
                x1, y1 = coords[u]
                x2, y2 = coords[v]
                w = math.hypot(x1 - x2, y1 - y2)
                adj[u].append((v, w))
                adj[v].append((u, w))
                exists[u][v] = exists[v][u] = True

        # PRÉ-CÁLCULO 1: Distâncias Euclidianas entre todos os pares
        # Isso evita chamar math.hypot dentro dos loops de teste 
        euc_dist = [[0.0] * N for _ in range(N)]
        for r in range(N):
            x1, y1 = coords[r]
            for c in range(r + 1, N):
                x2, y2 = coords[c]
                d = math.hypot(x1 - x2, y1 - y2)
                euc_dist[r][c] = euc_dist[c][r] = d

        # PRÉ-CÁLCULO 2: Shortest Paths Atuais (usando Dijkstra) 
        # PreCost[i][j] armazena o custo atual entre i e j
        pre_cost = []
        for i in range(N):
            pre_cost.append(dijkstra(N, adj, i))

        best_savings = -1.0
        best_pair = None
        best_edge_dist = 0.0

        # Loop principal: Testar cada par (u, v) possível para nova estrada [cite: 14]
        for u in range(N):
            # Otimização de acesso à lista
            row_u = pre_cost[u]
            
            for v in range(u + 1, N):
                if exists[u][v]: 
                    continue
                
                # Custo da nova estrada proposta
                d_uv = euc_dist[u][v]
                
                current_savings = 0.0
                
                # Otimização Crítica: Loop aninhado para somar economias 
                # Verifica economia para cada par (i, j)
                for i in range(N):
                    # Cache das linhas para acesso rápido
                    row_i = pre_cost[i]
                    
                    # Distâncias de i até os pontos da nova estrada u e v
                    dist_i_u = row_i[u]
                    dist_i_v = row_i[v]
                    
                    # Pré-calcula parte do caminho passando pela nova estrada
                    # Caminho 1: i -> u -> v -> ...
                    path_via_u = dist_i_u + d_uv
                    # Caminho 2: i -> v -> u -> ...
                    path_via_v = dist_i_v + d_uv

                    # Loop interno (o gargalo do Python)
                    # Itera apenas j > i para evitar duplicidade (grafo não direcionado)
                    for j in range(i + 1, N):
                        old_dist = row_i[j]
                        
                        # Tentativa de inlining da lógica de min() para velocidade
                        # Custo se passarmos por u -> v
                        c1 = path_via_u + pre_cost[v][j] # pre_cost[v][j] é rápido
                        
                        # Custo se passarmos por v -> u
                        c2 = path_via_v + pre_cost[u][j]
                        
                        # Encontra o menor novo custo sem chamar função min()
                        new_dist = c1 if c1 < c2 else c2
                        
                        if new_dist < old_dist:
                            current_savings += (old_dist - new_dist)

                # Critérios de desempate [cite: 27, 28]
                if current_savings > best_savings + EPS:
                    best_savings = current_savings
                    best_pair = (u, v)
                    best_edge_dist = d_uv
                elif abs(current_savings - best_savings) <= EPS and current_savings > EPS:
                    # Empate na economia: escolhe menor distância física
                    # Use uma tolerância segura
                    if best_pair is None:
                         best_pair = (u, v)
                         best_edge_dist = d_uv
                    elif d_uv < best_edge_dist - EPS:
                        best_pair = (u, v)
                        best_edge_dist = d_uv
                    # Se distâncias físicas também empatam, mantemos o (u, v) lexicograficamente menor
                    # Como iteramos u crescente e v crescente, o primeiro que encontramos é o menor.
                    # Nenhuma ação necessária.

        # Saída conforme regras [cite: 29, 30]
        # Se a economia for <= 1.0, não constrói.
        if best_savings <= 1.0 + EPS:
            out_lines.append("No road required")
        else:
            out_lines.append(f"{best_pair[0] + 1} {best_pair[1] + 1}")

    sys.stdout.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    solve()