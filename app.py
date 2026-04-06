# ============================================================
# IMPORTAÇÕES
# Aqui dizemos ao Python quais ferramentas vamos usar
# ============================================================

from flask import Flask, request
# Flask: é o framework que transforma nosso código numa API web
# request: permite ler os dados que chegam nas requisições (ex: JSON enviado pelo front)

from flask_restx import Api, Resource, fields
# Api: cria a documentação automática Swagger
# Resource: é a classe base para criar nossas rotas
# fields: define o formato dos dados esperados em cada rota

from flask_cors import CORS
# CORS: resolve o bloqueio do navegador quando o front tenta falar com a API
# Sem isso, o navegador bloqueia a comunicação por segurança

import sqlite3
# sqlite3: biblioteca nativa do Python para usar banco de dados SQLite
# Não precisa instalar nada extra — já vem com o Python!

from datetime import datetime
# datetime: usamos para registrar a data e hora exata de cada venda


# ============================================================
# CRIAÇÃO DO SERVIDOR FLASK
# ============================================================

app = Flask(__name__)
# Cria o servidor web. O __name__ diz ao Flask em qual arquivo ele está rodando.

CORS(app)
# Libera o acesso da API para qualquer origem (ex: nosso index.html)
# Sem essa linha, o navegador bloquearia as chamadas do front-end


# ============================================================
# CONFIGURAÇÃO DO SWAGGER
# O Swagger é uma página de documentação automática da API
# Fica disponível em: http://127.0.0.1:5000/swagger
# ============================================================

api = Api(
    app,
    doc='/swagger',         # endereço onde a documentação vai aparecer
    title='PDV - API',      # título que aparece no Swagger
    description='API do sistema de Ponto de Venda'  # descrição geral
)


# ============================================================
# CONEXÃO COM O BANCO DE DADOS
# ============================================================

def get_db():
    # Essa função abre a conexão com o banco de dados SQLite
    # O arquivo pdv.db é criado automaticamente na primeira vez que rodar
    conn = sqlite3.connect('pdv.db')
    return conn  # retorna a conexão para ser usada em outras funções


# ============================================================
# CRIAÇÃO DAS TABELAS DO BANCO
# Essa função roda uma vez ao iniciar o sistema
# O "IF NOT EXISTS" garante que não vai recriar se já existir
# ============================================================

def init_db():
    conn = get_db()        # abre a conexão com o banco
    cursor = conn.cursor() # o cursor é como um controle remoto do banco — executa os comandos SQL

    # TABELA DE PRODUTOS
    # Armazena todos os produtos que o PDV pode vender
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            nome    TEXT    NOT NULL,
            preco   REAL    NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0
        )
    """)
    # id: número único gerado automaticamente para cada produto
    # nome: nome do produto (obrigatório)
    # preco: preço do produto (obrigatório)
    # estoque: quantidade disponível (começa com 0 se não informado)

    # TABELA DE VENDAS
    # Cada linha representa uma venda realizada
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora  TEXT NOT NULL,
            total      REAL NOT NULL DEFAULT 0.0
        )
    """)
    # id: número único da venda
    # data_hora: momento em que a venda foi feita
    # total: valor total da venda (soma de todos os itens)

    # TABELA DE ITENS DA VENDA
    # Detalha quais produtos foram vendidos em cada venda
    # Uma venda pode ter vários itens
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens_venda (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id    INTEGER NOT NULL,
            produto_id  INTEGER NOT NULL,
            quantidade  INTEGER NOT NULL,
            preco_unit  REAL    NOT NULL,
            FOREIGN KEY (venda_id)   REFERENCES vendas(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    """)
    # venda_id: qual venda este item pertence (ligação com tabela vendas)
    # produto_id: qual produto foi vendido (ligação com tabela produtos)
    # quantidade: quantas unidades foram vendidas
    # preco_unit: preço do produto no momento da venda (guardamos para histórico)
    # FOREIGN KEY: garante que não existe item sem venda ou produto cadastrado

    conn.commit()  # salva todas as alterações no banco
    conn.close()   # fecha a conexão — boa prática sempre fechar quando terminar

# Chama a função para criar as tabelas assim que o sistema iniciar
init_db()


# ============================================================
# NAMESPACES
# Organizam as rotas em grupos no Swagger
# Produtos ficam separados de Vendas para ficar mais organizado
# ============================================================

ns_produtos = api.namespace('produtos', description='Operações com produtos')
ns_vendas   = api.namespace('vendas',   description='Operações com vendas')


# ============================================================
# MODELOS
# Ensinam ao Swagger qual é o formato dos dados esperados
# Isso faz aparecer o campo editável no "Try it out" do Swagger
# ============================================================

# Modelo para cadastrar um produto
produto_model = ns_produtos.model('Produto', {
    'nome':    fields.String(required=True,  description='Nome do produto',        example='Coca-Cola 2L'),
    'preco':   fields.Float(required=True,   description='Preço do produto',       example=8.50),
    'estoque': fields.Integer(required=False, description='Quantidade em estoque', example=50)
})

# Modelo para cada item dentro de uma venda
item_model = ns_vendas.model('Item', {
    'produto_id': fields.Integer(required=True, description='ID do produto',     example=1),
    'quantidade': fields.Integer(required=True, description='Quantidade vendida', example=2)
})

# Modelo para registrar uma venda (contém uma lista de itens)
venda_model = ns_vendas.model('Venda', {
    'itens': fields.List(fields.Nested(item_model), required=True, description='Lista de itens da venda')
})
# fields.List: indica que esperamos uma lista
# fields.Nested: indica que cada item da lista segue o formato do item_model


# ============================================================
# ROTA 1 — GET e POST /produtos/
# Lista todos os produtos ou cadastra um novo
# ============================================================

@ns_produtos.route('/')
class Produtos(Resource):

    def get(self):
        """Lista todos os produtos cadastrados"""
        # Abre conexão com o banco
        conn = get_db()
        cursor = conn.cursor()

        # Busca todos os produtos na tabela
        cursor.execute("SELECT id, nome, preco, estoque FROM produtos")
        rows = cursor.fetchall()  # fetchall() retorna uma lista com todos os resultados
        conn.close()

        # Converte cada linha do banco em um dicionário
        # O front-end vai receber uma lista de dicionários no formato JSON
        produtos = []
        for row in rows:
            produtos.append({
                "id":      row[0],  # primeira coluna = id
                "nome":    row[1],  # segunda coluna = nome
                "preco":   row[2],  # terceira coluna = preco
                "estoque": row[3]   # quarta coluna = estoque
            })

        return produtos, 200
        # 200 = código HTTP que significa "OK, tudo certo"

    @ns_produtos.expect(produto_model)
    def post(self):
        """Cadastra um novo produto"""
        dados = request.json
        # request.json lê os dados enviados pelo front no formato JSON

        # Validação: verifica se os campos obrigatórios foram enviados
        if not dados or 'nome' not in dados or 'preco' not in dados:
            return {"erro": "Campos 'nome' e 'preco' são obrigatórios"}, 400
            # 400 = código HTTP que significa "dados inválidos enviados pelo cliente"

        conn = get_db()
        cursor = conn.cursor()

        # Insere o novo produto no banco
        cursor.execute(
            "INSERT INTO produtos (nome, preco, estoque) VALUES (?, ?, ?)",
            (dados['nome'], dados['preco'], dados.get('estoque', 0))
            # Os ? são substituídos pelos valores — isso evita ataques de SQL Injection
            # dados.get('estoque', 0) = se estoque não for enviado, usa 0 como padrão
        )

        conn.commit()  # salva no banco
        conn.close()

        return {"mensagem": "Produto cadastrado com sucesso!"}, 201
        # 201 = código HTTP que significa "criado com sucesso"


# ============================================================
# ROTA 2 — GET e DELETE /produtos/<id>
# Busca ou deleta um produto específico pelo ID
# ============================================================

@ns_produtos.route('/<int:id>')
class ProdutoPorId(Resource):
    # <int:id> significa que o ID vem na URL, ex: /produtos/1
    # int: garante que só aceita números inteiros

    def get(self, id):
        """Busca um produto pelo ID"""
        conn = get_db()
        cursor = conn.cursor()

        # Busca apenas o produto com o ID informado
        cursor.execute("SELECT id, nome, preco, estoque FROM produtos WHERE id = ?", (id,))
        row = cursor.fetchone()  # fetchone() retorna só um resultado (ou None se não achar)
        conn.close()

        # Se não encontrou, retorna erro 404
        if row is None:
            return {"erro": "Produto não encontrado"}, 404
            # 404 = código HTTP que significa "não encontrado"

        return {"id": row[0], "nome": row[1], "preco": row[2], "estoque": row[3]}, 200

    def delete(self, id):
        """Deleta um produto pelo ID"""
        conn = get_db()
        cursor = conn.cursor()

        # Remove o produto com o ID informado
        cursor.execute("DELETE FROM produtos WHERE id = ?", (id,))

        conn.commit()
        conn.close()

        return {"mensagem": "Produto removido com sucesso!"}, 200


# ============================================================
# ROTA 3 — GET e POST /vendas/
# Lista todas as vendas ou registra uma nova venda
# ============================================================

@ns_vendas.route('/')
class Vendas(Resource):

    def get(self):
        """Lista todas as vendas realizadas"""
        conn = get_db()
        cursor = conn.cursor()

        # Busca todas as vendas, da mais recente para a mais antiga
        cursor.execute("SELECT id, data_hora, total FROM vendas ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()

        vendas = []
        for row in rows:
            vendas.append({
                "id":        row[0],
                "data_hora": row[1],
                "total":     row[2]
            })

        return vendas, 200

    @ns_vendas.expect(venda_model)
    def post(self):
        """Registra uma nova venda com seus itens"""
        dados = request.json

        # Verifica se a lista de itens foi enviada
        if not dados or 'itens' not in dados:
            return {"erro": "Envie uma lista de 'itens'"}, 400

        conn = get_db()
        cursor = conn.cursor()

        # Registra a data e hora atual no formato brasileiro
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        # Ex: "06/04/2026 14:30:00"

        # Cria o registro da venda com total zerado por enquanto
        cursor.execute("INSERT INTO vendas (data_hora, total) VALUES (?, ?)", (data_hora, 0))
        venda_id = cursor.lastrowid
        # lastrowid retorna o ID gerado automaticamente para essa venda

        total = 0.0  # acumulador do valor total da venda

        # Percorre cada item da lista enviada pelo front
        for item in dados['itens']:
            produto_id = item['produto_id']
            quantidade = item['quantidade']

            # Busca o preço e estoque atual do produto
            cursor.execute("SELECT preco, estoque FROM produtos WHERE id = ?", (produto_id,))
            produto = cursor.fetchone()

            # Se o produto não existir, cancela tudo
            if produto is None:
                conn.close()
                return {"erro": f"Produto ID {produto_id} não encontrado"}, 404

            preco_unit = produto[0]  # preço do produto
            estoque    = produto[1]  # estoque atual

            # Verifica se tem estoque suficiente
            if estoque < quantidade:
                conn.close()
                return {"erro": f"Estoque insuficiente para o produto ID {produto_id}"}, 400

            # Insere o item na tabela itens_venda
            cursor.execute(
                "INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unit) VALUES (?, ?, ?, ?)",
                (venda_id, produto_id, quantidade, preco_unit)
            )

            # Desconta a quantidade vendida do estoque
            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (quantidade, produto_id)
            )

            # Soma ao total da venda
            total += preco_unit * quantidade

        # Atualiza o total da venda no banco
        cursor.execute("UPDATE vendas SET total = ? WHERE id = ?", (total, venda_id))

        conn.commit()
        conn.close()

        return {
            "mensagem": "Venda registrada com sucesso!",
            "venda_id": venda_id,
            "total":    total
        }, 201


# ============================================================
# ROTA 4 — GET /vendas/<id>
# Busca os detalhes completos de uma venda específica
# ============================================================

@ns_vendas.route('/<int:id>')
class VendaPorId(Resource):

    def get(self, id):
        """Busca os detalhes de uma venda com seus produtos"""
        conn = get_db()
        cursor = conn.cursor()

        # Busca os dados gerais da venda
        cursor.execute("SELECT id, data_hora, total FROM vendas WHERE id = ?", (id,))
        venda = cursor.fetchone()

        if venda is None:
            conn.close()
            return {"erro": "Venda não encontrada"}, 404

        # JOIN une duas tabelas para buscar o nome do produto junto com os itens
        # Sem o JOIN, teríamos só o produto_id, não o nome
        cursor.execute("""
            SELECT p.nome, iv.quantidade, iv.preco_unit
            FROM itens_venda iv
            JOIN produtos p ON p.id = iv.produto_id
            WHERE iv.venda_id = ?
        """, (id,))
        itens = cursor.fetchall()
        conn.close()

        # Monta a resposta completa com todos os dados da venda
        return {
            "id":        venda[0],
            "data_hora": venda[1],
            "total":     venda[2],
            "itens": [
                {
                    "produto":    i[0],
                    "quantidade": i[1],
                    "preco_unit": i[2],
                    "subtotal":   i[1] * i[2]  # quantidade x preço = subtotal do item
                }
                for i in itens
                # Isso é um "list comprehension" — forma compacta de criar listas em Python
            ]
        }, 200


# ============================================================
# INICIAR O SERVIDOR
# ============================================================

if __name__ == '__main__':
    # Esse bloco só roda quando executamos "python app.py" diretamente
    # debug=True faz o servidor reiniciar automaticamente ao salvar o arquivo
    app.run(debug=True)