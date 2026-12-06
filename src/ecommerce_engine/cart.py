from src.ecommerce_engine.inventory import CatalogoProdutos


class Carrinho:
    def __init__(self, catalogo: CatalogoProdutos):
        self.catalogo = catalogo
        # Mapa {sku: quantidade}
        self.itens: dict[str, int] = {}

    def adicionar(self, sku: str, quantidade: int) -> None:
        if quantidade <= 0:
            raise ValueError("Quantidade deve ser maior que zero.")

        produto = self.catalogo.buscar_por_sku(sku)
        if produto is None:
            raise ValueError(f"Produto '{sku}' nao encontrado no catalogo.")

        qtd_atual = self.itens.get(produto.sku, 0)
        qtd_total = qtd_atual + int(quantidade)

        if qtd_total > produto.quantidade_estoque:
            raise ValueError(
                f"Estoque insuficiente para {produto.sku}: "
                f"disponivel {produto.quantidade_estoque}, solicitado {qtd_total}."
            )

        self.itens[produto.sku] = qtd_total

    def remover(self, sku: str) -> None:
        chave = sku.strip().upper()
        self.itens.pop(chave, None)

    def subtotal(self) -> float:
        total = 0.0
        for sku, qtd in self.itens.items():
            produto = self.catalogo.buscar_por_sku(sku)
            if produto is not None:
                total += produto.preco * qtd
        return round(total, 2)
