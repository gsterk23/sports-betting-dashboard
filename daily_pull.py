"""
Daily scheduled pull of sports betting futures odds.
This script is designed to be run automatically once per day
via Windows Task Scheduler.
"""
import requests
import os
from datetime import datetime
from dotenv import load_dotenv
from database import save_futures_odds, GameOdds, Session

load_dotenv()
API_KEY = os.getenv('ODDS_API_KEY')

LOG_FILE = "pipeline_log.txt"


def log(message):
    """Writes a timestamped message to both console and a log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_message = f"[{timestamp}] {message}"
    print(full_message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(full_message + "\n")


def pull_futures_odds(sport_key, title, sport_label):
    """
    Pulls current futures odds for a given sport/market
    and saves them to the database. Logs everything.
    """
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        'apiKey': API_KEY,
        'regions': 'us',
        'markets': 'outrights',
        'oddsFormat': 'american'
    }

    try:
        response = requests.get(url, params=params, timeout=15)

        if response.status_code == 200:
            data = response.json()
            credits_left = response.headers.get('x-requests-remaining')

            if not data:
                log(f"⚠️  {title}: No data currently available.")
                return

            event = data[0]
            bookmaker = event['bookmakers'][0]

            total_saved = 0
            for market in bookmaker['markets']:
                save_futures_odds(
                    sport=sport_label,
                    market=title,
                    odds_list=market['outcomes'],
                    sportsbook=bookmaker['title']
                )
                total_saved += len(market['outcomes'])

            log(f"✅ {title}: Saved {total_saved} records. Credits remaining: {credits_left}")
        else:
            log(f"❌ {title}: API error {response.status_code} - {response.text}")

    except Exception as e:
        log(f"❌ {title}: Exception occurred - {str(e)}")


def pull_game_odds(sport_key, sport_label):
    """
    Pulls current spread, moneyline, and over/under odds
    for upcoming games. Returns empty if season hasn't started.
    """
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        'apiKey': API_KEY,
        'regions': 'us',
        'markets': 'h2h,spreads,totals',  # h2h = moneyline
        'oddsFormat': 'american'
    }

    try:
        response = requests.get(url, params=params, timeout=15)

        if response.status_code == 200:
            games = response.json()
            credits_left = response.headers.get('x-requests-remaining')

            if not games:
                log(f"⚠️  {sport_label} games: No games currently scheduled.")
                return

            session = Session()
            total_saved = 0

            for game in games:
                home_team = game['home_team']
                away_team = game['away_team']
                commence_time = game['commence_time']

                if not game['bookmakers']:
                    continue

                bookmaker = game['bookmakers'][0]
                sportsbook_name = bookmaker['title']

                spread_home = spread_away = None
                spread_home_odds = spread_away_odds = None
                ml_home = ml_away = None
                total_points = None
                over_odds = under_odds = None

                for market in bookmaker['markets']:
                    if market['key'] == 'spreads':
                        for outcome in market['outcomes']:
                            if outcome['name'] == home_team:
                                spread_home = outcome['point']
                                spread_home_odds = outcome['price']
                            else:
                                spread_away = outcome['point']
                                spread_away_odds = outcome['price']

                    elif market['key'] == 'h2h':
                        for outcome in market['outcomes']:
                            if outcome['name'] == home_team:
                                ml_home = outcome['price']
                            else:
                                ml_away = outcome['price']

                    elif market['key'] == 'totals':
                        for outcome in market['outcomes']:
                            total_points = outcome['point']
                            if outcome['name'] == 'Over':
                                over_odds = outcome['price']
                            else:
                                under_odds = outcome['price']

                record = GameOdds(
                    sport=sport_label,
                    home_team=home_team,
                    away_team=away_team,
                    commence_time=commence_time,
                    spread_home=spread_home,
                    spread_home_odds=spread_home_odds,
                    spread_away=spread_away,
                    spread_away_odds=spread_away_odds,
                    moneyline_home=ml_home,
                    moneyline_away=ml_away,
                    total_points=total_points,
                    over_odds=over_odds,
                    under_odds=under_odds,
                    sportsbook=sportsbook_name
                )
                session.add(record)
                total_saved += 1

            session.commit()
            session.close()
            log(f"✅ {sport_label} games: Saved {total_saved} games. Credits remaining: {credits_left}")

        else:
            log(f"❌ {sport_label} games: API error {response.status_code} - {response.text}")

    except Exception as e:
        log(f"❌ {sport_label} games: Exception occurred - {str(e)}")


def run_daily_pull():
    """
    Main function that runs all our daily data pulls.
    This is the function Task Scheduler will trigger.
    """
    log("=" * 60)
    log("Starting daily sports betting data pull")
    log("=" * 60)

    # Futures odds — available year round
    pull_futures_odds(
        'americanfootball_nfl_super_bowl_winner',
        'NFL Super Bowl Winner',
        'NFL'
    )

    pull_futures_odds(
        'americanfootball_ncaaf_championship_winner',
        'CFB Championship Winner',
        'CFB'
    )

    # Weekly game odds — empty until season starts, auto-populates in September
    pull_game_odds('americanfootball_nfl', 'NFL')
    pull_game_odds('americanfootball_ncaaf', 'CFB')

    log("Daily pull complete.\n")


if __name__ == "__main__":
    run_daily_pull()
