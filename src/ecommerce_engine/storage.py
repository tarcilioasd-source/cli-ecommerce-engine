import json
from pathlib import Path


def carregar_json(caminho: str, padrao):
    arquivo = Path(caminho)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    if not arquivo.exists():
        return padrao

    conteudo = arquivo.read_text(encoding="utf-8").strip()
    if not conteudo:
        return padrao

    return json.loads(conteudo)


def salvar_json(caminho: str, dados) -> None:
    arquivo = Path(caminho)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(
        json.dumps(dados, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
