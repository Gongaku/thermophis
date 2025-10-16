import vdf
from pathlib import Path
from thermophis.application import LocalSteamApp

def read_valve_data_file(vdf_path: Path) -> dict:
    """
    Reads the VDF (Valve Data File) data into a dictionary

    :param vdf_path: File path to VDF file
    :return: Dictionary containing all data within the VDF file
    """
    with open(vdf_path, "r") as vdf_file:
        vdf_content = vdf.load(vdf_file)
    return vdf_content

def read_app_content_file(vdf_path: Path):
    """
    Finds the application name from within a Valve Data File

    :param vdf_path: File path to VDF file
    :return: Dictionary containing all data within the VDF file
    """
    acf_content=read_valve_data_file(vdf_path)['AppState']

    return LocalSteamApp(
        appid=acf_content["appid"],
        name=acf_content['name'],
        install_directory=acf_content['installdir'],
        last_updated_timestamp=int(acf_content['lastupdated']),
        last_played_timestamp=int(acf_content['LastPlayed']),
        size_on_disk_bytes=int(acf_content['SizeOnDisk']),
        build_id=int(acf_content['buildid']),
        library_path=vdf_path.parent.parent
    )
