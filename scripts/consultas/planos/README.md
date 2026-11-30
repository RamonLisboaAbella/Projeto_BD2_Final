# Planos de execução

Os arquivos `.sqlplan` abrem no SSMS e mostram o plano real de cada consulta, executada no SQL Server com a carga de `scripts/dml`.

## Pergunta 3

Qual o ranking dos técnicos ativos por faturamento em OS concluídas (mão de obra, peças, ticket médio, tempo médio e participação na receita), considerando os técnicos cujo faturamento médio por OS supera a média por OS concluída da oficina?

Consulta: [pergunta_03.sql](../pergunta_03.sql) | Plano: [pergunta_03.sqlplan](pergunta_03.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Seek | ordem_servico | ix_os_status | status |
| Clustered Index Seek | os_servico | pk_os_servico | id_ordem_servico |
| Clustered Index Seek | os_peca | pk_os_peca | id_ordem_servico |
| Index Seek | ordem_servico | ix_os_tecnico | - |
| Clustered Index Seek | ordem_servico | pk_ordem_servico | id_ordem_servico |
| Clustered Index Seek | tecnico | pk_tecnico | id_tecnico |

Operadores do plano: Compute Scalar, Nested Loops, Stream Aggregate, Index Seek, Clustered Index Seek, Sequence Project, Segment, Sort.

## Pergunta 6

Quais peças estão abaixo do estoque mínimo, quanto é preciso comprar de cada uma, de qual fornecedor, por qual custo estimado (pelo preço cadastrado) e quantas já foram usadas?

Consulta: [pergunta_06.sql](../pergunta_06.sql) | Plano: [pergunta_06.sqlplan](pergunta_06.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Scan | peca | ix_peca_reposicao | - |
| Clustered Index Seek | fornecedor | pk_fornecedor | id_fornecedor |
| Index Seek | os_peca | ix_os_peca_peca | id_peca |

Operadores do plano: Compute Scalar, Nested Loops, Table Spool, Segment, Sort, Index Scan, Clustered Index Seek, Stream Aggregate, Index Seek.
