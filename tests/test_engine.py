import tempfile
import unittest
from pathlib import Path

from src.ecommerce_engine.cart import Carrinho
from src.ecommerce_engine.cliente import Cliente, ClienteVIP
from src.ecommerce_engine.frete import calcular_frete, calcular_menor_distancia
from src.ecommerce_engine.inventory import CatalogoProdutos
from src.ecommerce_engine.orders import FilaPedidos
from src.ecommerce_engine.produto import Produto


class TestEcommerceEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.catalogo_path = str(Path(self.tmp_dir.name) / "produtos.json")
        self.csv_path = str(Path(self.tmp_dir.name) / "vendas.csv")

        self.catalogo = CatalogoProdutos(self.catalogo_path)
        self.catalogo.cadastrar(Produto("SKU-01", "Teclado Mecanico", 250.0, 10))
        self.catalogo.cadastrar(Produto("SKU-02", "Mouse Sem Fio", 100.0, 5))

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_desconto_cliente_vs_vip(self) -> None:
        padrao = Cliente("C-1", "Joao", "SP")
        vip = ClienteVIP("C-2", "Maria", "CWB", percentual_desconto=0.10)

        self.assertEqual(padrao.calcular_desconto(200.0), 0.0)
        self.assertEqual(vip.calcular_desconto(200.0), 20.0)

    def test_carrinho_valida_estoque(self) -> None:
        carrinho = Carrinho(self.catalogo)
        carrinho.adicionar("SKU-01", 2)
        self.assertEqual(carrinho.subtotal(), 500.0)

        with self.assertRaises(ValueError):
            carrinho.adicionar("SKU-01", 20)

    def test_dijkstra_menor_distancia_e_frete(self) -> None:
        km, rota = calcular_menor_distancia("SP", "CWB")
        frete = calcular_frete("CWB")

        self.assertEqual(km, 410)
        self.assertEqual(rota, ["SP", "CWB"])
        self.assertEqual(frete["valor_frete"], 117.5)

    def test_fila_fifo_baixa_estoque_e_csv(self) -> None:
        cliente = ClienteVIP("C-3", "Ana", "CWB", percentual_desconto=0.10)
        carrinho = Carrinho(self.catalogo)
        carrinho.adicionar("SKU-02", 2)

        fila = FilaPedidos()
        pedido = fila.enfileirar_pedido(cliente, carrinho)
        self.assertEqual(len(fila), 1)
        self.assertEqual(carrinho.itens, {})

        processado = fila.processar_proximo(self.catalogo, caminho_csv=self.csv_path)
        self.assertIsNotNone(processado)
        self.assertEqual(processado["status"], "PROCESSADO")
        self.assertEqual(self.catalogo.buscar_por_sku("SKU-02").quantidade_estoque, 3)
        self.assertTrue(Path(self.csv_path).exists())


if __name__ == "__main__":
    unittest.main()
