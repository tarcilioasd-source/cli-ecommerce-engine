class Produto:
    def __init__(self, sku: str, nome: str, preco: float, quantidade_estoque: int):
        self.sku = sku.strip().upper()
        self.nome = nome.strip()
        self.preco = float(preco)
        self.quantidade_estoque = int(quantidade_estoque)

        if not self.sku or not self.nome:
            raise ValueError("SKU e nome sao obrigatorios.")
        if self.preco < 0 or self.quantidade_estoque < 0:
            raise ValueError("Preco e estoque nao podem ser negativos.")

    def to_dict(self) -> dict:
        return {
            "sku": self.sku,
            "nome": self.nome,
            "preco": self.preco,
            "quantidade_estoque": self.quantidade_estoque,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Produto":
        return cls(
            sku=data["sku"],
            nome=data["nome"],
            preco=data["preco"],
            quantidade_estoque=data["quantidade_estoque"],
        )
