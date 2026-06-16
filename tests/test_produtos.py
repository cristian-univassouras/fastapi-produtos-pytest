import pytest


def test_listar_produtos_banco_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []


def test_criar_produto_retorna_201_com_id(client):
    payload = {"nome": "Notebook", "preco": 3500.0, "estoque": 10}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["nome"] == "Notebook"
    assert data["preco"] == 3500.0
    assert data["estoque"] == 10
    assert data["ativo"] is True


def test_criar_produto_persiste_no_banco(client):
    post_response = client.post("/produtos", json={"nome": "Mouse", "preco": 50.0, "estoque": 20})
    assert post_response.status_code == 201
    produto_id = post_response.json()["id"]

    get_response = client.get(f"/produtos/{produto_id}")
    assert get_response.status_code == 200
    assert get_response.json()["nome"] == "Mouse"


def test_criar_produto_aparece_na_listagem(client):
    client.post("/produtos", json={"nome": "Teclado", "preco": 150.0})
    response = client.get("/produtos")
    assert response.status_code == 200
    nomes = [p["nome"] for p in response.json()]
    assert "Teclado" in nomes


def test_buscar_produto_por_id_sucesso(produto_existente, client):
    produto_id = produto_existente["id"]
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == produto_id
    assert data["nome"] == produto_existente["nome"]


def test_buscar_produto_id_inexistente_retorna_404(client):
    response = client.get("/produtos/99999")
    assert response.status_code == 404


def test_deletar_produto_retorna_204(produto_existente, client):
    produto_id = produto_existente["id"]
    response = client.delete(f"/produtos/{produto_id}")
    assert response.status_code == 204


def test_deletar_produto_confirma_remocao_com_get(produto_existente, client):
    produto_id = produto_existente["id"]
    client.delete(f"/produtos/{produto_id}")
    response = client.get(f"/produtos/{produto_id}")
    assert response.status_code == 404


def test_deletar_produto_inexistente_retorna_404(client):
    response = client.delete("/produtos/99999")
    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"nome": "", "preco": 10.0},
        {"nome": "   ", "preco": 10.0},
        {"nome": "Produto", "preco": 0},
        {"nome": "Produto", "preco": -5.0},
        {"preco": 10.0},
        {"nome": "Produto"},
    ],
)
def test_criar_produto_payload_invalido_retorna_422(client, payload):
    response = client.post("/produtos", json=payload)
    assert response.status_code == 422


def test_banco_isolado_entre_execucoes(client):
    # Verifica que o banco começa vazio — sem resíduos de outros testes
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

    client.post("/produtos", json={"nome": "Produto Isolamento", "preco": 1.0})
    response_apos = client.get("/produtos")
    assert len(response_apos.json()) == 1
