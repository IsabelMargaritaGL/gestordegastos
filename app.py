import os
from datetime import datetime
from pathlib import Path

import mysql.connector
from flask import Flask, g, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).parent

DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', '127.0.0.1'),
    'port': int(os.getenv('MYSQL_PORT', '3306')),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'Nico5387.'),
    'database': os.getenv('MYSQL_DATABASE', 'GestorDeGastos'),
    'charset': 'utf8mb4',
}

app = Flask(__name__, static_folder='.', static_url_path='')

CONVERSION_RATES = {
    'CLP': 1,
    'USD': 850,
    'EUR': 950,
}

SCHEMA = '''
CREATE TABLE IF NOT EXISTS gastos (
    id VARCHAR(50) PRIMARY KEY,
    descripcion TEXT NOT NULL,
    categoria VARCHAR(100) NOT NULL,
    monto_base DOUBLE NOT NULL,
    fecha DATE NOT NULL
);
'''


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = mysql.connector.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            charset=DB_CONFIG['charset'],
            use_pure=True,
        )
        g._database = db
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


def init_db():
    connection = mysql.connector.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        charset=DB_CONFIG['charset'],
        use_pure=True,
    )
    cursor = connection.cursor()
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    connection.commit()
    cursor.close()
    connection.close()

    db = mysql.connector.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        charset=DB_CONFIG['charset'],
        use_pure=True,
    )
    cursor = db.cursor()
    cursor.execute(SCHEMA)
    db.commit()
    cursor.close()
    db.close()


@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'index.html')


@app.route('/styles.css')
def styles():
    return send_from_directory(BASE_DIR, 'styles.css')


@app.route('/api/config')
def config():
    return jsonify({
        'currencies': list(CONVERSION_RATES.keys()),
        'rates': CONVERSION_RATES,
    })


@app.route('/api/gastos', methods=['GET', 'POST'])
def gastos_api():
    db = get_db()
    if request.method == 'GET':
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT id, descripcion, categoria, monto_base, DATE_FORMAT(fecha, "%Y-%m-%d") AS fecha FROM gastos ORDER BY fecha')
        gastos = cursor.fetchall()
        cursor.close()
        return jsonify(gastos)

    payload = request.get_json() or {}
    descripcion = payload.get('descripcion', '').strip()
    categoria = payload.get('categoria', '').strip()
    monto_base = payload.get('monto_base')
    fecha = payload.get('fecha', '').strip()

    if not descripcion or not categoria or not fecha or monto_base is None:
        return jsonify({'error': 'Campos incompletos'}), 400

    try:
        monto_base = float(monto_base)
    except (TypeError, ValueError):
        return jsonify({'error': 'Monto inválido'}), 400

    gasto_id = f"{int(datetime.utcnow().timestamp() * 1000)}-{datetime.utcnow().microsecond}"
    cursor = db.cursor()
    cursor.execute(
        'INSERT INTO gastos (id, descripcion, categoria, monto_base, fecha) VALUES (%s, %s, %s, %s, %s)',
        (gasto_id, descripcion, categoria, monto_base, fecha),
    )
    db.commit()
    cursor.close()
    return jsonify({'id': gasto_id}), 201


@app.route('/api/gastos/<gasto_id>', methods=['DELETE'])
def eliminar_gasto(gasto_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('DELETE FROM gastos WHERE id = %s', (gasto_id,))
    db.commit()
    rowcount = cursor.rowcount
    cursor.close()
    if rowcount == 0:
        return jsonify({'error': 'Gasto no encontrado'}), 404
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
