# Rastreabilidade dos testes funcionais automatizados

Entrega Única da UEA de Lucas Lima Carioca. Os IDs `UI-xx` e `API-xx` identificam os testes desta entrega. A Entrega 1 reúne 15 CTs manuais.

## Interface

| ID | Função em [`tests/ui/test_reader.py`](../tests/ui/test_reader.py) | CT manual e requisito | Resultado esperado |
| --- | --- | --- | --- |
| UI-01 | `test_ui_01_import_and_open_chapter` | CT 01 / RF 01 — importar capítulo | O capítulo importado pela interface aparece na série e abre no leitor. A imagem tem dimensões naturais positivas, e uma região OCR está acessível no `iframe`. |
| UI-02 | `test_ui_02_copy_ocr_history_entry` | CT 08 e CT 09 / RF 03 e RF 04 — registrar e copiar trecho OCR | O clique na região `猫` adiciona `猫` ao histórico, e o botão **Copy** da entrada correspondente escreve exatamente `猫` na área de transferência. |
| UI-03 | `test_ui_03_clear_ocr_history` | CT 12 / RF 05 — limpar o histórico | O contador começa em zero. Os cliques em `猫` e `本` criam duas entradas, e **Clear** retorna o contador a zero e retira os dois textos da lista. |

## API

| ID | Função em [`tests/api/test_library_api.py`](../tests/api/test_library_api.py) | Requisito funcional | Resultado esperado |
| --- | --- | --- | --- |
| API-01 | `test_api_01_create_series` | Cadastrar uma série com título pela API. | `POST /series` retorna `201`, `success: true` e o ID da série. |
| API-02 | `test_api_02_get_series` | Consultar uma série por ID. | `GET /series/{id}` retorna `200` e a série com o ID e o título cadastrados. |
| API-03 | `test_api_03_create_chapter` | Cadastrar os metadados de um capítulo vinculado a uma série. | `POST /chapters` retorna `201`, `success: true` e o ID do capítulo. |
| API-04 | `test_api_04_list_chapters_by_series` | Filtrar capítulos pelo ID da série. | `GET /chapters?series_id={id}` retorna `200`. A lista inclui o capítulo da série solicitada e exclui o capítulo da outra série. |
| API-05 | `test_api_05_get_chapter` | Consultar um capítulo por ID e obter a série associada. | `GET /chapters/{id}` retorna `200` com o ID do capítulo e o ID da série esperados. |
| API-06 | `test_api_06_reject_series_without_title` | Exigir título no cadastro de uma série. | `POST /series` com `{}` retorna `400`, `success: false` e `Missing field: title`. |

O cadastro por `POST /chapters` exercita a persistência dos metadados. A importação de arquivos pelo leitor é exercitada em UI-01.
