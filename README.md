# Projeto_BD2_Final

### Código Fonte do CRUD

Aplicação com interface gráfica para cadastrar, listar, editar e excluir as **ordens de serviço** (tabela `ordem_servico`), com os serviços de cada OS (tabela `os_servico`) editados no mesmo formulário.

- Linguagem de programação Python 3
- Interface gráfica com Tkinter/ttk (biblioteca padrão do Python)
- Biblioteca pyodbc para conexão com o SQL Server
- Microsoft ODBC Driver 18 for SQL Server

### Passos para execução do CRUD

1. Criar e popular o banco no SQL Server, executando os scripts da pasta [scripts](scripts/) nesta ordem: as [tabelas](scripts/ddl/tabelas) (00 a 17), os [índices](scripts/ddl/indices) e os scripts de [DML](scripts/dml) (primeiro o `00_limpar_dados.sql` e depois a carga dos dados de exemplo).

2. Instalar o [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server).

3. Instalar as dependências, dentro da pasta `crud`:
```
cd crud
pip install -r requirements.txt
```

4. Se o SQL Server não for a instância padrão (`localhost`), informar o servidor antes de executar (exemplo no PowerShell):
```
$env:BD_SERVIDOR = "localhost\SQLEXPRESS"
```

5. Executar a aplicação:
```
python main.py
```

Para abrir a tela sem banco de dados, com dados de exemplo em memória: `python main.py --demo`

Mais detalhes (variáveis de conexão, funções do backend e teste de persistência) em [crud/README.md](crud/README.md).

[Código Fonte](crud/)
