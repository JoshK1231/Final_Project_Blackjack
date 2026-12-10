import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

GAME_DATA = BASE_DIR / "blackjack_data.txt"
ERROR_LOG = BASE_DIR / "error.txt"

def _load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except(OSError, json.JSONDecodeError) as error:
        log_error(error)
        return default

def _save_json(path, data):
    try:
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return True
    except OSError as error:
        log_error(error)
        return False

def show_game_log():
    games = _load_json(GAME_DATA, [])
    return games

def create_game_log(game_log):
    games = show_game_log()
    games.append(game_log)

    return _save_json(GAME_DATA, games)

def update_game_log(game_id, updated_data):
    games = show_game_log()

    for game_log in games:
        if game_log.get("game_id") == game_id:
            game_log.update(updated_data)
            return _save_json(GAME_DATA, games)
    return False

def delete_game_log(game_id):
    games = show_game_log()
    updated_games = []

    for game_log in games:
        if game_log.get("game_id") != game_id:
            updated_games.append(game_log)
    return _save_json(GAME_DATA, updated_games)

def log_error(error):
    try:
        with open(ERROR_LOG, "a", encoding = "utf-8") as file:
            file.write(f"{datetime.now()}: {error}\n")
    except OSError:
        print("Unable to write to error log.")

def log_validation_error(error):
    log_error(f"Bet error: {error}")




