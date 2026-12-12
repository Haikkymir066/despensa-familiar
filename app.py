from flask import Flask, redirect, render_template, request, url_for
from database import (
    adicionar_item,
    atualizar_quantidade,
    excluir_item,
    inicializar_banco,
    listar_itens,
)

app = Flask(__name__)
inicializar_banco()


@app.route("/")
def index():
    itens = listar_itens()
    lista_compras = [item for item in itens if item["status"] == "Comprar"]
    total_itens = len(itens)
    total_comprar = len(lista_compras)
    return render_template(
        "index.html",
        itens=itens,
        lista_compras=lista_compras,
        total_itens=total_itens,
        total_comprar=total_comprar,
    )


@app.route("/adicionar", methods=["POST"])
def adicionar():
    nome = request.form.get("nome", "")
    categoria = request.form.get("categoria", "Geral")
    quantidade_atual = int(request.form.get("quantidade_atual", 0))
    quantidade_minima = int(request.form.get("quantidade_minima", 1))
    solicitado_por = request.form.get("solicitado_por", "")

    if nome.strip() and solicitado_por.strip():
        adicionar_item(
            nome=nome,
            categoria=categoria,
            quantidade_atual=quantidade_atual,
            quantidade_minima=quantidade_minima,
            solicitado_por=solicitado_por,
        )
    return redirect(url_for("index"))


@app.route("/atualizar/<int:item_id>", methods=["POST"])
def atualizar(item_id: int):
    nova_quantidade = int(request.form.get("nova_quantidade", 0))
    atualizar_quantidade(item_id, nova_quantidade)
    return redirect(url_for("index"))


@app.route("/excluir/<int:item_id>", methods=["POST"])
def excluir(item_id: int):
    excluir_item(item_id)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)