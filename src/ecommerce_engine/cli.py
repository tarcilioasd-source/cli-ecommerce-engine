from src.ecommerce_engine.cart import Carrinho
from src.ecommerce_engine.cliente import Cliente, ClienteVIP
from src.ecommerce_engine.frete import MAPA_ROTAS, calcular_frete
from src.ecommerce_engine.inventory import CatalogoProdutos
from src.ecommerce_engine.orders import FilaPedidos
from src.ecommerce_engine.produto import Produto


def _escolher_cliente() -> Cliente:
    print("\n--- Dados do Cliente ---")
    id_cliente = input("ID do cliente (ex.: CLI-01): ").strip() or "CLI-01"
    nome = input("Nome do cliente: ").strip() or "Cliente Padrao"

    cidades_disponiveis = ", ".join(MAPA_ROTAS.keys())
    print(f"Cidades disponiveis no mapa: {cidades_disponiveis}")
    cidade = input("Cidade destino (ex.: CWB): ").strip().upper() or "SP"

    tipo = input("Tipo de cliente ([1] Padrao / [2] VIP): ").strip()
    if tipo == "2":
        return ClienteVIP(id_cliente=id_cliente, nome=nome, cidade=cidade, percentual_desconto=0.10)
    return Cliente(id_cliente=id_cliente, nome=nome, cidade=cidade)


def _exibir_catalogo(catalogo: CatalogoProdutos) -> None:
    produtos = catalogo.listar()
    print("\n--- Catalogo de Produtos ---")
    if not produtos:
        print("Nenhum produto cadastrado.")
        return
    for p in produtos:
        print(f"[{p.sku}] {p.nome} | Preco: R$ {p.preco:.2f} | Estoque: {p.quantidade_estoque}")


def executar_cli(caminho_catalogo: str = "data/produtos.json", caminho_csv: str = "data/vendas.csv") -> None:
    catalogo = CatalogoProdutos(caminho_catalogo)
    cliente = Cliente("CLI-01", "Cliente Padrao", "CWB")
    carrinho = Carrinho(catalogo)
    fila_pedidos = FilaPedidos()

    while True:
        print("\n=== CLI E-Commerce & Inventory Engine ===")
        print(f"Cliente atual: {cliente.nome} ({cliente.id_cliente}) | Destino: {cliente.cidade} | Na fila: {len(fila_pedidos)}")
        print("1. Listar produtos")
        print("2. Cadastrar produto")
        print("3. Definir / trocar cliente")
        print("4. Adicionar item ao carrinho")
        print("5. Ver carrinho e simular frete")
        print("6. Fechar pedido (enviar para fila)")
        print("7. Processar proximo pedido (baixa estoque + CSV)")
        print("0. Sair")

        opcao = input("Escolha uma opcao: ").strip()

        try:
            if opcao == "1":
                _exibir_catalogo(catalogo)

            elif opcao == "2":
                sku = input("SKU: ").strip()
                nome = input("Nome do produto: ").strip()
                preco = float(input("Preco (ex.: 199.90): ").strip().replace(",", "."))
                qtd = int(input("Quantidade em estoque: ").strip())
                catalogo.cadastrar(Produto(sku=sku, nome=nome, preco=preco, quantidade_estoque=qtd))
                print("Produto cadastrado com sucesso!")

            elif opcao == "3":
                cliente = _escolher_cliente()
                print(f"Cliente atualizado para {cliente.nome} ({cliente.cidade}).")

            elif opcao == "4":
                _exibir_catalogo(catalogo)
                sku = input("SKU para adicionar: ").strip()
                qtd = int(input("Quantidade: ").strip())
                carrinho.adicionar(sku, qtd)
                print(f"Item adicionado! Subtotal atual: R$ {carrinho.subtotal():.2f}")

            elif opcao == "5":
                subtotal = carrinho.subtotal()
                desconto = cliente.calcular_desconto(subtotal)
                frete = calcular_frete(cliente.cidade)
                total_estimado = round(max(0.0, subtotal - desconto) + frete["valor_frete"], 2)
                print("\n--- Resumo do Carrinho ---")
                print("Itens:", carrinho.itens)
                print(f"Subtotal: R$ {subtotal:.2f}")
                print(f"Desconto: R$ {desconto:.2f}")
                print(
                    f"Frete ({frete['origem']} -> {frete['destino']}, "
                    f"rota {' -> '.join(frete['rota'])}, {frete['distancia_km']} km): "
                    f"R$ {frete['valor_frete']:.2f}"
                )
                print(f"Total estimado: R$ {total_estimado:.2f}")

            elif opcao == "6":
                pedido = fila_pedidos.enfileirar_pedido(cliente, carrinho)
                print(
                    f"Pedido {pedido['id_pedido']} enfileirado! "
                    f"Total: R$ {pedido['total']:.2f} | Aguardando na fila: {len(fila_pedidos)}"
                )

            elif opcao == "7":
                processado = fila_pedidos.processar_proximo(catalogo, caminho_csv=caminho_csv)
                if processado is None:
                    print("Nenhum pedido pendente na fila.")
                else:
                    print(
                        f"Pedido {processado['id_pedido']} processado! "
                        f"Estoque atualizado e venda salva em {caminho_csv}."
                    )

            elif opcao == "0":
                print("A encerrar o CLI. Ate a proxima!")
                break

            else:
                print("Opcao invalida. Tente novamente.")

        except ValueError as erro:
            print(f"[Erro de validacao] {erro}")
        except Exception as erro:
            print(f"[Erro inesperado] {erro}")


if __name__ == "__main__":
    executar_cli()
