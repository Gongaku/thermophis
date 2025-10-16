from thermophis import search
from pathlib import Path

# search.get_local_app_from_name(Path("/mnt/Games/SteamLibrary"), "Unrailed!")
# for s in search.get_storage_vdfs():
#     print(s)
#     print(s.__dict__)

# print(search.get_local_app_by_id(374320))
print(search.get_local_apps_by_name("DARK SOULS"))
# print(search.list_local_apps())
