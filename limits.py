from datetime import date

DAILY_LIMIT = 5
_user_usage = {}

def can_use(user_id: int):
    today = date.today().isoformat()

    if user_id not in _user_usage:
        _user_usage[user_id] = {"date": today, "count": 0}

    if _user_usage[user_id]["date"] != today:
        _user_usage[user_id] = {"date": today, "count": 0}

    if _user_usage[user_id]["count"] >= DAILY_LIMIT:
        return False, 0

    _user_usage[user_id]["count"] += 1
    remaining = DAILY_LIMIT - _user_usage[user_id]["count"]
    return True, remaining
