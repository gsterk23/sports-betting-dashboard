# 🏈 Sports Betting Intelligence Dashboard

🔗 **https://app.powerbi.com/view?r=eyJrIjoiYWU4ODk1MGMtMmUwYy00NDIwLWEyNjAtMmEwMGQ5MjljOTJhIiwidCI6IjUyMTdlMGU3LTUzOWQtNDU2My1iMWJmLTdjNmRjZjA3NGY5MSIsImMiOjZ9**

An automated data pipeline and Power BI dashboard tracking live sports betting 
odds for NFL and college football.

## Overview

This project pulls live odds data (spreads, moneylines, over/unders, and 
championship futures) from a sports odds API, stores it in a SQL database, 
and visualizes it through an interactive, dark-themed Power BI dashboard.

## Features

- **Automated daily data pipeline** — pulls fresh odds data every day via 
  Windows Task Scheduler
- **Historical odds tracking** — builds a time-series dataset of how odds 
  shift over the season
- **Two-page Power BI dashboard:**
  - Page 1: Championship futures odds (NFL Super Bowl, CFB Championship) 
    with dynamically updating "current favorite" KPI cards
  - Page 2: Live game-level odds (spreads, moneylines, over/unders) for both 
    NFL and CFB
- **Custom dark theme** with conditional formatting for a professional, 
  sportsbook-style UI
- **Full error handling and logging** for pipeline reliability

## Tech Stack

- **Python** — data pipeline and API integration
- **SQLAlchemy / SQLite** — database ORM and storage
- **Power BI / DAX** — dashboard and data visualization
- **The Odds API** — live sports betting data source
- **Windows Task Scheduler** — pipeline automation

## How It Works

1. `daily_pull.py` calls The Odds API for NFL and CFB futures and game odds
2. Data is cleaned and saved to a local SQLite database via `database.py`
3. Windows Task Scheduler runs this script automatically once per day
4. Power BI connects to the database using a Python script connector and 
   visualizes the data across two dashboard pages

## Setup

### Install dependencies
```bash
pip install -r requirements.txt
```

### Set up your API key
Create a `.env` file in the project root:

ODDS_API_KEY=your_api_key_here

Get a free API key at [the-odds-api.com](https://the-odds-api.com)

### Run the pipeline
```bash
python daily_pull.py
```

### Connect Power BI
Use Power BI's Python script data connector to query the local SQLite database 
(`sports_betting.db`) and load the `futures_odds` and `game_odds` tables.

## Database Schema

**futures_odds** — championship/award odds snapshots over time
- sport, market, team, odds, sportsbook, pulled_at

**game_odds** — individual game betting lines
- sport, home_team, away_team, commence_time, spread_home, spread_away, 
  moneyline_home, moneyline_away, total_points, over_odds, under_odds, 
  sportsbook, pulled_at

## Notes

This project was built during the 2026 NFL/CFB offseason, so initial data 
includes championship futures odds. Live weekly game odds populate 
automatically once each season's schedule is released and games approach.