import csv
from collections import deque
from datetime import datetime
from pathlib import Path

from src.ecommerce_engine.cart import Carrinho
from src.ecommerce_engine.cliente import Cliente
from src.ecommerce_engine.frete import calcular_frete
from src.ecommerce_engine.inventory import CatalogoProdutos


class FilaPedidos:
    def __init__(self) -> None:
        self._fila: deque[dict] = deque()
        self._contador: int = 0

    def __len__(self) -> int:
        return len(self._fila)

    def enfileirar_pedido(
        self,
        cliente: Cliente,
        carrinho: Carrinho,
        origem_frete: str = "SP",
    ) -> dict:
        if not carrinho.itens:
            raise ValueError("Nao e possivel fechar pedido com carrinho vazio.")

        catalogo: CatalogoProdutos = carrinho.catalogo
        itens_snapshot: list[dict] = []

        for sku, qtd in carrinho.itens.items():
            produto = catalogo.buscar_por_sku(sku)
            if produto is None:
                raise ValueError(f"Produto '{sku}' nao encontrado no catalogo.")
            if qtd > produto.quantidade_estoque:
                raise ValueError(
                    f"Estoque insuficiente para {produto.sku} ao fechar pedido: "
                    f"disponivel {produto.quantidade_estoque}, solicitado {qtd}."
                )
            itens_snapshot.append(
                {
                    "sku": produto.sku,
                    "nome": produto.nome,
                    "quantidade": qtd,
                    "preco_unitario": produto.preco,
                }
            )

        subtotal = carrinho.subtotal()
        desconto = cliente.calcular_desconto(subtotal)
        frete_info = calcular_frete(destino=cliente.cidade, origem=origem_frete)
        valor_frete = frete_info["valor_frete"]
        total = round(max(0.0, subtotal - desconto) + valor_frete, 2)

        self._contador += 1
        pedido = {
            "id_pedido": f"PED-{self._contador:04d}",
            "cliente_id": cliente.id_cliente,
            "cliente_nome": cliente.nome,
            "destino": frete_info["destino"],
            "rota": frete_info["rota"],
            "distancia_km": frete_info["distancia_km"],
            "subtotal": subtotal,
            "desconto": desconto,
            "frete": valor_frete,
            "total": total,
            "status": "PENDENTE",
            "itens": itens_snapshot,
        }

        self._fila.append(pedido)
        carrinho.itens.clear()
        return pedido

    def processar_proximo(
        self,
        catalogo: CatalogoProdutos,
        caminho_csv: str = "data/vendas.csv",
    ) -> dict | None:
        if not self._fila:
            return None

        pedido = self._fila.popleft()

        for item in pedido["itens"]:
            produto = catalogo.buscar_por_sku(item["sku"])
            if produto is None or item["quantidade"] > produto.quantidade_estoque:
                raise ValueError(
                    f"Falha ao processar {pedido['id_pedido']}: estoque insuficiente para {item['sku']}."
                )

        for item in pedido["itens"]:
            produto = catalogo.buscar_por_sku(item["sku"])
            produto.quantidade_estoque -= item["quantidade"]

        catalogo.salvar()
        pedido["status"] = "PROCESSADO"
        self._registrar_csv(pedido, caminho_csv)
        return pedido

    @staticmethod
    def _registrar_csv(pedido: dict, caminho_csv: str) -> None:
        arquivo = Path(caminho_csv)
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        existe_e_tem_conteudo = arquivo.exists() and arquivo.stat().st_size > 0

        campos = [
            "timestamp",
            "id_pedido",
            "cliente_id",
            "cliente_nome",
            "destino",
            "distancia_km",
            "rota",
            "subtotal",
            "desconto",
            "frete",
            "total",
            "status",
        ]

        with arquivo.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=campos)
            if not existe_e_tem_conteudo:
                writer.writeheader()
            writer.writerow(
                {
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "id_pedido": pedido["id_pedido"],
                    "cliente_id": pedido["cliente_id"],
                    "cliente_nome": pedido["cliente_nome"],
                    "destino": pedido["destino"],
                    "distancia_km": pedido["distancia_km"],
                    "rota": " -> ".join(pedido["rota"]),
                    "subtotal": pedido["subtotal"],
                    "desconto": pedido["desconto"],
                    "frete": pedido["frete"],
                    "total": pedido["total"],
                    "status": pedido["status"],
                }
            )
