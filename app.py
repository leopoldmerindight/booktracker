import os
import sqlite3
from flask import Flask
from dotenv import load_dotenv # <-- Importamos el cargador
from controller.routes import bp

# Cargar las variables de entorno desde el archivo .env
load_dotenv()

app = Flask(__name__, template_folder='views/templates', static_folder='views/static')

# Leemos las credenciales de forma segura desde el entorno
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'clave_por_defecto_segura')
app.config['GOOGLE_BOOKS_API_KEY'] = os.environ.get('GOOGLE_BOOKS_API_KEY')

app.register_blueprint(bp)

def init_db():
    if not os.path.exists('database.db'):
        conn = sqlite3.connect('database.db')
        schema_path = os.path.join('model', 'schema.sql')
        with open(schema_path, mode='r') as f:
            conn.cursor().executescript(f.read())
        conn.commit()
        conn.close()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)