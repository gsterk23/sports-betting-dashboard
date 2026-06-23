from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class FuturesOdds(Base):
    """
    Stores futures odds snapshots over time.
    Each row = one team's odds for one market on one date.
    """
    __tablename__ = 'futures_odds'

    id = Column(Integer, primary_key=True, autoincrement=True)
    sport = Column(String)          # e.g. 'NFL' or 'CFB'
    market = Column(String)          # e.g. 'Super Bowl Winner'
    team = Column(String)            # e.g. 'Los Angeles Rams'
    odds = Column(Integer)           # American odds, e.g. 550
    sportsbook = Column(String)      # e.g. 'FanDuel'
    pulled_at = Column(DateTime, default=datetime.utcnow)

class GameOdds(Base):
    """
    Stores spread, moneyline, and over/under odds for individual games.
    """
    __tablename__ = 'game_odds'

    id = Column(Integer, primary_key=True, autoincrement=True)
    sport = Column(String)
    home_team = Column(String)
    away_team = Column(String)
    commence_time = Column(String)
    spread_home = Column(Float)
    spread_home_odds = Column(Integer)
    spread_away = Column(Float)
    spread_away_odds = Column(Integer)
    moneyline_home = Column(Integer)
    moneyline_away = Column(Integer)
    total_points = Column(Float)
    over_odds = Column(Integer)
    under_odds = Column(Integer)
    sportsbook = Column(String)
    pulled_at = Column(DateTime, default=datetime.utcnow)

# Create the database engine — this creates a local file called sports_betting.db
engine = create_engine('sqlite:///sports_betting.db')

# Create all tables defined above
Base.metadata.create_all(engine)

# Session factory — used to add/query data
Session = sessionmaker(bind=engine)



def save_futures_odds(sport, market, odds_list, sportsbook):
    """
    Saves a list of team/odds pairs to the database.
    odds_list should be a list of dicts like:
    [{'name': 'Los Angeles Rams', 'price': 550}, ...]
    """
    session = Session()

    for outcome in odds_list:
        record = FuturesOdds(
            sport=sport,
            market=market,
            team=outcome['name'],
            odds=outcome['price'],
            sportsbook=sportsbook
        )
        session.add(record)

    session.commit()
    session.close()
    print(f"✅ Saved {len(odds_list)} records to database for {sport} - {market}")


def view_all_odds():
    """
    Quick function to view everything currently in the database.
    """
    session = Session()
    records = session.query(FuturesOdds).all()

    print(f"\nTotal records in database: {len(records)}")
    for r in records[-10:]:  # show last 10
        print(f"  {r.sport:<6} {r.market:<25} {r.team:<30} {r.odds:>6} ({r.sportsbook}) - {r.pulled_at}")

    session.close()