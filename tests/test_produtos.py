import pytest


def test_catalogo_vazio_ao_iniciar(client):
    resposta = client.get("/produtos")
    assert resposta.status_code == 200
    assert resposta.json() == []


def test_adicionar_carta_retorna_201_com_id_gerado(client):
    payload = {"nome": "Lightning Bolt", "preco": 8.50, "estoque": 30}
    resposta = client.post("/produtos", json=payload)
    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["id"] is not None
    assert dados["nome"] == "Lightning Bolt"
    assert dados["preco"] == 8.50
    assert dados["estoque"] == 30
    assert dados["ativo"] is True


def test_carta_criada_persiste_no_banco(client):
    resposta_post = client.post("/produtos", json={"nome": "Dark Ritual", "preco": 12.0, "estoque": 15})
    assert resposta_post.status_code == 201
    carta_id = resposta_post.json()["id"]

    resposta_get = client.get(f"/produtos/{carta_id}")
    assert resposta_get.status_code == 200
    assert resposta_get.json()["nome"] == "Dark Ritual"


def test_carta_adicionada_aparece_na_listagem(client):
    client.post("/produtos", json={"nome": "Counterspell", "preco": 25.0})
    resposta = client.get("/produtos")
    assert resposta.status_code == 200
    nomes = [c["nome"] for c in resposta.json()]
    assert "Counterspell" in nomes


def test_buscar_carta_por_id_existente(produto_existente, client):
    carta_id = produto_existente["id"]
    resposta = client.get(f"/produtos/{carta_id}")
    assert resposta.status_code == 200
    assert resposta.json()["id"] == carta_id
    assert resposta.json()["nome"] == produto_existente["nome"]


def test_buscar_carta_inexistente_retorna_404(client):
    resposta = client.get("/produtos/99999")
    assert resposta.status_code == 404


def test_remover_carta_retorna_204(produto_existente, client):
    carta_id = produto_existente["id"]
    resposta = client.delete(f"/produtos/{carta_id}")
    assert resposta.status_code == 204


def test_remover_carta_e_confirmar_exclusao(produto_existente, client):
    carta_id = produto_existente["id"]
    client.delete(f"/produtos/{carta_id}")
    resposta = client.get(f"/produtos/{carta_id}")
    assert resposta.status_code == 404


def test_remover_carta_inexistente_retorna_404(client):
    resposta = client.delete("/produtos/99999")
    assert resposta.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"nome": "", "preco": 10.0},
        {"nome": "   ", "preco": 10.0},
        {"nome": "Giant Growth", "preco": 0},
        {"nome": "Giant Growth", "preco": -1.0},
        {"preco": 10.0},
        {"nome": "Giant Growth"},
    ],
)
def test_payload_invalido_retorna_422(client, payload):
    resposta = client.post("/produtos", json=payload)
    assert resposta.status_code == 422


def test_banco_zerado_entre_execucoes_de_testes(client):
    # Garante que nenhum resíduo de outro teste contamina este
    resposta_inicial = client.get("/produtos")
    assert resposta_inicial.status_code == 200
    assert resposta_inicial.json() == []

    client.post("/produtos", json={"nome": "Force of Will", "preco": 450.0, "estoque": 2})
    resposta_apos_insercao = client.get("/produtos")
    assert len(resposta_apos_insercao.json()) == 1
