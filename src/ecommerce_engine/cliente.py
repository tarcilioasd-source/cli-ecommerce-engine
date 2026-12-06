class Cliente:
    def __init__(self, id_cliente: str, nome: str, cidade: str):
        self.id_cliente = id_cliente.strip().upper()
        self.nome = nome.strip()
        self.cidade = cidade.strip()

        if not self.id_cliente or not self.nome or not self.cidade:
            raise ValueError("ID, nome e cidade sao obrigatorios.")

    def calcular_desconto(self, valor_subtotal: float) -> float:
        return 0.0

    def to_dict(self) -> dict:
        return {
            "tipo": "padrao",
            "id_cliente": self.id_cliente,
            "nome": self.nome,
            "cidade": self.cidade,
        }


class ClienteVIP(Cliente):
    def __init__(self, id_cliente: str, nome: str, cidade: str, percentual_desconto: float = 0.10):
        super().__init__(id_cliente, nome, cidade)
        if not (0.0 < percentual_desconto <= 0.50):
            raise ValueError("Desconto VIP deve estar entre 0 e 50%.")
        self.percentual_desconto = float(percentual_desconto)

    def calcular_desconto(self, valor_subtotal: float) -> float:
        if valor_subtotal <= 0:
            return 0.0
        return round(valor_subtotal * self.percentual_desconto, 2)

    def to_dict(self) -> dict:
        dados = super().to_dict()
        dados["tipo"] = "vip"
        dados["percentual_desconto"] = self.percentual_desconto
        return dados
