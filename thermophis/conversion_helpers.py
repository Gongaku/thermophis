import math
from datetime import datetime

def convert_bytes_to_human_readable(bytes: int) -> str:
    if bytes == 0:
        return '0 B'

    measurement = ['B', 'KiB', 'MiB', 'GiB', 'TiB']
    exponent = min(int(math.log(bytes, 1024)), len(measurement) - 1)
    quotient = float(bytes) / 1024 ** exponent

    return f'{quotient:.2f} {measurement[exponent]}'

def timestamp_to_datetime(timestamp: int) -> datetime:
    """
    Converts Unix timestamp to a datetime object

    :param timestamp: Unix timestamp
    :return: Datetime representation of timestamp
    """
    return datetime.fromtimestamp(int(timestamp))
