import logging
import platform
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from thermophis import conversion_helpers
from typing import Optional

logger = logging.getLogger("Steam.App")

@dataclass
class SteamApp():
    appid: int
    name: str

    def __str__(self):
        return (
            f"{self.__class__.__name__}(appid={self.appid},"
            f" name=\"{self.name}\")")

@dataclass
class LocalSteamApp(SteamApp):
    """
    Representation of a Steam Application (i.e. a Steam game) as shown in
    the appmanifest_*.acf file on the system.
    """
    install_directory: Optional[str]
    last_updated_timestamp: Optional[int]
    last_played_timestamp: Optional[int]
    size_on_disk_bytes: Optional[int]
    build_id: Optional[int]
    library_path: Optional[Path]

    @property
    def last_updated(self):
        """Timestamp of the last time the game was updated on the local machine."""
        if not self.last_updated_timestamp:
            return None
        return conversion_helpers.timestamp_to_datetime(self.last_updated_timestamp)

    @property
    def last_played(self):
        """Timestamp of last playtime of the application."""
        if not self.last_played_timestamp:
            return None
        return conversion_helpers.timestamp_to_datetime(self.last_played_timestamp)

    @property
    def size_on_disk(self) -> str:
        """Size of application in bytes on disk"""
        if not self.size_on_disk_bytes:
            return 'N/A'
        return conversion_helpers.convert_bytes_to_human_readable(self.size_on_disk_bytes)

    def get_proton_file(self) -> Path | None:
        """
        Gets the path of the proton version file

        :return: Path of proton version file or None
        """
        if not self.library_path:
            return None
        version_file = self.library_path / f"steamapps/compatdata/{self.appid}/version"
        return version_file if version_file.exists() else None

    def get_proton_version(self) -> str | None:
        """
        Reads proton version from the compatibility data

        :return: Proton Version
        """
        version_file = self.get_proton_file()
        if not version_file or not version_file.exists():
            return None
        with open(version_file, 'r') as f:
            return (f.read().strip())

    @property
    def uses_proton(self) -> bool:
        """Checks if the application uses the proton compatibility layer"""
        return "windows" not in platform.platform() and self.get_proton_version() is not None

    def to_json(self) -> dict:
        """
        Convert basic metadata of the application into a dictionary

        :return: Dictionary containing metadata
        """
        return {
            "name": self.name,
            "appid": self.appid,
            "build_id": self.build_id
                        if self.build_id
                        else None,
            "last_updated": self.last_updated
                            if self.last_updated_timestamp
                            else None,
            "last_played": self.last_played
                           if self.last_played_timestamp
                           else None
        }

@dataclass
class WebSteamApp(SteamApp):
    """
    Representation of Steam Application from the Steam Web Storefront
    """
    price: Optional[str]
    description: Optional[str]
    dlc_ids: Optional[list] = None
    developers: Optional[list] = None
    publishers: Optional[list] = None
    release_date: Optional[date] = None

    @property
    def supports_windows(self) -> bool:
        return self._windows

    @property
    def supports_mac(self) -> bool:
        return self._mac

    @property
    def supports_linux(self) -> bool:
        return self._linux

    @supports_windows.setter
    def supports_windows(self, on_windows: bool):
        self._windows = on_windows

    @supports_mac.setter
    def supports_mac(self, on_mac: bool):
        self._mac = on_mac

    @supports_linux.setter
    def supports_linux(self, on_linux: bool):
        self._linux = on_linux
