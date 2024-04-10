from rest_framework.serializers import ValidationError


def validate_keno_rule(rule: dict) -> None:
    # validate markets
    markets = rule.keys()
    if len(markets) != 2:
        raise ValidationError({"rule": ["Only 2 markets supported."]})
    if "Win" not in markets:
        raise ValidationError({"rule": ["Win market missing."]})
    if "Heads and Tails" not in markets:
        raise ValidationError({"rule": ["Heads and Tails market missing."]})
    # validations for win market
    selections = [str(i) for i in range(1, 11)]
    for s in selections:
        try:
            if len(rule["Win"][s].keys()) == 0:
                raise ValidationError(
                    {"rule": [f"{s} selections needs atleast one odd."]}
                )
        except KeyError:
            raise ValidationError({"rule": [f"Missing {s} selections."]})


def validate_spin_rule(rule: dict) -> None:
    # validate markets
    spin_markets = [
        "Win",
        "Dozens",
        "HighLow",
        "OddEven",
        "Color",
        "Split",
        "3Line",
        "Corner",
        "4",
        "Six",
        "Column",
        "Sectors",
        "Neighbors",
    ]
    current_markets = rule.keys()
    for market in spin_markets:
        if market not in current_markets:
            raise ValidationError({"rule": [f"Missing {market} market."]})
