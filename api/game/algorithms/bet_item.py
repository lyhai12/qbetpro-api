class BetItem:
    """
    Class BetItem: construct a betitem object
    """

    def __init__(
        self,
        id: str,
        game_id: str,
        market: str,
        game: str,
        stake: float,
        picks: str,
    ):
        self.id = id
        self.game_id = game_id
        self.market = market
        self.game = game
        self.stake = stake
        self.picks = picks
