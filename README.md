# API de Produtos — FastAPI + PostgreSQL + Docker

API REST de gerenciamento de produtos para e-commerce, com testes automatizados contra PostgreSQL real via Docker.

## Como subir o banco de teste

```bash
docker-compose up -d db_test
```

Aguarde o container ficar `healthy` antes de rodar os testes:

```bash
docker-compose ps
```

## Como executar os testes

```bash
pytest -v
```

Com cobertura de código:

```bash
pytest --cov=main --cov-report=term-missing -v
```

Comando completo (sobe o banco e roda os testes):

```bash
docker-compose up -d db_test && pytest --cov=main -v
```

## Saída esperada do pytest

```
tests/test_produtos.py::test_listar_produtos_banco_vazio PASSED
tests/test_produtos.py::test_criar_produto_retorna_201_com_id PASSED
tests/test_produtos.py::test_criar_produto_persiste_no_banco PASSED
tests/test_produtos.py::test_criar_produto_aparece_na_listagem PASSED
tests/test_produtos.py::test_buscar_produto_por_id_sucesso PASSED
tests/test_produtos.py::test_buscar_produto_id_inexistente_retorna_404 PASSED
tests/test_produtos.py::test_deletar_produto_retorna_204 PASSED
tests/test_produtos.py::test_deletar_produto_confirma_remocao_com_get PASSED
tests/test_produtos.py::test_deletar_produto_inexistente_retorna_404 PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload0] PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload1] PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload2] PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload3] PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload4] PASSED
tests/test_produtos.py::test_criar_produto_payload_invalido_retorna_422[payload5] PASSED
tests/test_produtos.py::test_banco_isolado_entre_execucoes PASSED

========== 16 passed in X.XXs ==========
```

## Como o isolamento entre testes funciona

A fixture `client` em `conftest.py` garante isolamento completo por teste:

1. **`Base.metadata.create_all`** — cria todas as tabelas no banco de teste antes do teste rodar
2. **`app.dependency_overrides[get_db]`** — substitui a conexão padrão (porta 5432) pela conexão de teste (porta 5433), sem alterar o código da API
3. **`yield`** — entrega o `TestClient` para o teste rodar com o banco limpo
4. **`Base.metadata.drop_all`** — destrói todas as tabelas após o teste, garantindo que nenhum dado vaze para o próximo

Dessa forma, cada função de teste começa com um banco completamente vazio, independente da ordem de execução.
