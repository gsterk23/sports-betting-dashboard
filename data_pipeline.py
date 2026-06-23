from database import save_futures_odds, view_all_odds
import requests
import os
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv('ODDS_API_KEY')


def test_api_connection():
    """
    Tests that our API key works and shows
    what sports are currently available.
    """
    url = "https://api.the-odds-api.com/v4/sports"
    params = {
        'apiKey': API_KEY
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        sports = response.json()
        print(f"✅ API connection successful!")
        print(f"Credits remaining: {response.headers.get('x-requests-remaining')}")
        print(f"\nAvailable sports ({len(sports)} total):")
        for sport in sports:
            print(f"  {sport['key']:<40} {sport['title']}")
    else:
        print(f"❌ API error: {response.status_code}")
        print(response.text)
def get_futures_odds(sport_key, title, sport_label):
    """
    Pulls current futures odds for a given sport/market
    and saves them to the database.
    """
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        'apiKey': API_KEY,
        'regions': 'us',
        'markets': 'outrights',
        'oddsFormat': 'american'
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}")
        print(f"Credits remaining: {response.headers.get('x-requests-remaining')}")

        if not data:
            print("No futures data currently available.")
            return data

        event = data[0]
        bookmaker = event['bookmakers'][0]
        print(f"\nSportsbook: {bookmaker['title']}")
        print(f"Last updated: {bookmaker['last_update']}")

        for market in bookmaker['markets']:
            print(f"\nMarket: {market['key']}")
            outcomes = sorted(market['outcomes'], key=lambda x: x['price'])
            for outcome in outcomes[:10]:
                print(f"  {outcome['name']:<30} {outcome['price']:>6}")

            # --- Save to database ---
            save_futures_odds(
                sport=sport_label,
                market=title,
                odds_list=market['outcomes'],
                sportsbook=bookmaker['title']
            )

        return data
    else:
        print(f"❌ API error: {response.status_code}")
        print(response.text)
        return None

if __name__ == "__main__":
    test_api_connection()

    # Pull NFL Super Bowl futures
    get_futures_odds(
        'americanfootball_nfl_super_bowl_winner',
        'NFL SUPER BOWL WINNER ODDS',
        'NFL'
    )

    # Pull CFB Championship futures
    get_futures_odds(
        'americanfootball_ncaaf_championship_winner',
        'CFB CHAMPIONSHIP WINNER ODDS',
        'CFB'
    )

    # View what's saved in the database
    view_all_odds()