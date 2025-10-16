import platform
import logging
from os import environ
from pathlib import Path

def get_steam_root() -> Path:
    """
    Retreives the Steam directory path on the local system

    * On Windows: Checks the "SOFTWARE\\WOW6432Node\\Valve\\Steam" register to
    find location

    * On Mac: Expands the path of the default steam location at
    "~/Library/Application Support/Steam"

    * On Linux: Expands the path of the default steam location at
    "~/.steam/steam"

    :return: Path object of Steam directory location
    """
    logger = logging.getLogger("Steam")

    if environ.get("STEAM_ROOT") is not None:
        steam_path = Path(environ["STEAM_ROOT"])

        if steam_path.exists():
            logger.info(f"Found steam path: '{steam_path}'")
            return steam_path

        logger.warning(
            f"{steam_path} is not a valid path. "
              "Defaulting to standard steam path")

    operating_system = platform.system()

    if operating_system == "Windows":
        logger.debug("Operating System: Windows")
        import winreg
        hkey = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\WOW6432Node\Valve\Steam"
        )
        steam_register = winreg.QueryValueEx(hkey, "InstallPath")[0]
        steam_path = Path(steam_register)
        logger.info("Read path in register 'SOFTWARE\\WOW6432Node\\Valve\\Steam'")

    elif operating_system == "Linux":
        logger.debug("Operating System: Linux")
        default_path = "~/.local/share/Steam"
        flatpak_path = "~/.var/app/com/valvesoftware.Steam/.local/share/Steam"

        if Path(default_path).expanduser().exists():
            steam_path = Path(default_path).expanduser()
        else:
            steam_path = Path(flatpak_path).expanduser()

    elif operating_system == "Darwin":
        logger.debug("Operating System: MacOS")
        steam_path = Path("~/Library/Application Support/Steam").expanduser()

    else:
        logger.error("Unable to determine operating system")
        raise NotImplementedError(
            "Unable to determine operating system."
            " The function get_steam_root is not implemented"
            " for this operating system."
        )

    logger.info(f"Found path: {steam_path}")
    return steam_path
