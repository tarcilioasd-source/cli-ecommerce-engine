import heapq


MAPA_ROTAS: dict[str, dict[str, int]] = {
    "SP": {"CPQ": 100, "STS": 80, "RJ": 430, "BH": 580, "CWB": 410},
    "CPQ": {"SP": 100, "BH": 490},
    "STS": {"SP": 80, "CWB": 390},
    "RJ": {"SP": 430},
    "BH": {"SP": 580, "CPQ": 490},
    "CWB": {"SP": 410, "STS": 390},
}


def calcular_menor_distancia(
    origem: str,
    destino: str,
    grafo: dict[str, dict[str, int]] = MAPA_ROTAS,
) -> tuple[int, list[str]]:
    inicio = origem.strip().upper()
    fim = destino.strip().upper()

    if inicio not in grafo:
        raise ValueError(f"Cidade de origem '{origem}' nao existe no mapa.")
    if fim not in grafo:
        raise ValueError(f"Cidade de destino '{destino}' nao existe no mapa.")
    if inicio == fim:
        return 0, [inicio]

    distancias: dict[str, int] = {cidade: float("inf") for cidade in grafo}
    anteriores: dict[str, str | None] = {cidade: None for cidade in grafo}
    distancias[inicio] = 0

    fila_prioridade: list[tuple[int, str]] = [(0, inicio)]

    while fila_prioridade:
        distancia_atual, cidade_atual = heapq.heappop(fila_prioridade)

        if cidade_atual == fim:
            break
        if distancia_atual > distancias[cidade_atual]:
            continue

        for vizinha, peso in grafo[cidade_atual].items():
            nova_distancia = distancia_atual + peso
            if nova_distancia < distancias[vizinha]:
                distancias[vizinha] = nova_distancia
                anteriores[vizinha] = cidade_atual
                heapq.heappush(fila_prioridade, (nova_distancia, vizinha))

    if distancias[fim] == float("inf"):
        raise ValueError(f"Nao ha rota disponivel de {inicio} para {fim}.")

    caminho: list[str] = []
    atual: str | None = fim
    while atual is not None:
        caminho.append(atual)
        atual = anteriores[atual]
    caminho.reverse()

    return int(distancias[fim]), caminho


def calcular_frete(
    destino: str,
    origem: str = "SP",
    valor_por_km: float = 0.25,
    taxa_base: float = 15.0,
) -> dict:
    km, rota = calcular_menor_distancia(origem, destino)
    valor_frete = round(taxa_base + (km * valor_por_km), 2)
    return {
        "origem": origem.strip().upper(),
        "destino": destino.strip().upper(),
        "distancia_km": km,
        "rota": rota,
        "valor_frete": valor_frete,
    }
