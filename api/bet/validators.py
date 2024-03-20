from rest_framework import serializers


class SpinValidator:
    @staticmethod
    def validate_numbers(values):
        for val in values:
            if int(val) < 0 or int(val) > 36:
                raise serializers.ValidationError(
                    {"non_field_errors": ["Invalid bet selections."]}, code=400
                )

    @staticmethod
    def validate_Win(value):
        SpinValidator.validate_numbers([value])

    @staticmethod
    def validate_Dozens(value):
        options = ["1st 12", "2nd 12", "3rd 12"]
        if value not in options:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )

    @staticmethod
    def validate_Column(value):
        options = ["Col1", "Col2", "Col3"]
        if value not in options:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )

    @staticmethod
    def validate_HighLow(value):
        options = ["1-18", "19-36"]
        if value not in options:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )

    @staticmethod
    def validate_OddEven(value):
        options = ["Odd", "Even"]
        if value not in options:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )

    @staticmethod
    def validate_Color(value):
        options = ["Red", "Black"]
        if value not in options:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )

    @staticmethod
    def validate_Split(value):
        vals = value.split("/")
        if len(vals) != 2:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_3Line(value):
        vals = value.split("/")
        if len(vals) != 3:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_Corner(value):
        vals = value.split("/")
        if len(vals) != 4:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_4(value):
        vals = value.split("/")
        if len(vals) != 4:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_Six(value):
        vals = value.split("/")
        if len(vals) != 6:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_Sectors(value):
        vals = value.split("/")
        print(vals, "/n/n")
        if len(vals) != 6:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)

    @staticmethod
    def validate_Neighbors(value):
        vals = value.split("/")
        if len(vals) != 5:
            raise serializers.ValidationError(
                {"non_field_errors": ["Invalid bet selections."]}, code=400
            )
        SpinValidator.validate_numbers(vals)
