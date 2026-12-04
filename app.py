import os
import platform
from flask import Flask, jsonify, request

app = Flask(__name__)


@app.route('/')
def index():
    """Главная страница API"""
    return jsonify({
        'status': 'ok',
        'message': 'Flask backend is running'
    }), 200


@app.route('/health')
def health():
    """Проверка работоспособности сервиса для Docker Healthcheck"""
    return jsonify({
        'status': 'healthy'
    }), 200


@app.route('/info')
def info():
    return jsonify({
        'app': 'Flask Desk API',
        'framework': f'Flask {Flask.__version__}' if hasattr(Flask, '__version__') else 'Flask',
        'python': platform.python_version(),
    }), 200


@app.route('/hello')
@app.route('/hello/<name>')
def hello(name='World'):
    """Приветствие"""
    return jsonify({
        'message': f'Hello, {name}!'
    }), 200


@app.route('/calculate', methods=['POST'])
def calculate():
    """Вычисление операции из JSON-запроса"""
    data = request.get_json(silent=True) or {}
    a = data.get('a')
    b = data.get('b')
    operation = data.get('operation')

    if a is None or b is None or operation not in ('add', 'subtract', 'multiply', 'divide'):
        return jsonify({'error': 'Invalid parameters'}), 400

    if operation == 'add':
        result = a + b
    elif operation == 'subtract':
        result = a - b
    elif operation == 'multiply':
        result = a * b
    else:
        if b == 0:
            return jsonify({'error': 'Division by zero'}), 400
        result = a / b

    return jsonify({'result': result}), 200


@app.route('/add/<int:a>/<int:b>')
@app.route('/calc/<int:a>/<int:b>')
def add(a, b):
    """Сложение двух чисел"""
    return jsonify({
        'result': a + b
    }), 200


@app.route('/subtract/<int:a>/<int:b>')
def subtract(a, b):
    """Вычитание двух чисел"""
    return jsonify({
        'result': a - b
    }), 200


@app.route('/multiply/<int:a>/<int:b>')
def multiply(a, b):
    """Умножение двух чисел"""
    return jsonify({
        'result': a * b
    }), 200


@app.route('/divide/<int:a>/<int:b>')
def divide(a, b):
    """Деление двух чисел"""
    if b == 0:
        return jsonify({'error': 'Division by zero'}), 400
    return jsonify({
        'result': a / b
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))
