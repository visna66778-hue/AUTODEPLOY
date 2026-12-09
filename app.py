import os
import platform
import time

import requests
from flask import Flask, jsonify, request

LOKI_URL = "http://212.193.162.115:3100/loki/api/v1/push"

app = Flask(__name__)


def send_log_to_loki(message, job="crypto-backend", level="INFO"):
    timestamp = str(int(time.time() * 1000000000))
    payload = {
        "streams": [{
            "stream": {
                "job": job,
                "level": level,
                "service": "crypto-backend",
            },
            "values": [[timestamp, message]],
        }]
    }
    try:
        requests.post(LOKI_URL, json=payload, timeout=2)
    except requests.RequestException as exc:
        print(f"Не удалось отправить лог в Loki: {exc}")


@app.route('/')
def index():
    """Главная страница API"""
    send_log_to_loki("Главная страница с информацией о контейнере", "app", "INFO")
    return jsonify({
        'status': 'ok',
        'message': 'Flask backend is running'
    }), 200


@app.route('/health')
def health():
    """Проверка работоспособности сервиса для Docker Healthcheck"""
    send_log_to_loki("Был запрошен здоровье приложения", "app", "INFO")
    return jsonify({
        'status': 'healthy'
    }), 200


@app.route('/info')
def info():
    """Информация о системе"""
    send_log_to_loki("Был запрошен информацию о системе", "app", "INFO")
    return jsonify({
        'app': 'Flask Desk API',
        'framework': f'Flask {Flask.__version__}' if hasattr(Flask, '__version__') else 'Flask',
        'python': platform.python_version(),
    }), 200


@app.route('/hello')
@app.route('/hello/<name>')
def hello(name='World'):
    """Приветствие"""
    send_log_to_loki("Был запрошен приветствие", "app", "INFO")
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
        send_log_to_loki("Ошибка валидации запроса: POST /calculate", "app", "ERROR")
        return jsonify({'error': 'Invalid parameters'}), 400

    if operation == 'add':
        result = a + b
    elif operation == 'subtract':
        result = a - b
    elif operation == 'multiply':
        result = a * b
    else:
        if b == 0:
            send_log_to_loki("Ошибка деления на ноль: POST /calculate", "app", "ERROR")
            return jsonify({'error': 'Division by zero'}), 400
        result = a / b

    send_log_to_loki("Был запрошен расчет операции", "app", "INFO")
    return jsonify({'result': result}), 200


@app.route('/add/<int:a>/<int:b>')
@app.route('/calc/<int:a>/<int:b>')
def add(a, b):
    """Сложение двух чисел"""
    send_log_to_loki("Был запрошен результат сложения двух чисел", "app", "INFO")
    return jsonify({
        'result': a + b
    }), 200


@app.route('/subtract/<int:a>/<int:b>')
def subtract(a, b):
    """Вычитание двух чисел"""
    send_log_to_loki("Был запрошен результат вычитания двух чисел", "app", "INFO")
    return jsonify({
        'result': a - b
    }), 200


@app.route('/multiply/<int:a>/<int:b>')
def multiply(a, b):
    """Умножение двух чисел"""
    send_log_to_loki("Был запрошен результат умножения двух чисел", "app", "INFO")
    return jsonify({
        'result': a * b
    }), 200


@app.route('/divide/<int:a>/<int:b>')
def divide(a, b):
    """Деление двух чисел"""
    if b == 0:
        send_log_to_loki("Ошибка деления на ноль при делении двух чисел", "app", "ERROR")
        return jsonify({'error': 'Division by zero'}), 400
    send_log_to_loki("Был запрошен результат деления двух чисел", "app", "INFO")
    return jsonify({
        'result': a / b
    }), 200


if __name__ == '__main__':
    send_log_to_loki("Приложение успешно запущено в Docker контейнере!", "app", "INFO")
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))