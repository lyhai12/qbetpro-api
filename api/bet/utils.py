import json
import os

from config.settings import BASE_DIR
from rest_framework import serializers

from .validators import SpinValidator

spin_odds_path = os.path.join(BASE_DIR, "game/spin_odds.json")
with open(spin_odds_path, "r") as file:
    raw = file.read()
    spin_odds = json.loads(raw)


def keno_validator(attrs):
    hts = ["HEADS", "TAILS", "EVENS"]
    markets = ["Win", "Heads and Tails"]
    if attrs["market"] not in markets:
        raise serializers.ValidationError(
            {"non_field_errors": ["Invalid bet selections."]}, code=400
        )
    if attrs["market"] == "Win":
        raw_nums = attrs["picks"].split(",")
        nums = map(int, raw_nums)
        if len(raw_nums) < 1 or len(raw_nums) > 10:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        for num in nums:
            if num > 80 or num < 1:
                raise serializers.ValidationError(
                    {"non_field_errors": ["Invalid bet selections."]}, code=400
                )
    else:
        pick = attrs["picks"]
        if pick not in hts:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )


def spin_validator(attrs):
    markets = [k for k in spin_odds]
    if not attrs["market"] in markets:
        raise serializers.ValidationError(
            {"non_field_errors": ["Invalid bet selections."]}, code=400
        )
    spin_validator = SpinValidator()
    validator_fn = getattr(spin_validator, f"validate_{attrs['market']}")
    validator_fn(attrs["picks"])
