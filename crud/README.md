# CRUD – Ordem de Serviço

Aplicação com interface gráfica para manipular as ordens de serviço do banco `manutencao_computadores` (issue #13).

- **Tabela do CRUD:** `ordem_servico`, com os serviços da OS (`os_servico`) editados no mesmo formulário (mestre-detalhe).
- **Tabelas de apoio (combos):** `equipamento`, `tecnico` e `servico` (o status é a coluna `ordem_servico.status`: 1 = aberta, 2 = em andamento, 3 = concluída).
- **Stack:** Python 3 + Tkinter/ttk (interface) + pyodbc (SQL Server).

## Estrutura

```
crud/
├── main.py             # ponto de entrada da interface (python main.py)
├── requirements.txt
├── README.md
├── backend/
│   ├── conexao.py       # configuração da conexão com o SQL Server
│   ├── os_dao.py        # SELECT, INSERT, UPDATE e DELETE (funções usadas pela interface)
│   ├── garantia_dao.py  # garantia da OS: aviso de retorno e registro da garantia
│   └── teste_os_dao.py  # teste de persistência das operações no banco
└── interface/
    ├── janela_principal.py  # listagem das OS, busca e botões Nova/Editar/Excluir
    ├── formulario_os.py     # formulário da OS e grade de serviços (mestre-detalhe)
    ├── combo_busca.py       # combo em que se digita parte do nome para filtrar
    ├── formato.py           # formatação de datas (dd/mm/aaaa) e valores (R$)
    ├── estilo.py            # cores, fontes e tema visual das telas
    └── backend_demo.py      # dados de exemplo em memória para o modo --demo
```

## Configuração

1. Criar e popular o banco no SQL Server (SSMS ou `sqlcmd`), executando os scripts da pasta `scripts/` **nesta ordem** (por causa das chaves estrangeiras):
   1. `ddl/tabelas/00_criar_banco.sql` até `ddl/tabelas/16_garantia.sql`, em ordem numérica
   2. os arquivos de `ddl/indices/`, `ddl/funcoes/`, `ddl/procedimentos-armazenados/` e `ddl/gatilhos/`
   3. `dml/00_limpar_dados.sql`
   4. `dml/01_dml_todas_tabelas.sql`
2. Instalar o driver ODBC do SQL Server (recomendado: [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server)).
3. Instalar as dependências (dentro da pasta `crud`):

   ```bash
   pip install -r requirements.txt
   ```

4. Configurar a conexão por variáveis de ambiente (todas opcionais):

   | Variável | Padrão | Descrição |
   | :--- | :--- | :--- |
   | `BD_SERVIDOR` | `localhost` | Servidor/instância (ex.: `localhost\SQLEXPRESS`, `(localdb)\MSSQLLocalDB`) |
   | `BD_BANCO` | `manutencao_computadores` | Nome do banco |
   | `BD_USUARIO` / `BD_SENHA` | vazio | Usuário SQL; se vazio, usa a autenticação do Windows |
   | `BD_DRIVER` | automático | Driver ODBC (escolhe o mais novo instalado) |

   Exemplo no PowerShell: `$env:BD_SERVIDOR = "localhost\SQLEXPRESS"`

## Interface gráfica

A tela é feita com Tkinter/ttk e é executada **de dentro da pasta `crud`**:

```bash
python main.py
```

Ela mostra a listagem das ordens de serviço (nº, cliente, equipamento, técnico, status, abertura, conclusão e total em R$), com campo de busca e os botões **Nova OS**, **Editar** e **Excluir**. O formulário edita a OS junto com os seus serviços (`os_servico`) no mesmo lugar. A busca filtra enquanto se digita e clicar no título de uma coluna ordena a lista.

Nos campos **Equipamento**, **Técnico** e **Serviço** dá para digitar parte do texto (cliente, marca, modelo, número de série, técnico ou serviço, sem precisar de acentos): enquanto se digita, as opções que combinam aparecem logo abaixo do campo. Setas para cima/baixo andam pelas sugestões, Enter ou clique escolhe e Esc fecha a lista.

### Garantia

- **Coluna Garantia na lista:** mostra `Retorno da OS nº X` quando a OS é um retorno (linha destacada) e `Até dd/mm/aaaa` ou `Vencida` para as OS que deram garantia.
- **Aviso de retorno:** ao escolher o equipamento na Nova OS, se ele ainda estiver na garantia de outra OS aparece um aviso com a OS de origem, a validade e a cobertura. Na edição, o aviso indica se a OS é um retorno de garantia.
- **Registrar garantia:** na edição de uma OS **Concluída** e com data de conclusão, a linha *Garantia* permite registrar, alterar ou remover a garantia (prazo de 1 a 365 dias e cobertura). A garantia começa na data de conclusão da OS.

Regra de retorno: o mesmo equipamento abre uma nova OS depois da conclusão de outra OS e dentro do prazo da garantia dela (a mesma regra da pergunta 5).

Para testar a tela **sem banco de dados**, use o modo de demonstração, que usa dados de exemplo em memória:

```bash
python main.py --demo
```

## Teste do backend

Executa INSERT, SELECT, UPDATE e DELETE no banco e confere se cada alteração foi gravada:

```bash
python -m backend.teste_os_dao
```

## Funções do backend (`backend/os_dao.py`)

| Função | Operação |
| :--- | :--- |
| `listar_ordens()` | SELECT com JOIN: OS, cliente, equipamento, técnico, status, abertura, conclusão e total (serviços + peças) |
| `obter_ordem(id_ordem_servico)` | SELECT da OS + lista `itens` com os serviços; retorna `None` se não existir |
| `inserir_ordem(id_equipamento, id_tecnico, id_status_os, defeito_relatado, itens)` | INSERT da OS e dos serviços em uma transação; retorna o id criado |
| `atualizar_ordem(id_ordem_servico, id_equipamento, id_tecnico, id_status_os, defeito_relatado, dt_conclusao, itens)` | UPDATE da OS e regravação dos serviços em uma transação |
| `excluir_ordem(id_ordem_servico)` | DELETE dos serviços, peças, histórico e da OS; bloqueia se houver pagamento ou garantia |
| `listar_equipamentos()`, `listar_tecnicos()`, `listar_status()`, `listar_servicos()` | SELECTs para os combos (técnicos: somente ativos) |

- `itens` = lista de `{"id_servico": int, "quantidade": int, "valor_cobrado": Decimal | str | float}`; o total do item é `quantidade x valor_cobrado`.
- `id_tecnico` é opcional; com `id_status_os=None` na inserção vale o DEFAULT da tabela (1 = Aberta); `dt_conclusao` aceita `datetime`, `date`, texto `AAAA-MM-DD [HH:MM]` ou `None`.
- Em caso de dado inválido ou erro do banco, as funções lançam `ErroOrdemServico` com uma mensagem pronta para mostrar na tela (ex.: `messagebox.showerror("Erro", str(erro))`).

## Funções de garantia (`backend/garantia_dao.py`)

| Função | Operação |
| :--- | :--- |
| `garantia_ativa(id_equipamento, data_referencia, ignorar_os)` | SELECT da garantia de outra OS do equipamento que cobre a data (padrão: agora); `None` se não houver |
| `listar_retornos()` | SELECT com CROSS APPLY: `{id da OS de retorno: id da OS que deu a garantia}` |
| `listar_garantias()` | SELECT: `{id da OS: data final da garantia}` |
| `obter_garantia(id_ordem_servico)` | SELECT da garantia da OS; `None` se não houver |
| `salvar_garantia(id_ordem_servico, prazo_dias, cobertura)` | INSERT ou UPDATE da garantia (só para OS concluída; início = data de conclusão) |
| `remover_garantia(id_ordem_servico)` | DELETE da garantia da OS |
