# MTG Card Shop — API de Catálogo de Cartas Magic: The Gathering

API REST para gerenciamento do catálogo de cartas de um e-commerce especializado em Magic: The Gathering. Permite cadastrar, listar, buscar e remover cartas do catálogo, com testes automatizados rodando contra um banco PostgreSQL real via Docker.

## Pré-requisitos

- Docker e Docker Compose instalados
- Python 3.11+
- Dependências instaladas: `pip install -r requirements.txt`

## Como subir o banco de testes

Antes de rodar os testes, suba o container do banco de teste:

```bash
docker-compose up -d db_test
```

Verifique se o container está saudável:

```bash
docker-compose ps
```

O status do `db_test` deve aparecer como `healthy` antes de prosseguir.

## Como executar os testes

```bash
pytest -v
```

Com relatório de cobertura:

```bash
pytest --cov=main --cov-report=term-missing -v
```

Comando completo (sobe o banco e executa os testes em sequência):

```bash
docker-compose up -d db_test && pytest --cov=main -v
```

## Saída esperada do pytest

```
tests/test_produtos.py::test_catalogo_vazio_ao_iniciar PASSED
tests/test_produtos.py::test_adicionar_carta_retorna_201_com_id_gerado PASSED
tests/test_produtos.py::test_carta_criada_persiste_no_banco PASSED
tests/test_produtos.py::test_carta_adicionada_aparece_na_listagem PASSED
tests/test_produtos.py::test_buscar_carta_por_id_existente PASSED
tests/test_produtos.py::test_buscar_carta_inexistente_retorna_404 PASSED
tests/test_produtos.py::test_remover_carta_retorna_204 PASSED
tests/test_produtos.py::test_remover_carta_e_confirmar_exclusao PASSED
tests/test_produtos.py::test_remover_carta_inexistente_retorna_404 PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload0] PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload1] PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload2] PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload3] PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload4] PASSED
tests/test_produtos.py::test_payload_invalido_retorna_422[payload5] PASSED
tests/test_produtos.py::test_banco_zerado_entre_execucoes_de_testes PASSED

========== 16 passed in X.XXs ==========
```

## Como o isolamento entre testes funciona

O isolamento é garantido pela fixture `client` definida em `conftest.py`. A cada teste ela executa o seguinte ciclo:

1. **Criação do schema** — `Base.metadata.create_all` cria a tabela `produtos` no banco de teste antes do teste começar, partindo sempre de um estado limpo.
2. **Substituição da dependência** — `app.dependency_overrides[get_db]` redireciona todas as chamadas da API para o banco de teste na porta `5433`, sem alterar nenhuma linha do código de produção.
3. **Execução do teste** — o `TestClient` é entregue via `yield` para que o teste rode com total controle sobre o banco.
4. **Limpeza pós-teste** — `Base.metadata.drop_all` destrói todas as tabelas ao final, garantindo que nenhum dado persista para o próximo teste.

Esse mecanismo assegura que os testes passem em qualquer ordem e que uma falha nunca contamine os demais.
