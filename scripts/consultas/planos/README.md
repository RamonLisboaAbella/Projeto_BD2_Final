# Planos de execução

Os arquivos `.sqlplan` abrem no SSMS e mostram o plano real de cada consulta, executada no SQL Server com a carga de `scripts/dml`.

## Pergunta 1

Quais são os tipos de equipamentos recebidos pela empresa, qual é a quantidade de cada tipo, o total de equipamentos recebidos e a representatividade de cada tipo em relação ao total?

Consulta: [pergunta_lanzarini.sql](../pergunta_lanzarini.sql) | Plano: [pergunta_lanzarini.sqlplan](pergunta_lanzarini.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Scan | equipamento | ix_equipamento_tipo_ranking | - |
| Clustered Index Seek | tipo_equipamento | pk_tipo_equipamento | id_tipo_equipamento |

Operadores do plano: Compute Scalar, Nested Loops, Table Spool, Segment, Sort, Stream Aggregate, Index Scan, Clustered Index Seek.

## Pergunta 2

Quais são as 10 peças mais usadas nos reparos concluídos? Para cada uma, mostrar a categoria, quantas unidades foram usadas, em quantas ordens de serviço apareceu e quanto representa do total de peças usadas pela oficina.

Consulta: [pergunta_pecas.sql](../pergunta_pecas.sql) | Plano: [pergunta_pecas.sqlplan](pergunta_pecas.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Seek | ordem_servico | ix_os_status | status |
| Clustered Index Seek | os_peca | pk_os_peca | id_ordem_servico |
| Clustered Index Seek | peca | pk_peca | id_peca |
| Clustered Index Seek | categoria_peca | pk_categoria_peca | id_categoria_peca |

Operadores do plano: Compute Scalar, Top, Nested Loops, Stream Aggregate, Sort, Index Seek, Clustered Index Seek, Sequence Project, Segment.

## Pergunta 3

Qual o ranking dos técnicos ativos por faturamento em OS concluídas (mão de obra, peças, ticket médio, tempo médio e participação na receita), considerando os técnicos cujo faturamento médio por OS supera a média por OS concluída da oficina?

Consulta: [pergunta_rafael.sql](../pergunta_rafael.sql) | Plano: [pergunta_03.sqlplan](pergunta_03.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Seek | ordem_servico | ix_os_status | status |
| Clustered Index Seek | os_servico | pk_os_servico | id_ordem_servico |
| Clustered Index Seek | os_peca | pk_os_peca | id_ordem_servico |
| Index Seek | ordem_servico | ix_os_tecnico | id_tecnico (IS NOT NULL) |
| Clustered Index Seek | ordem_servico | pk_ordem_servico | id_ordem_servico |
| Clustered Index Seek | tecnico | pk_tecnico | id_tecnico |

Operadores do plano: Compute Scalar, Nested Loops, Stream Aggregate, Index Seek, Clustered Index Seek, Sequence Project, Segment, Sort.

## Pergunta 4

Em quais etapas do atendimento se concentram as ordens de serviço abertas há mais de sete dias? Para cada etapa, quantas ordens estão em aberto, qual percentual ultrapassou os sete dias e quais são as três ordens mais antigas que precisam ser verificadas primeiro?

Consulta: [pergunta_maria.sql](../pergunta_maria.sql) | Plano: [pergunta_maria.sqlplan](pergunta_maria.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Seek | ordem_servico | ix_os_status | status |

Operadores do plano: Compute Scalar, Sort, Nested Loops, Stream Aggregate, Index Seek, Filter, Sequence Project, Segment.

## Pergunta 5

Quais marcas de equipamento mais voltam para a oficina dentro do prazo de garantia? Para cada marca, mostrar quantas OS foram concluídas, quantas voltaram na garantia, a taxa de retorno, em quantos dias, em média, o equipamento voltou, o valor das OS de retorno e se a marca está acima da taxa média da oficina.

Consulta: [pergunta_gabrielL2.sql](../pergunta_gabrielL2.sql) | Plano: [pergunta_05.sqlplan](pergunta_05.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Clustered Index Scan | garantia | pk_garantia | - |
| Clustered Index Seek | ordem_servico | pk_ordem_servico | id_ordem_servico |
| Clustered Index Seek | equipamento | pk_equipamento | id_equipamento |
| Index Seek | ordem_servico | ix_os_equipamento | id_equipamento, dt_abertura |
| Clustered Index Seek | os_servico | pk_os_servico | id_ordem_servico |
| Clustered Index Seek | os_peca | pk_os_peca | id_ordem_servico |
| Clustered Index Seek | marca | pk_marca | id_marca |

Operadores do plano: Sort, Compute Scalar, Nested Loops, Table Spool, Segment, Stream Aggregate, Clustered Index Scan, Clustered Index Seek, Top, Index Seek.

## Pergunta 6

Quais peças estão abaixo do estoque mínimo, quanto é preciso comprar de cada uma, de qual fornecedor, por qual custo estimado (pelo preço cadastrado) e quantas já foram usadas?

Consulta: [pergunta_gabrielL.sql](../pergunta_gabrielL.sql) | Plano: [pergunta_06.sqlplan](pergunta_06.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Scan | peca | ix_peca_reposicao | - |
| Clustered Index Seek | fornecedor | pk_fornecedor | id_fornecedor |
| Index Seek | os_peca | ix_os_peca_peca | id_peca |

Operadores do plano: Compute Scalar, Nested Loops, Table Spool, Segment, Sort, Index Scan, Clustered Index Seek, Stream Aggregate, Index Seek.

## Pergunta 7

Quanto foi recebido em cada forma de pagamento (pix, cartão, dinheiro etc.) e quantos pagamentos foram feitos em cada uma? Considera somente os pagamentos confirmados (status 2).

Consulta: [pergunta_ramon.sql](../pergunta_ramon.sql) | Plano: [pergunta_ramon.sqlplan](pergunta_ramon.sqlplan)

| Operador | Tabela | Índice | Chave usada no seek |
| :--- | :--- | :--- | :--- |
| Index Scan | pagamento | ix_pagamento_forma | - |
| Clustered Index Seek | forma_pagamento | pk_forma_pagamento | id_forma_pagamento |
| Index Seek | pagamento | ix_pagamento_forma | id_forma_pagamento |

Operadores do plano: Sort, Compute Scalar, Nested Loops, Stream Aggregate, Index Scan, Clustered Index Seek, Index Seek.
