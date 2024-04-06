from rest_framework import serializers

from .validators import SpinValidator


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


def spin_validator(attrs: dict):
    markets = [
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
    if not attrs["market"] in markets:
        raise serializers.ValidationError(
            {"non_field_errors": ["Invalid bet selections."]}, code=400
        )
    spin_validator = SpinValidator()
    validator_fn = getattr(spin_validator, f"validate_{attrs['market']}")
    validator_fn(attrs["picks"])
