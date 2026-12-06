from src.ecommerce_engine.produto import Produto
from src.ecommerce_engine.storage import carregar_json, salvar_json


class CatalogoProdutos:
    def __init__(self, caminho_json: str = "data/produtos.json"):
        self.caminho_json = caminho_json
        self.produtos: dict[str, Produto] = {}
        self.carregar()

    def carregar(self) -> None:
        itens = carregar_json(self.caminho_json, [])
        self.produtos = {}
        for item in itens:
            produto = Produto.from_dict(item)
            self.produtos[produto.sku] = produto

    def salvar(self) -> None:
        dados = [produto.to_dict() for produto in self.produtos.values()]
        salvar_json(self.caminho_json, dados)

    def cadastrar(self, produto: Produto) -> None:
        if produto.sku in self.produtos:
            raise ValueError(f"Produto com SKU '{produto.sku}' ja existe.")
        self.produtos[produto.sku] = produto
        self.salvar()

    def buscar_por_sku(self, sku: str) -> Produto | None:
        return self.produtos.get(sku.strip().upper())

    def listar(self) -> list[Produto]:
        return list(self.produtos.values())
