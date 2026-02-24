from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user 



app = Flask(__name__)
app.config['SECRET_KEY'] = "minha_chave123" # Configura a URI do banco de dados para usar SQLite e criar um arquivo chamado "ecommerce.db" no diretório atual.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db' # Configura a URI do banco de dados para usar SQLite e criar um arquivo chamado "ecommerce.db" no diretório atual.


login_manager = LoginManager() # Cria uma instância do LoginManager, que é responsável por gerenciar a autenticação e o login dos usuários.
db = SQLAlchemy(app) # Cria uma instância do SQLAlchemy, associando-a ao aplicativo Flask para gerenciar o banco de dados.
login_manager.init_app(app) # Inicializa o LoginManager com o aplicativo Flask para habilitar a funcionalidade de autenticação e login.
login_manager.login_view = 'login' # Define a rota de login para redirecionar os usuários não autenticados quando tentarem acessar rotas protegidas.
CORS(app) # Habilita o Cross-Origin Resource Sharing (CORS) para permitir que o frontend acesse a API do backend mesmo que estejam em domínios diferentes.


# Modelagem
class User(db.Model, UserMixin): # o usermixin é uma classe fornecida pelo Flask-Login que adiciona funcionalidades de autenticação e gerenciamento de usuários ao modelo User.
    id = db.Column(db.Integer, primary_key=True) # Define a coluna "id" como chave primária do tipo inteiro.
    username = db.Column(db.String(80), unique=True, nullable=False) # Define a coluna "username" como uma string de até 150 caracteres, que deve ser única e não pode ser nula.
    password = db.Column(db.String(80), nullable=True) # Define a coluna "password" como uma string de até 150 caracteres. 
    cart = db.relationship('CartItem', backref='user', lazy=True) # Define um relacionamento entre o modelo User e o modelo CartItem, permitindo acessar os itens do carrinho de um usuário através do atributo "cart". O parâmetro backref='user' cria um atributo "user" em CartItem para acessar o usuário associado a cada item do carrinho. O parâmetro lazy=True indica que os itens do carrinho serão carregados sob demanda, ou seja, apenas quando forem acessados.

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True) # Define a coluna "id" como chave primária do tipo inteiro.
    name = db.Column(db.String(100), nullable=False) # Define a coluna "name" como uma string de até 100 caracteres, que não pode ser nula.
    price = db.Column(db.Float, nullable=False) # Define a coluna "price" como um número de ponto flutuante, que não pode ser nulo.
    description = db.Column(db.Text, nullable=True) # Define a coluna "description" como uma string de até 255 caracteres, que pode ser nula (opcional).

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True) # Define a coluna "id" como chave primária do tipo inteiro.
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False) # Define a coluna "user_id" como um inteiro que é uma chave estrangeira referenciando a tabela "user". Essa coluna não pode ser nula.
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False) # Define a coluna "product_id" como um inteiro que é uma chave estrangeira referenciando a tabela "product". Essa coluna não pode ser nula.

# Autenticação
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) # Busca um usuário no banco de dados usando o ID fornecido e retorna o objeto User correspondente. Essa função é usada pelo Flask-Login para carregar o usuário autenticado a partir do ID armazenado na sessão.

@app.route('/login', methods=["POST"])
def login():
    data = request.json

    user = User.query.filter_by(username=data['username']).first() # Busca um usuário no banco de dados com base no nome de usuário fornecido na requisição JSON.

    if user and data.get("password") == user.password: # Verifica se a senha fornecida na requisição JSON corresponde à senha armazenada no banco de dados para o usuário encontrado.
            login_user(user) # Usa a função login_user do Flask-Login para autenticar o usuário e iniciar uma sessão.
            return jsonify({"message": "Login bem-sucedido"}) # Retorna uma mensagem de sucesso se a autenticação for bem-sucedida.
    
    return jsonify({"error": "Credenciais inválidas"}), 401 # Retorna uma resposta JSON com um erro se as credenciais fornecidas forem inválidas (usuário não encontrado ou senha incorreta).
 



# Define uma rota para adicionar um produto, que aceita apenas requisições POST.
@app.route('/api/products/add', methods=['POST'])
@login_required # O decorador @login_required é usado para proteger a rota, garantindo que apenas usuários autenticados possam acessar essa funcionalidade de adicionar um produto.
def add_product():
    data = request.json
    if 'name' in data and 'price' in data: # Verifica se os campos "name" e "price" estão presentes nos dados recebidos na requisição JSON.
        product = Product(name=data['name'], price=data['price'], description=data.get('description', '')) # Cria um novo objeto Product usando os dados recebidos na requisição JSON.
        db.session.add(product) # Adiciona o novo produto à sessão do banco de dados
        db.session.commit() # Confirma as alterações no banco de dados
        return jsonify({"message": "Produto cadastrado com sucesso"}) # Retorna uma mensagem de sucesso após o produto ser adicionado ao banco de dados.
    return jsonify({'error': 'Campos "name" e "price" são obrigatórios.'}), 400 # Retorna uma resposta JSON com um erro e um status code 400 (Bad Request) se os campos "name" ou "price" estiverem ausentes na requisição JSON.


# Definindo uma rota para logout, que aceita apenas requisições POST.
@app.route('/logout', methods=["POST"])
@login_required
def logout():
    logout_user() # Usa a função logout_user do Flask-Login para encerrar a sessão do usuário autenticado.
    return jsonify({"message": "Logout bem-sucedido"}) # Retorna uma mensagem de sucesso após o logout ser realizado com sucesso.

# Define uma rota para excluir um produto, que aceita apenas requisições DELETE.
@app.route('/api/products/delete/<int:product_id>', methods=["DELETE"])
@login_required
def excluir_produto(product_id):
    product = Product.query.get(product_id) # Busca o produto no banco de dados usando o ID fornecido.
    if product: # Verifica se o produto existe no banco de dados.
            db.session.delete(product) # Exclui o produto da sessão do banco de dados.
            db.session.commit() # Confirma as alterações no banco de dados.
            return jsonify({"message": "Produto excluído com sucesso"}) # Retorna uma mensagem de sucesso após o produto ser excluído do banco de dados.
    return jsonify({'error': 'Produto não encontrado.'}), 404 # Retorna uma resposta JSON com um erro e um status code 404 (Not Found) se o produto não for encontrado no banco de dados.

# Define uma rota para obter os detalhes(EDITAR) de um produto, que aceita apenas requisições GET.
@app.route('/api/products/<int:product_id>', methods=["GET"])
def get_prorduct_details(product_id):
     product = Product.query.get(product_id) # Busca o produto no banco de dados usando o ID fornecido.
     if product:
          return jsonify({
               "id": product.id,
               "name": product.name,
               "price": product.price,
               "description": product.description
          })
     return jsonify({'error': 'Produto não encontrado.'}), 404 # Retorna uma resposta JSON com um erro e um status code 404 (Not Found) se o produto não for encontrado no banco de dados.


# Defini uma rota para atualizar um produto, que aceita apenas requisições PUT.
@app.route('/api/products/update/<int:product_id>', methods=["PUT"])
@login_required
def update_produto(product_id):
    product = Product.query.get(product_id) # Busca o produto no banco de dados usando o ID fornecido.
    if not product: # Verifica se o produto existe no banco de dados.
        return jsonify({'error': 'Produto não encontrado.'}), 404 # Retorna uma resposta JSON com um erro e um status code 404 (Not Found) se o produto não for encontrado no banco de dados.
    data = request.json
    if 'name' in data:
        product.name = data['name'] # Atualiza o nome do produto com o valor fornecido na requisição JSON.  
    if 'price' in data:
        product.price = data['price'] # Atualiza o preço do produto com o valor fornecido na requisição JSON.
    if 'description' in data:
        product.description = data['description'] # Atualiza a descrição do produto com o valor fornecido na requisição JSON.
    
    db.session.commit() # Confirma as alterações no banco de dados.
    return jsonify({"message": "Produto atualizado com sucesso"}) # Retorna uma mensagem de sucesso


# Define uma rota para obter a lista de todos os produtos, que aceita apenas requisições GET.
@app.route('/api/products', methods=["GET"])
def get_products():
    products = Product.query.all() # Busca todos os produtos no banco de dados.
    return jsonify([{
        "id": product.id,
        "name": product.name,
        "price": product.price,
        "description": product.description
    } for product in products]) # Retorna uma lista de produtos em formato JSON, onde cada produto é representado por um dicionário contendo seus detalhes (id, name, price e description).



# Checkout
@app.route('/api/cart/add/<int:product_id>', methods=["POST"])
@login_required
def add_to_cart(product_id):
    # usuario
    user = User.query.get(int(current_user.id)) # Obtém o usuário atualmente autenticado usando o ID armazenado na sessão.
    # produto
    product = Product.query.get(product_id) # Busca o produto no banco de dados usando o ID fornecido na URL.

    if user and product: # Verifica se o usuário e o produto existem no banco de dados.
        cart_item = CartItem(user_id=user.id, product_id=product.id) # Cria um novo item de carrinho associando o usuário e o produto.
        db.session.add(cart_item) # Adiciona o item de carrinho à sessão do banco de dados.
        db.session.commit() # Confirma as alterações no banco de dados.
        return jsonify({"message": "Produto adicionado ao carrinho"}) # Retorna uma mensagem de sucesso após o produto ser adicionado ao carrinho.

# rota para remover um produto do carrinho, que aceita apenas requisições DELETE.
@app.route('/api/cart/remove/<int:product_int>', methods=["DELETE"])
@login_required
def remove_from_cart(product_id):
    user = User.query.get(int(current_user.id)) # Obtém o usuário atualmente autenticado usando o ID armazenado na sessão.
    cart_item = CartItem.query.filter_by(user_id=user.id, product_id=product_id).first() # Busca o item de carrinho correspondente ao usuário e ao produto no banco de dados.

    if cart_item: # Verifica se o item de carrinho existe no banco de dados.
        db.session.delete(cart_item) # Exclui o item de carrinho da sessão do banco de dados.
        db.session.commit() # Confirma as alterações no banco de dados.
        return jsonify({"message": "Produto removido do carrinho"}) # Retorna uma mensagem de sucesso após o produto ser removido do carrinho.
    
    return jsonify({'error': 'Item não encontrado no carrinho.'}), 404 # Retorna uma resposta JSON com um erro e um status code 404 (Not Found) se o item de carrinho não for encontrado no banco de dados.


# Define uma rota para obter os itens do carrinho do usuário autenticado, que aceita apenas requisições GET.
@app.route('/api/cart', methods=["GET"])
@login_required
def get_cart_items():
    user = User.query.get(int(current_user.id)) # Obtém o usuário atualmente autenticado usando o ID armazenado na sessão.
    cart_items = CartItem.query.filter_by(user_id=user.id).all() # Busca todos os itens do carrinho do usuário no banco de dados.

    items = [] # Cria uma lista vazia para armazenar os itens do carrinho.
    for item in cart_items: # Itera sobre cada item do carrinho.
        product = Product.query.get(item.product_id) # Obtém o produto associado ao item de carrinho.
        items.append({ # Adiciona um dicionário com os detalhes do produto ao array de itens.
            "product_id": product.id,
            "name": product.name,
            "price": product.price,
            "description": product.description
        })

    return jsonify(items) # Retorna a lista de itens do carrinho em formato JSON.


@app.route('/api/cart/checkout', methods=["POST"])
@login_required
def checkout():
    user = User.query.get(int(current_user.id)) # Obtém o usuário atualmente autenticado usando o ID armazenado na sessão.
    cart_items = CartItem.query.filter_by(user_id=user.id).all() # Busca todos os itens do carrinho do usuário no banco de dados.

    if not cart_items: # Verifica se o carrinho está vazio.
        return jsonify({'error': 'O carrinho está vazio.'}), 400 # Retorna uma resposta JSON com um erro e um status code 400 (Bad Request) se o carrinho estiver vazio.

    total = sum(Product.query.get(item.product_id).price for item in cart_items) # Calcula o valor total da compra somando os preços dos produtos no carrinho.

    # Aqui você pode adicionar a lógica para processar o pagamento e finalizar a compra, como integração com um gateway de pagamento, envio de email de confirmação, etc.

    # Após o checkout, limpa o carrinho do usuário.
    for item in cart_items:
        db.session.delete(item) # Exclui cada item do carrinho da sessão do banco de dados.
    db.session.commit() # Confirma as alterações no banco de dados.

    return jsonify({"message": f"Compra finalizada com sucesso. Total: R${total:.2f}"}) # Retorna uma mensagem de sucesso com o valor total da compra.




if __name__ == '__main__':
    app.run(debug=True) # Inicia o servidor Flask em modo de depuração (debug mode) para facilitar o desenvolvimento e a identificação de erros.