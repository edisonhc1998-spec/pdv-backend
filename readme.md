# PDV - Sistema de Ponto de Venda (Back-end)

API desenvolvida em Python com Flask para gerenciar produtos e vendas de um ponto de venda simples.

---

## Sobre o projeto

Este sistema foi desenvolvido como MVP (Minimum Viable Product) de um PDV (Ponto de Venda).
A API permite cadastrar produtos, controlar estoque e registrar vendas com múltiplos itens.

---

## Tecnologias utilizadas

- Python 3
- Flask
- Flask-RestX (Swagger)
- Flask-CORS
- SQLite (banco de dados)

---

## Estrutura do projeto
pdv-backend/
├── app.py       → código principal da API
└── pdv.db       → banco de dados (criado automaticamente)

---

## Como instalar e rodar

### 1. Certifique-se de ter o Python instalado
python --version

### 2. Instale as dependências
pip install flask flask-restx flask-cors
ou
python -m pip install flask flask-restx flask-cors

### 3. Rode o servidor
python app.py

### 4. Acesse a documentação Swagger

Abra o navegador e acesse:
http://127.0.0.1:5000/swagger

---

## Rotas disponíveis

| Método | Rota | Descrição |
|---|---|---|
| GET | /produtos/ | Lista todos os produtos |
| POST | /produtos/ | Cadastra um novo produto |
| GET | /produtos/{id} | Busca um produto pelo ID |
| DELETE | /produtos/{id} | Remove um produto pelo ID |
| GET | /vendas/ | Lista todas as vendas |
| POST | /vendas/ | Registra uma nova venda |
| GET | /vendas/{id} | Busca os detalhes de uma venda |

---

## Banco de dados

O banco de dados SQLite é criado automaticamente ao rodar o servidor pela primeira vez.
Três tabelas são criadas:

- **produtos** → armazena os produtos cadastrados
- **vendas** → registra cada venda realizada
- **itens_venda** → detalha os produtos de cada venda
