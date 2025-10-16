from dataclasses import dataclass
from pathlib import Path
from thermophis import conversion_helpers

@dataclass
class SteamStorage():
    """
    Representation of the Storage option in the Steam
    settings. The data comes from the steam libraryfolders.vdf file which
    dictates how Steam applications are stored on the system.
    """
    path: Path
    label: str
    content_id: int
    total_size_bytes: int
    used_size_bytes: int
    update_clean_bytes_tally: int
    time_last_update_verified_timestamp: int
    app_ids: list[int]

    @property
    def time_last_update_verified(self):
        return self.timestamp_to_datetime(self.time_last_update_verified_timestamp)

    def timestamp_to_datetime(self, timestamp: int):
        return conversion_helpers.timestamp_to_datetime(timestamp)

    @property
    def total_size(self) -> str:
        return conversion_helpers.convert_bytes_to_human_readable(self.total_size_bytes)

    @property
    def used_size(self) -> str:
        return conversion_helpers.convert_bytes_to_human_readable(self.used_size_bytes)

    def __repr__(self):
        label = '' if len(self.label) == 0 else f"label={self.label}, "
        return f"SteamStorage({label}path='{self.path}')"
