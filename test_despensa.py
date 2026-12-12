import pytest
from database import (
    adicionar_item,
    atualizar_quantidade,
    excluir_item,
    inicializar_banco,
    listar_itens,
)


def test_fluxo_completo_despensa(tmp_path):
    db_file = str(tmp_path / "teste_despensa.db")
    inicializar_banco(db_file)

    item_id = adicionar_item(
        nome="Arroz 5kg",
        categoria="Alimentação",
        quantidade_atual=1,
        quantidade_minima=2,
        solicitado_por="Pai",
        db_path=db_file,
    )

    itens = listar_itens(db_file)
    assert len(itens) == 1
    assert itens[0]["id"] == item_id
    assert itens[0]["status"] == "Comprar"
    assert itens[0]["sugestao_compra"] == 3

    atualizar_quantidade(item_id, 4, db_path=db_file)
    itens_atualizados = listar_itens(db_file)
    assert itens_atualizados[0]["status"] == "OK"
    assert itens_atualizados[0]["sugestao_compra"] == 0

    excluir_item(item_id, db_path=db_file)
    assert listar_itens(db_file) == []


def test_impede_quantidade_negativa(tmp_path):
    db_file = str(tmp_path / "teste_despensa.db")
    inicializar_banco(db_file)

    with pytest.raises(ValueError):
        adicionar_item("Café", "Alimentação", -1, 1, "Filho", db_path=db_file)