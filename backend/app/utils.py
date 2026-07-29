from datetime import datetime, timedelta, timezone


def format_datetime(date_string: str | datetime) -> datetime:
    time_delta = timedelta(hours=7)
    tz = timezone(offset=time_delta, name="Asia/Ho_Chi_Minh")
    if isinstance(date_string, datetime):
        return date_string.astimezone(tz).strftime("%Y-%m-%d %H:%M:%S")
    return (
        datetime.fromisoformat(date_string).astimezone(tz).strftime("%Y-%m-%d %H:%M:%S")
    )
