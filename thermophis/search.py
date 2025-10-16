import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from thefuzz import process
from thermophis.application import LocalSteamApp
from thermophis import steam, steam_file, storage

logger = logging.getLogger("Steam.search")

def get_storage_vdfs():
    """
    Fetch all locally registered storage paths for steam

    :return: dictionary containing all download parent paths for steam
    applications
    """
    steam_install_path = steam.get_steam_root()
    config_vdf = steam_install_path / "config/libraryfolders.vdf"
    logger.info(f"Found config VDF file: {config_vdf}")

    if not config_vdf.exists():
        raise FileNotFoundError(
            f"Steam Library Folders vdf file '{config_vdf}': No such file"
            " or directory found"
        )

    vdf_content = steam_file.read_valve_data_file(config_vdf)['libraryfolders']

    folders = []
    for folder in vdf_content.values():
        folder_path = Path(folder["path"])
        if folder_path.exists():
            logger.info(f"Found library folder in path: {folder_path}")
            folder_used_size = sum([int(size) for size in folder["apps"].values()])

            folders.append(storage.SteamStorage(
                path=folder_path,
                label=folder["label"],
                content_id=folder["contentid"],
                total_size_bytes=folder["totalsize"],
                used_size_bytes=folder_used_size,
                update_clean_bytes_tally=folder["update_clean_bytes_tally"],
                time_last_update_verified_timestamp=folder["time_last_update_verified"],
                app_ids=[int(id) for id in folder["apps"].keys()]
            ))
    return folders

def list_local_apps() -> list[LocalSteamApp]:
    """
    Returns a list of all Steam applications installed on the local machine.

    :return: List of Local Steam Applications
    """
    app_manifests = [
        option.path / f"steamapps/appmanifest_{id}.acf"
        for option in get_storage_vdfs()
        for id in option.app_ids
    ]
    logger.debug(f"Found {len(app_manifests)} installed applications")
    with ThreadPoolExecutor(max_workers=1) as executor:
        results = executor.map(steam_file.read_app_content_file, app_manifests)

    return [app for app in results]

def get_local_app_by_id(app_id: int) -> LocalSteamApp | None:
    """
    Retrieves a LocalSteamApp object for a given application id.
    This looks for the manifest file tied to the provided id.

    :param app_id: Steam Application Id
    :return: Object containing application metadata
    """
    storage_options = get_storage_vdfs()
    application_folder = None

    for option in storage_options:
        if app_id in option.app_ids:
            application_folder = option
            break

    if application_folder is None:
        logger.info(f"Unable to find steam application with app id '{app_id}'")
        return None

    manifest_path = application_folder.path / f"steamapps/appmanifest_{app_id}.acf"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Path for appmanifest_{app_id}.acf does not exist")

    return steam_file.read_app_content_file(manifest_path)

def get_local_apps_by_name(name: str) -> list[LocalSteamApp] | None:
    """
    Retrieves a LocalSteamApp object for a given application name.
    This looks for the manifest file tied to the provided name.

    This returns a list of objects based off of fuzzy search. The names of the
    applications will be based on closeness to the inputted name

    :param app_id: Steam Application Name
    :return: List of Object containing application metadata
    """
    apps = list_local_apps()
    apps_lowercase = [app.name.lower() for app in apps]
    found = process.extract(name.lower(), apps_lowercase)
    found_apps = [app[0] for app in found if app[1] >= 90]
    application_indexes = [apps_lowercase.index(app) for app in found_apps]
    return [apps[index] for index in application_indexes]

def get_store_app_by_id(app_id: int):
    pass

def get_store_app_by_name(name: str):
    pass
