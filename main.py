from __future__ import annotations

import json
import random
import time
from datetime import datetime, timezone
from typing import Any

import requests

LOKI_URL = "http://212.193.162.115:3100/loki/api/v1/push"
JOB = "crypto-backend"
ASSETS = {
    "BTC": {"price": 67_250.00, "volatility": 0.0018},
    "ETH": {"price": 3_520.00, "volatility": 0.0025},
    "SOL": {"price": 148.00, "volatility": 0.0040},
    "TON": {"price": 6.80, "volatility": 0.0050},
}
CURRENCIES = ("USD", "USDT", "BTC", "ETH")


def send_log_to_loki(message: str, job: str = JOB, level: str = "INFO") -> None:
    """Send one JSON log line to Loki; report transport errors locally."""
    timestamp = str(time.time_ns())
    payload = {
        "streams": [
            {
                "stream": {"job": job, "level": level},
                "values": [[timestamp, message]],
            }
        ]
    }
    try:
        response = requests.post(LOKI_URL, json=payload, timeout=3)
        if response.status_code != 204:
            print(f"[LOKI] HTTP {response.status_code}: {response.text[:200]}")
    except requests.RequestException as exc:
        print(f"[LOKI] Не удалось отправить лог: {exc}")


def emit(event: str, level: str = "INFO", **fields: Any) -> None:
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "crypto-trading-api",
        "event": event,
        **fields,
    }
    send_log_to_loki(json.dumps(record, ensure_ascii=False), level=level)
    print(f"[{level}] {event}: {fields}", flush=True)


def simulate_price_update() -> None:
    symbol = random.choice(tuple(ASSETS))
    asset = ASSETS[symbol]
    change = random.gauss(0, asset["volatility"])
    new_price = max(0.01, asset["price"] * (1 + change))
    asset["price"] = new_price
    emit(
        "market.price_updated",
        "INFO",
        symbol=symbol,
        price=round(new_price, 4),
        change_percent=round(change * 100, 3),
    )


def simulate_trade() -> None:
    symbol = random.choice(tuple(ASSETS))
    side = random.choice(("buy", "sell"))
    quantity = round(random.uniform(0.001, 2.5), 6)
    price = ASSETS[symbol]["price"]
    emit(
        "trade.executed",
        "INFO",
        trade_id=f"tr_{random.randrange(10**8, 10**9)}",
        symbol=symbol,
        side=side,
        quantity=quantity,
        price=round(price, 4),
        total=round(quantity * price, 2),
    )


def simulate_balance_update() -> None:
    currency = random.choice(CURRENCIES)
    delta = random.uniform(-250, 1_000) if currency in ("USD", "USDT") else random.uniform(-0.2, 0.8)
    emit(
        "wallet.balance_updated",
        "INFO",
        user_id=f"usr_{random.randrange(1000, 9999)}",
        currency=currency,
        delta=round(delta, 6),
        balance=round(random.uniform(0.01, 50_000), 6),
    )


def simulate_order_failure(level: str) -> None:
    reasons = (
        "insufficient_balance",
        "price_out_of_protection_band",
        "order_size_below_minimum",
        "market_temporarily_unavailable",
    )
    event = "order.rejected" if level == "ERROR" else "matching_engine.fault"
    emit(
        event,
        level,
        order_id=f"ord_{random.randrange(10**8, 10**9)}",
        symbol=random.choice(tuple(ASSETS)),
        reason=random.choice(reasons),
    )


def simulate_event() -> None:
    # Exactly 60% of draws select INFO; the remaining 40% split evenly
    # between ERROR and CRITICAL.
    roll = random.random()
    if roll < 0.60:
        random.choice((simulate_price_update, simulate_trade, simulate_balance_update))()
    else:
        level = "ERROR" if random.random() < 0.5 else "CRITICAL"
        simulate_order_failure(level)


def main() -> None:
    print("Запущена криптосимуляция. Для остановки нажмите Ctrl+C.", flush=True)
    try:
        while True:
            simulate_event()
            time.sleep(random.uniform(1, 3))
    except KeyboardInterrupt:
        print("\nОстановка криптосимуляции по Ctrl+C.", flush=True)
        emit("service.stopped", "INFO", reason="keyboard_interrupt")


if __name__ == "__main__":
    main()
