"""Integration smoke test for Jackpot Casino (SQLAlchemy async + dev auth).

Run from src/backend:
    .venv\\Scripts\\python.exe smoke_test.py
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import urllib.parse
from pathlib import Path

DB_PATH = Path("./test_jackpot.db")
if DB_PATH.exists():
    DB_PATH.unlink()

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_jackpot.db"
os.environ["DEV_BYPASS_TOKEN"] = "test-dev-token"
os.environ["TELEGRAM_BOT_TOKEN"] = "12345:test-bot-token"
os.environ["CASE_COOLDOWN_SECONDS"] = "10"
os.environ["CASES_ENABLED"] = "1"
os.environ.pop("VERCEL", None)
os.environ["NODE_ENV"] = "development"

from fastapi.testclient import TestClient  # noqa: E402

import app.config as config  # noqa: E402
import app.security as security  # noqa: E402
import app.api.games as games_module  # noqa: E402
import app.api.admin as admin_module  # noqa: E402
import app.api.users as users_module  # noqa: E402
from app.main import app  # noqa: E402

# No live Telegram traffic during tests.
async def fake_send_message(*args, **kwargs) -> bool:
    return True


async def fake_notify_admins(*args, **kwargs) -> bool:
    return True


async def fake_send_invoice(chat_id: int, amount: int, payload: str) -> bool:
    return True


admin_module.send_message = fake_send_message
users_module.notify_admins = fake_notify_admins
users_module.send_stars_invoice = fake_send_invoice

DEV_HEADERS = {"X-Dev-Token": "test-dev-token", "X-Dev-User-Id": "1"}
ADMIN_HEADERS = {"X-Dev-Token": "test-dev-token", "X-Dev-User-Id": "87"}


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def init_data_for(user_id: int, token: str = "12345:test-bot-token") -> str:
    params = {
        "auth_date": str(int(time.time())),
        "query_id": "AAH-test",
        "user": json.dumps(
            {"id": user_id, "first_name": "Tester", "username": "tester"},
            separators=(",", ":"),
        ),
    }
    data_check = "\n".join(f"{key}={value}" for key, value in sorted(params.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    digest = hmac.new(secret, data_check.encode(), hashlib.sha256).hexdigest()
    return urllib.parse.urlencode({**params, "hash": digest})


def run(client: TestClient) -> None:
    # --- dev auth / profile -------------------------------------------------
    response = client.get("/api/me", headers=DEV_HEADERS)
    check(response.status_code == 200, response.text)
    me = response.json()
    check(me["id"] == 1, "dev user id mismatch")
    check(me["dev_mode"] is True, "dev mode not exposed")
    check(me["balance"] == 0, "new user balance not zero")
    print("profile ok")

    # --- admin gate --------------------------------------------------------
    denied = client.get("/api/admin/users", headers=DEV_HEADERS)
    check(denied.status_code == 403, "non-admin reached admin API")
    allowed = client.get("/api/admin/users", headers=ADMIN_HEADERS)
    check(allowed.status_code == 200, allowed.text)
    check(allowed.json()["count"] >= 1, "admin sees no users")
    print("admin gate ok")

    # --- admin balance + Stars invoice -------------------------------------
    topup = client.post(
        "/api/admin/balance",
        headers=ADMIN_HEADERS,
        json={"user_id": 1, "amount": 5000},
    )
    check(topup.status_code == 200, topup.text)
    check(topup.json()["user"]["balance"] == 5000, "admin balance not applied")

    deposit = client.post("/api/wallet/deposit", headers=DEV_HEADERS, json={"amount": 300})
    check(deposit.status_code == 200, deposit.text)
    invoice = deposit.json()
    check(invoice["status"] == "invoice_sent", "invoice was not sent")
    check(invoice["currency"] == "XTR", "invoice currency is not XTR")
    check(invoice["amount"] == 300, "invoice amount mismatch")
    balance_after_invoice = client.get("/api/me", headers=DEV_HEADERS).json()["balance"]
    check(balance_after_invoice == 5000, "invoice credited balance without payment")
    too_small = client.post("/api/wallet/deposit", headers=DEV_HEADERS, json={"amount": 299})
    check(too_small.status_code == 422, "deposit below minimum accepted")
    print("wallet + Stars invoice ok")

    # --- admin panel + withdrawal -----------------------------------------
    start_chance = client.get("/api/admin/winchance", headers=ADMIN_HEADERS, params={"user_id": 1})
    check(start_chance.status_code == 200, start_chance.text)
    check(start_chance.json()["win_chance_mod"] == 1.5, "default win chance mismatch")

    bumped = client.post(
        "/api/admin/winchance",
        headers=ADMIN_HEADERS,
        json={"user_id": 1, "delta": 0.5},
    )
    check(bumped.status_code == 200, bumped.text)
    check(bumped.json()["win_chance_mod"] == 2.0, "win chance delta not applied")

    reset = client.post(
        "/api/admin/winchance",
        headers=ADMIN_HEADERS,
        json={"user_id": 1, "reset": True},
    )
    check(reset.json()["win_chance_mod"] == 1.5, "win chance reset failed")

    grant = client.post("/api/admin/grant", headers=ADMIN_HEADERS, json={"user_id": 1, "amount": 100})
    check(grant.status_code == 200, grant.text)
    take = client.post("/api/admin/take", headers=ADMIN_HEADERS, json={"user_id": 1, "amount": 100})
    check(take.status_code == 200, take.text)

    broadcast = client.post("/api/admin/broadcast", headers=ADMIN_HEADERS, json={"message": "test"})
    check(broadcast.status_code == 200, broadcast.text)
    check(broadcast.json()["sent"] >= 1, "broadcast delivered to nobody")

    logs = client.get("/api/admin/logs", headers=ADMIN_HEADERS)
    actions = {row["action"] for row in logs.json()["items"]}
    check({"winchance", "grant", "take", "broadcast"}.issubset(actions), "admin log missing actions")

    balance_before_withdraw = client.get("/api/me", headers=DEV_HEADERS).json()["balance"]
    withdrawal = client.post("/api/wallet/withdraw", headers=DEV_HEADERS, json={"amount": 2500})
    check(withdrawal.status_code == 200, withdrawal.text)
    check(withdrawal.json()["status"] == "pending", "withdrawal status mismatch")
    check(withdrawal.json()["notified"] is True, "admins were not notified")
    check(withdrawal.json()["balance"] == balance_before_withdraw - 2500, "withdrawal did not debit")
    tiny = client.post("/api/wallet/withdraw", headers=DEV_HEADERS, json={"amount": 100})
    check(tiny.status_code == 422, "withdrawal below minimum accepted")
    print("admin + withdrawal ok")

    # --- case + cooldown + admin cooldown reset ----------------------------
    catalog = client.get("/api/games/catalog", headers=DEV_HEADERS)
    check(catalog.status_code == 200, catalog.text)
    cases = catalog.json()["cases"]
    check(len(cases) == 7, "case count mismatch")
    check([entry["price"] for entry in cases] == [160, 160, 180, 250, 300, 500, 1000], "case prices mismatch")
    check(len(catalog.json()["gifts"]) == 32, "gift catalogue mismatch")
    chances = {p["name"]: p["chance"] for p in cases[0]["prizes"]}
    check(
        chances == {"bunny-anim-d6GrZl2p": 0.7, "diamonds-animation-H5_uiRtF": 0.3},
        "case odds mismatch",
    )

    balance_before_case = client.get("/api/me", headers=DEV_HEADERS).json()["balance"]
    case = client.post(
        "/api/games/case",
        headers=DEV_HEADERS,
        json={"case_id": "bear-ring", "bet": 160},
    )
    check(case.status_code == 200, case.text)
    payload = case.json()
    check(payload["prize"]["name"] in {"bunny-anim-d6GrZl2p", "diamonds-animation-H5_uiRtF"}, "unexpected case prize")
    check(payload["balance"] == balance_before_case - 160 + payload["prize"]["payout"], "case wallet mismatch")
    check(payload["cooldown_seconds"] == 10, "case cooldown not returned")

    blocked = client.post(
        "/api/games/case",
        headers=DEV_HEADERS,
        json={"case_id": "bear-ring", "bet": 160},
    )
    check(blocked.status_code == 429, "cooldown not enforced")

    reset = client.post(
        "/api/admin/cooldown/reset",
        headers=ADMIN_HEADERS,
        json={"user_id": 1},
    )
    check(reset.status_code == 200, reset.text)

    reopened = client.post(
        "/api/games/case",
        headers=DEV_HEADERS,
        json={"case_id": "bear-ring", "bet": 160},
    )
    check(reopened.status_code == 200, "cooldown reset did not free the case")
    print("case + cooldown ok")

    # --- frozen surfaces + upgrader ----------------------------------------
    original_cases_flag = games_module.CASES_ENABLED
    games_module.CASES_ENABLED = False
    try:
        frozen_case = client.post(
            "/api/games/case",
            headers=DEV_HEADERS,
            json={"case_id": "bear-ring", "bet": 160},
        )
        check(frozen_case.status_code == 503, "case freeze gate missing")
        check(frozen_case.json()["detail"] == "ВРЕМЕННО НЕ РАБОТАЕТ", "wrong freeze message")
    finally:
        games_module.CASES_ENABLED = original_cases_flag

    original_upgrade_flag = games_module.UPGRADE_ENABLED
    games_module.UPGRADE_ENABLED = False
    try:
        frozen_upgrade = client.post(
            "/api/games/upgrade",
            headers=DEV_HEADERS,
            json={"source": "minecraft-block-CiRkSOs6", "target": "bunny-anim-d6GrZl2p"},
        )
        check(frozen_upgrade.status_code == 503, "upgrade freeze gate missing")
        games_module.UPGRADE_ENABLED = True
        before_upgrade = client.get("/api/me", headers=DEV_HEADERS).json()["balance"]
        upgrade = client.post(
            "/api/games/upgrade",
            headers=DEV_HEADERS,
            json={"source": "minecraft-block-CiRkSOs6", "target": "bunny-anim-d6GrZl2p"},
        )
        check(upgrade.status_code == 200, upgrade.text)
        upgrade_payload = upgrade.json()
        check(upgrade_payload["chance_bp"] == 1900, "upgrade chance mismatch")
        check(0 <= upgrade_payload["roll_bp"] < 10000, "upgrade roll out of range")
        expected = before_upgrade - 50 + upgrade_payload["payout"]
        check(upgrade_payload["balance"] == expected, "upgrade wallet mismatch")
        check(upgrade_payload["source"]["value"] == 50, "upgrade source value mismatch")
        check(upgrade_payload["target"]["value"] == 250, "upgrade target value mismatch")
    finally:
        games_module.UPGRADE_ENABLED = original_upgrade_flag
    print("freeze gates + upgrade ok")

    # --- mines lose path ---------------------------------------------------
    mines = client.post("/api/games/mines", headers=DEV_HEADERS, json={"bet": 100, "mines": 3})
    check(mines.status_code == 200, mines.text)
    round_id = mines.json()["round_id"]

    lost = False
    for index in range(25):
        reveal = client.post(
            "/api/games/mines/reveal",
            headers=DEV_HEADERS,
            json={"round_id": round_id, "index": index},
        )
        check(reveal.status_code == 200, reveal.text)
        if not reveal.json()["safe"]:
            lost = True
            check(reveal.json()["payout"] == 0, "mine paid out")
            break
    check(lost, "three mines never hit during a full sweep")
    dead = client.post("/api/games/mines/cashout", headers=DEV_HEADERS, json={"round_id": round_id})
    check(dead.status_code == 409, "cashout after loss was accepted")

    # --- mines win path + history -----------------------------------------
    for _ in range(12):
        start = client.post("/api/games/mines", headers=DEV_HEADERS, json={"bet": 100, "mines": 3})
        round_id = start.json()["round_id"]
        reveal = client.post(
            "/api/games/mines/reveal",
            headers=DEV_HEADERS,
            json={"round_id": round_id, "index": 0},
        )
        if reveal.json()["safe"]:
            cash = client.post("/api/games/mines/cashout", headers=DEV_HEADERS, json={"round_id": round_id})
            check(cash.status_code == 200, cash.text)
            check(cash.json()["payout"] > 100, "mines cashout did not grow")
            break
    else:
        raise AssertionError("no safe first cell in 12 rounds")

    history = client.get("/api/history", headers=DEV_HEADERS)
    check(history.status_code == 200, history.text)
    games = {row["game"] for row in history.json()["items"]}
    check({"case", "mines", "upgrade"}.issubset(games), "history is missing entries")
    print("mines + history ok")

    # --- crash / plinko / slots -------------------------------------------
    crash = client.post("/api/games/crash", headers=DEV_HEADERS, json={"bet": 100})
    check(crash.status_code == 200, crash.text)
    cashout = client.post(
        "/api/games/crash/cashout",
        headers=DEV_HEADERS,
        json={"round_id": crash.json()["round_id"], "multiplier": 1.0},
    )
    check(cashout.status_code == 200, cashout.text)

    plinko = client.post("/api/games/plinko", headers=DEV_HEADERS, json={"bet": 100, "rows": 12})
    check(plinko.status_code == 200, plinko.text)
    check(len(plinko.json()["path"]) == 12, "plinko path length")

    slots = client.post("/api/games/slots", headers=DEV_HEADERS, json={"bet": 100})
    check(slots.status_code == 200, slots.text)
    check(len(slots.json()["reels"]) == 3, "slot reels count")
    print("crash/plinko/slots ok")

    # --- ban / unban -------------------------------------------------------
    ban = client.post("/api/admin/ban", headers=ADMIN_HEADERS, json={"user_id": 1, "banned": True})
    check(ban.status_code == 200, ban.text)
    frozen = client.post("/api/games/mines", headers=DEV_HEADERS, json={"bet": 10, "mines": 1})
    check(frozen.status_code == 403, "banned user still plays")
    unban = client.post("/api/admin/unban", headers=ADMIN_HEADERS, json={"user_id": 1})
    check(unban.status_code == 200, unban.text)
    unfrozen = client.post("/api/games/mines", headers=DEV_HEADERS, json={"bet": 10, "mines": 1})
    check(unfrozen.status_code == 200, "unban did not restore play")
    print("ban ok")

    # --- Telegram initData signature --------------------------------------
    signed = init_data_for(777)
    tg_headers = {"X-Telegram-Init-Data": signed}
    verified = client.get("/api/me", headers=tg_headers)
    check(verified.status_code == 200, verified.text)
    check(verified.json()["id"] == 777, "initData user mismatch")

    tampered = signed.replace("Tester", "Hacker")
    rejected = client.get("/api/me", headers={"X-Telegram-Init-Data": tampered})
    check(rejected.status_code == 401, "tampered initData accepted")

    expired = init_data_for(778)
    # Replace auth_date and invalidate signature deterministically.
    check(client.get("/api/me", headers={"X-Telegram-Init-Data": expired + "x"}).status_code == 401, "bad hash accepted")

    # Dev bypass must be ignored in production.
    original_production = config.PRODUCTION
    config.PRODUCTION = True
    try:
        prod_attempt = client.get("/api/me", headers=DEV_HEADERS)
        check(prod_attempt.status_code == 401, "dev bypass survived production flag")
    finally:
        config.PRODUCTION = original_production
    print("initData + production bypass ok")


if __name__ == "__main__":
    with TestClient(app) as client:
        run(client)
    print("\nALL CHECKS PASSED")
    import asyncio

    from app.database import engine

    asyncio.run(engine.dispose())
    if DB_PATH.exists():
        DB_PATH.unlink()
