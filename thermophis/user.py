from thermophis import steam, steam_file
from typing import Optional

__ACCOUNT_TYPE__ = {
    '0': {
        "Letter": "I",
        "Type": "Invalid",
        "Usable": False
    },
    '1': {
        "Letter": "U",
        "Type": "Individual",
        "Usable": True,
        "SteamID64_Identifier": 0x0110000100000000,
        "Info": "Single User Account"
    },
    '2': {
        "Letter": "M",
        "Type": "Multiseat",
        "Usable": True,
        "Info": "Multiseat (e.g. cybercafe) account"
    },
    '3': {
        "Letter": "G",
        "Type": "GameServer",
        "Usable": True,
        "Info": "Game Server Account"
    },
    '4': {
        "Letter": "A",
        "Type": "AnonGameServer",
        "Usable": True,
        "Info": "Anonymous Game Server Account"
    },
    '5': {
        "Letter": "P",
        "Type": "Pending",
        "Usable": False,
        "Info": "Pending"
    },
    '6': {
        "Letter": "C",
        "Type": "ContentServer",
        "Usable": False,
        "Info": "Content Server"
    },
    '7': {
        "Letter": "g",
        "Type": "Clan",
        "Usable": True,
        "SteamID64_Identifier": 0x0170000000000000
    },
    '8': {
        "Letter": "T",
        "Type": "Chat",
        "Usable": True
    },
    '9': {
        "Type": "P2P SuperSeeder",
        "Usable": False,
        "Info": "Fake SteamID for local PSN account on PS3/\
                Live account on 360, etc."
    },
    '10': {
        "Letter": "a",
        "Type": "AnonUser",
        "Usable": True
    }
}

class SteamUser():
    """
    Class representing a Steam User Account.

    * SteamID (steam2 rendered format)
    * Steam3ID (steam3 rendered format)
    * SteamID64 (uint64 format)

    Note:
    * Sometimes the calculated values of SteamID **will** be incorrect because
    older games were hardcoded to use STEAM_0, even in cases where it should be
    STEAM_1.

    Documentation:
    * https://developer.valvesoftware.com/wiki/SteamID
    """
    _name: Optional[str] = None

    def __init__(self, id: str | int):
        id = str(id)
        if id.isnumeric():
            id = int(id)
            self.steam_id_64 = id
            self.steam_id    = self.steamid64_to_steamid(id)
            self.steam_3_id  = self.steamid64_to_steam3id(id)

        elif 'STEAM_' in str(id):
            self.steam_id    = id
            self.steam_id_64 = self.steamid_to_steamid64(id)
            self.steam_3_id  = self.steamid_to_steam3id(id)

        elif '[' in str(id):
            print('hi')
            self.steam_3_id  = id
            self.steam_id    = self.steam3id_to_steamid(id)
            self.steam_id_64 = self.steam3id_to_steamid64(id)

    def steamid64_to_steamid(self, steam_id_64: int) -> str:
        """Converts SteamID64 to SteamID format

        * Note: Older Steam/Source games used to use STEAM_0 even in cases
        where they should be using STEAM_1. This sometimes leads to technically
        incorrect SteamIDs (Steam2 Format) values.

        :param steam_id_64: SteamID64
        :return: String containing SteamID
        """
        # Highest 8 bits represents Steam Account Universe
        x = steam_id_64 >> 56
        # Bit 0 (i.e. Lowest bit), used as part of Account ID number
        y = steam_id_64 & 1
        # Bits 1-31 represent Account Number
        z = (steam_id_64 >> 1) & ((1 << 31) - 1)

        return f"STEAM_{x}:{y}:{z}"

    def steamid64_to_steam3id(self, steam_id_64: int) -> str:
        """Converts SteamID64 to Steam 3 ID

        :param steam_id_64: SteamID64
        :return: Steam 3 ID
        """
        y = steam_id_64 & 1 # Check if odd
        z = (steam_id_64 >> 1) & ((1 << 31) - 1) # Bits 1-32
        account_type = (steam_id_64 >> 32) & ((1 << 12) - 1) # Bits 52-56
        letter = __ACCOUNT_TYPE__[str(account_type)].get("Letter")
        w = int((int(z) << 1) + y)

        return f"[{letter}:1:{w}]"

    def steamid_to_steamid64(self, steam_id: str) -> int:
        """Converts SteamID into the SteamID64 format

        :param steam_id: SteamID
        :return: integer representing SteamID64
        """
        x, y, z = steam_id.split(":")
        x = x[-1]
        steam_id_64 = int(z) * 2 + int(y)
        steam_id_64 += __ACCOUNT_TYPE__['1']["SteamID64_Identifier"]

        return steam_id_64

    def steamid_to_steam3id(self, steam_id: str) -> str:
        """Converts SteamID to Steam 3 ID format

        :param steam_id: SteamID
        :return: String containing Steam 3 ID
        """
        steam_id_64 = self.steamid_to_steamid64(steam_id)
        _, y, z = steam_id.split(":")
        account_type = (steam_id_64 >> 32) & ((1 << 12) - 1) # Bits 52-56
        account_type = __ACCOUNT_TYPE__[str(account_type)]
        letter = account_type.get("Letter")
        w = (int(z) << 1) + int(y)

        return f"[{letter}:1:{w}]"

    def steam3id_to_steamid(self, steam_3_id: str) -> str:
        """Converts Steam 3 ID to SteamID format

        * Note: Older Steam/Source games used to use STEAM_0 even in cases
        where they should be using STEAM_1. This sometimes leads to technically
        incorrect SteamIDs (Steam2 Format) values.

        :param steam_3_id: Steam 3 ID
        :return: SteamID
        """
        x, _, w = steam_3_id[1:-1].split(':')
        account_type = {
            key: value for key, value in __ACCOUNT_TYPE__.items() if
            value.get("Letter") == x
        }

        x = next(iter(account_type))
        y = int(w) & 1 # Check if odd
        z = int((int(w) - y) >> 1)

        return f"STEAM_{x}:{y}:{z}"

    def steam3id_to_steamid64(self, steam_3_id: str) -> int:
        """Converts Steam 3 ID to SteamID64 format

        :param steam_3_id: Steam 3 ID
        :return: SteamID64
        """
        steam_id = self.steam3id_to_steamid(steam_3_id)
        return self.steamid_to_steamid64(steam_id)

    @property
    def name(self) -> str | None:
        """Persona Name"""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Set steam account persona name

        :param value: Persona name
        """
        self._name = value

    @property
    def profile_url(self) -> str:
        """Steam Community URL"""
        return f"https://steamcommunity.com/profiles/{self.steam_id_64}"

    def __str__(self) -> str:
        name = f", name='{self.name}'" if self._name else ""
        return (
            f"{self.__class__.__name__}(steam_id={self.steam_id},"
            f" steam_3_id='{self.steam_3_id}',"
            f" steam_id_64='{self.steam_id_64}'"
            f"{name}"
            ")"
        )


def get_local_users() -> list:
    """Retrieves all Steam user accounts that have logged into the local
    machine.

    :return: List of Steam Users"""
    user_vdf = steam.get_steam_root() / "config/loginusers.vdf"
    if not user_vdf.exists():
        raise FileNotFoundError(
            f"No Steam users were found in {user_vdf}:"
            " No such file or directory was found"
        )
    vdf_content = steam_file.read_valve_data_file(user_vdf)

    return [
        SteamUser(id=steam_id_64)
        for steam_id_64, _ in
        vdf_content["users"].items()
    ]
