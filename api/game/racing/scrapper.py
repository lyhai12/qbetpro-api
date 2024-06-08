import json

import requests

TYPE_MAP = {
    "horse": {"name": "DashingDerby", "number": 1},
    "greyhound": {"name": "PlatinumHounds", "number": 2},
}


HEADERS = {
    "Host": "games2.playbetman.com",
    "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Content-Type": "application/json; charset=utf-8",
    "X-Requested-With": "XMLHttpRequest",
    "Origin": "https://games2.playbetman.com",
    "Connection": "keep-alive",
    "Referer": "https://games2.playbetman.com/",
    "Cookie": "cf_clearance=oGCTXk4Z0ZNFDWqb_eMrsSxq0mOPSvpU5kY88q1baPg-1717093190-1.0.1.1-yO5wpVY8DyMzMVZ8M1ZhRisruAK305asPX_Fd2Jah2NcqRfJBB1FJ3hDJmLh16LnzwHU8VRIn8rAjQDOdxKjdA; _ga_PVYEJHCNEM=GS1.1.1717093218.43.1.1717093401.0.0.0; _ga=GA1.1.cd016519-c776-4bf3-ab5e-af800bbd7628; _ga_CB3YD3N5RJ=GS1.1.1717093186.2.1.1717093217.0.0.0; _ga_6X3QNEHR7X=GS1.1.1717093189.2.1.1717093401.0.0.0; __cf_bm=dqIPaHC0uYZ_HzibcbLze_L_fI85wciUks5J7e.7bFc-1717095024-1.0.1.1-U9EJQs9L98we4aBT2U8gL6GP7dPbSFZMsvLKl_mnnuseynXBBBqVVeiTWu1_TxYREsibCQkwkG7bOFaeuqxxUQ; ViewerPanel=true",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "TE": "trailers",
}


def get_games(game_name: str):
    url = "https://games2.playbetman.com/Home/GetEventsByType"
    body = {
        "sessionGuid": "9ac8a08d-13a6-4dbe-9323-472fcf65d891",
        "operatorGuid": "c6fe55e5-06bf-49b5-89c9-b9b527124d1b",
        "name": TYPE_MAP[game_name]["name"],
        "feedId": "12",
        "userInitiated": True,
        "offset": 10800,
        "languageCode": "en",
        "bettingLayoutEnumValue": "1",
        "primaryMarketClassIds": ["1", "2"],
        "nextEventCount": "",
    }
    content_length = json.dumps(body, separators=(",", ":"))
    headers = HEADERS.copy()
    headers["Content-Length"] = f"{content_length}"

    res = requests.post(
        url=url,
        data=json.dumps(body),
        headers=headers,
    )
    data = res.json()
    return data


def get_game_detail(event_id: str, game_name: str):
    url = "https://games2.playbetman.com/Home/GetEventDetail"
    body = {
        "operatorGuid": "c6fe55e5-06bf-49b5-89c9-b9b527124d1b",
        "id": f"12-{TYPE_MAP[game_name]['number']}-{event_id}",
        "userInitiated": False,
        "offset": 10800,
        "languageCode": "en",
        "excludePlayerDetails": True,
        "bettingLayoutEnumValue": "1",
        "primaryMarketClassIds": ["2", "1"],
    }
    content_length = json.dumps(body, separators=(",", ":"))
    headers = HEADERS.copy()
    headers["Content-Length"] = f"{content_length}"

    res = requests.post(
        url=url,
        data=json.dumps(body),
        headers=headers,
    )
    data = res.json()
    return data


# res = get_games("DashingDerby")
# print(len(res["Data"]))
# print(res)
