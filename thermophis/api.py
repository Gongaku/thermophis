import logging
import json
import os
import requests
from thermophis.application import WebSteamApp
from thermophis.conversion_helpers import release_date_to_datetime
from thermophis.user import SteamUser

logger = logging.getLogger("Steam.store")

__STORE_API_URL__ = "https://store.steampowered.com/api"
__COMMUNITY_URL__ = "https://steamcommunity.com"
__STEAM_WEB_API_URL__ = "https://api.steampowered.com"

def fetch_app(app_id: int, country_code="us"):
    """
    Retrieve the Steam Store application details for a given application

    :param app_id: Steam Application Id
    :param country_code: Country Code
    """
    url = f"{__STORE_API_URL__}/appdetails?appids={app_id}&cc={country_code}"

    response = requests.get(url)
    if response.status_code != 200:
        raise requests.exceptions.HTTPError("Invalid status code")

    data = response.json()[str(app_id)]["data"]
    # print(json.dumps(data, indent=4))

    price = ""
    if data["is_free"]:
        price = "Free"
    elif data.get("price_overview"):
        price = data["price_overview"]["final_formatted"]

    app = WebSteamApp(
        appid=int(app_id),
        name=data["name"],
        price=price,
        description=data["short_description"],
        dlc_ids=data["dlc"] if data.get("dlc") else [],
        developers=data["developers"],
        publishers=data["publishers"],
        release_date=data["release_date"]["date"]
    )
    app.supports_windows, app.supports_mac, app.supports_linux = data["platforms"].values()
    return app

def __check_api_key(steam_api_key: str | None = None) -> str | None:
    """Checks environment variables and input parameter for a Steam developer
    API key.

    :param steam_api_key: Steam API Key if using input parameter
    :return: Steam API Key if found
    """
    if os.environ.get("STEAM_API_KEY"):
        steam_api_key = os.environ["STEAM_API_KEY"]
    elif steam_api_key is None:
        raise ValueError(
            "No Steam API key was provided."
            "You can generate an API key by visiting: "
            "https://steamcommunity.com/dev/apikey"
        )

    return steam_api_key

def list_owned_games(user_id: int, steam_api_key: str | None = None) -> list:
    """Find all applications owned by the user given a user id. This will only
    return games if the user's library is set to public. Requires an API key to
    work.

    :param user_id: Steam User SteamID64 identifier
    :param steam_api_key: Steam Developer API
    :return: List of Steam Games
    """
    steam_api_key = __check_api_key(steam_api_key)
    owned_games_url = (
        f"{__STEAM_WEB_API_URL__}/IPlayerService/GetOwnedGames/v1"
        f"/?key={steam_api_key}&steamid={user_id}&format=json"
    )
    response = requests.get(owned_games_url)
    assert response.status_code == 200
    owned_apps = response.json()["response"]

    return [ app.get("appid") for app in owned_apps["games"] ]

def list_public_apps() -> list:
    """Gets the complete list of public apps

    Documentation:
    * https://partner.steamgames.com/doc/webapi/isteamapps#GetAppList

    :return: List of all Steam Games
    """
    all_games_url = f"{__STEAM_WEB_API_URL__}/ISteamApps/GetAppList/v2/?format=json"
    response = requests.get(all_games_url)
    assert response.status_code == 200

    return response.json()["applist"]["apps"]

def list_store_apps(
    steam_api_key: str | None = None,
    if_modified_since: int = 0,
    include_games: bool = True,
    include_dlc: bool = False,
    include_software: bool = False,
    include_videos: bool = False,
    include_hardware: bool = False,
    last_appid: int = 0,
    max_results: int = 10000
):
    """
    Gets a list of apps available on the Steam Store. This limits the
    results based on the parameters.

    Use the "if_modified_since" parameter to filter to results that have been
    updated after a given Unix timestamp value. This timestamp format is also
    known as "epoch" time.

    Each of boolean "include" flags will limit
    the results of applications based on application type.

    The "last_appid" parameter is used for calling this function multiple
    times. There are more applications on the Steam Store than can be pulled in
    a single call. These are listed in descending order based on the
    application id. As such, if you want to find more recent games, you'll need
    to make multiple calls or use the "if_modified_since" parameter.

    The "max_results" parameter has a default number of results is 10,000
    and there is a max number of 50,000 results.

    :param steam_api_key: Steam API Key.
    :param if_modified_since: Unix timestamp to filter results on.
    :param include_games: Includes games in the results.
    :param include_dlc: Include DLC in results.
    :param include_software: Include software items in results.
    :param include_videos: Include videos and series in results.
    :param include_hardware: Include hardware in results.
    :param last_appid: For continuations, this is the last app id returned from
    the previous call.
    :param max_results: Number of results to return at a time.
    :return: List of Steam Stores ordered by their app id.
    """
    steam_api_key = __check_api_key(steam_api_key)

    url = (
        f"{__STEAM_WEB_API_URL__}/IStoreService/GetAppList/v1/"
        f"/?key={steam_api_key}&include_games={include_games}"
        f"&include_dlc={include_dlc}&include_software={include_software}"
        f"&include_videos={include_videos}&include_hardware={include_hardware}"
        f"&max_results={max_results}"
    )
    if if_modified_since != 0:
        url = f"{url}&if_modified_since={if_modified_since}"
    if last_appid != 0:
        url = f"{url}&last_appid={last_appid}"
    response = requests.get(url)
    assert response.status_code == 200

    return response.json()

def fetch_user_from_id(user_id: int | str, steam_api_key: str | None = None):
    """Find a user online for a given user id. Requires an API key to work.

    :param user_id: Steam User SteamID64 identifier
    :param steam_api_key: Steam Developer API
    :return: Steam User account
    """
    steam_api_key = __check_api_key(steam_api_key)
    user = SteamUser(user_id)
    uri = (
        f"{__STEAM_WEB_API_URL__}/ISteamUser/GetPlayerSummaries/v2"
        f"/?key={steam_api_key}&steamids={user.steam_id_64}&format=json"
    )
    response = requests.get(uri)
    assert response.status_code == 200
    players = response.json()["response"]["players"]

    if len(players) == 0:
        logger.warning(f"No steam user found with id: {user_id}")
        return None
    user.name = players[0]["personaname"]

    return user

def fetch_users(ids: list[int], steam_api_key: str | None = None) -> list[SteamUser]:
    """
    Find multiple users for a given list of user ids. Requires an API key to work.

    :param ids: List of Steam User SteamID64 identifiers
    :param steam_api_key: Steam Developer API
    :return: List of Steam User accounts
    """
    steam_api_key = __check_api_key(steam_api_key)
    user_ids = ','.join([str(id) for id in ids])
    uri = (
        f"{__STEAM_WEB_API_URL__}/ISteamUser/GetPlayerSummaries/v2"
        f"/?key={steam_api_key}&steamids={user_ids}&format=json")
    response = requests.get(uri)
    assert response.status_code == 200
    players = response.json()["response"]["players"]
    users = []
    for player in players:
        user = SteamUser(player["steamid"])
        user.name = player["personaname"]
        users.append(user)
    return users

def fetch_steam_search(
    search_term: str,
    language: str = "english",
    country_code :str = "us"
):
    """
    Functions as the search bar in the Steam Store navigation menu. Returns all
    results found with the search_term.

    :param search_term: Text to search in the store
    :param language: Language to return in
    :param country_code: Country code for currency
    :return: ?
    """
    uri = f"{__STORE_API_URL__}/api/storesearch/?term={search_term}&l={language}&cc={country_code}"
    response = requests.get(uri)
    assert response.status_code == 200
    return response.json()
