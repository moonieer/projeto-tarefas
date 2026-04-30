from flask import Flask
from db import criar_tabela
from routes.tarefas import tarefas_bp

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

app.register_blueprint(tarefas_bp)

criar_tabela()

if __name__ == "__main__":
    app.run(debug=True)