import datetime
from zoneinfo import ZoneInfo


def get_next_sunday(tz: str = "Europe/Bucharest") -> datetime.date:
    today = datetime.datetime.now(ZoneInfo(tz)).date()
    days = (6 - today.weekday()) % 7 or 7
    return today + datetime.timedelta(days=days)