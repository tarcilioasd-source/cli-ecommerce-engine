# CLI E-Commerce & Inventory Engine

A modular Python CLI application built to practice backend fundamentals, object-oriented programming (OOP), data structures, file persistence, and Git workflows.

## Architecture & Modules

- `src/ecommerce_engine/produto.py`: `Produto` model with input validation and JSON serialization helpers.
- `src/ecommerce_engine/storage.py`: Safe JSON loading and saving utilities using `pathlib`.
- `src/ecommerce_engine/inventory.py`: `CatalogoProdutos` dictionary-backed catalog (`O(1)` lookup by SKU) with JSON persistence.
- `src/ecommerce_engine/cliente.py`: `Cliente` and `ClienteVIP` discount calculation via inheritance/polymorphism.
- `src/ecommerce_engine/cart.py`: `Carrinho` logic with stock validation and subtotal calculation.
- `src/ecommerce_engine/frete.py`: Shortest-path routing and freight calculation using Dijkstra's algorithm (`heapq`).
- `src/ecommerce_engine/orders.py`: `FilaPedidos` FIFO order queue (`collections.deque`), stock deduction, and CSV sales log export.
- `src/ecommerce_engine/cli.py`: Interactive terminal menu with validation and error handling.
- `tests/test_engine.py`: Automated unit tests covering core business rules.

## How to Run

Run the interactive CLI from the repository root:

```bash
PYTHONPATH=. python3 -m src.ecommerce_engine.cli
