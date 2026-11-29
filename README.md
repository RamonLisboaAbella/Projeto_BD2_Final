## Projeto Sistema de Manutenção de Computadores - BD2

Este projeto consiste na criação do modelo físico de um banco de dados relacional em **SQL Server** para um **Sistema de Manutenção de Computadores** (ordens de serviço, clientes, equipamentos, técnicos, serviços, estoque de peças, fornecedores, pagamentos, histórico de status e garantias).

Além da modelagem e dos scripts DDL/DML, o projeto conta com uma aplicação desktop desenvolvida em **Python** com interface gráfica **Tkinter/ttk**, conectada ao SQL Server via **pyodbc** para cadastro, listagem, edição e exclusão das ordens de serviço (`ordem_servico`) e seus respectivos serviços (`os_servico`).

### Integrantes

Ramon Lisboa Abella - [RamonLisboaAbella](https://github.com/RamonLisboaAbella)<br>
Rafael Frassetto Pereira - [rafafrassetto](https://github.com/rafafrassetto)<br>
Gabriel Patricio Possamai Della - [GabrielPossamaiDella](https://github.com/GabrielPossamaiDella)<br>
gclanzarini - [gclanzarini](https://github.com/gclanzarini)<br>
Maria Luiza - [MariaLuizaCR](https://github.com/MariaLuizaCR) 

### Modelo Físico

Utilizamos a ferramenta de modelagem de dados [dbdiagram.io](https://dbdiagram.io/) para criação do modelo físico do banco de dados (17 tabelas, relacionamentos, constraints `PK`, `FK`, `CHECK` e `DEFAULT`).

Arquivo fonte: [modelo.dbml](modelo_fisico/modelo.dbml)<br>

![Modelo Físico](modelo_fisico/BD2.png)

### Dicionário de Dados

As informações sobre tabelas, colunas, tipos de dados, faixas de valores, nulidade, chaves e índices (`Clustered`, `NonClustered` e `Unique`) estão documentadas na planilha [dicionario_dados.xlsx](dicionario_dados/dicionario_dados.xlsx).

### Scripts SQL

Para este projeto foi utilizado o SGBD **Microsoft SQL Server**.

Abaixo seguem os scripts SQL organizados no repositório:

- [Tabelas (DDL — `00_criar_banco.sql` a `17_garantia.sql`)](scripts/ddl/tabelas)
- [DML e Objetos do Banco (`00_limpar_dados.sql`, `01_dml_tabelas_base.sql`, `99_validar_carga_constraints.sql` e `objetos_do_banco.sql`)](scripts/dml)
- [Objetos do Banco (`objetos_do_banco.sql`)](scripts/dml/objetos_do_banco.sql)

### Código Fonte do CRUD

Aplicação desktop com interface gráfica para cadastrar, listar, editar e excluir as **ordens de serviço** (tabela `ordem_servico`), com os serviços de cada OS (tabela `os_servico`) editados no mesmo formulário.

- Linguagem de programação Python 3
- Interface gráfica com Tkinter/ttk (biblioteca padrão do Python)
- Biblioteca `pyodbc` para conexão com o SQL Server
- Microsoft ODBC Driver 18 for SQL Server

### Passos para execução do CRUD

1. Criar e popular o banco no SQL Server executando os scripts da pasta [scripts](scripts) nesta ordem: as [tabelas](scripts/ddl/tabelas) (`00` a `17`) e os scripts de [DML](scripts/dml) (`00_limpar_dados.sql`, `01_dml_tabelas_base.sql`, `objetos_do_banco.sql` e `99_validar_carga_constraints.sql`).

2. Instalar o [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

3. Instalar as dependências dentro da pasta `crud`:
```bash
cd crud
pip install -r requirements.txt
```

4. Caso o SQL Server não esteja na instância padrão (`localhost`), informar o servidor antes de executar (exemplo no PowerShell):
```powershell
$env:BD_SERVIDOR = "localhost\SQLEXPRESS"
```

5. Executar a aplicação:
```bash
python main.py
```

Para abrir a interface sem banco de dados, utilizando dados de exemplo em memória:
```bash
python main.py --demo
```

Mais detalhes sobre variáveis de conexão, funções do backend e testes de persistência estão disponíveis em [crud/README.md](crud/README.md).

[Código Fonte](crud)

### Relatório Final

Os arquivos do relatório final ficam armazenados na pasta [relatorio-final](relatorio-final). *(Adicionar o link direto para o documento `.docx`/`.pdf` assim que for enviado para a pasta.)*

### Referências Bibliográficas

- Documentação oficial do [Microsoft SQL Server (T-SQL)](https://learn.microsoft.com/sql/t-sql/language-reference)
- Documentação do [Microsoft ODBC Driver for SQL Server](https://learn.microsoft.com/sql/connect/odbc/microsoft-odbc-driver-for-sql-server)
- Documentação da biblioteca [pyodbc](https://github.com/mkleehammer/pyodbc/wiki)
- Documentação do [Python 3 — Tkinter](https://docs.python.org/3/library/tkinter.html)
- Ferramenta de modelagem [dbdiagram.io](https://dbdiagram.io/)
