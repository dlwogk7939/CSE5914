import unittest
from unittest.mock import patch

import scrape_espn


def schedule_event(game_id, completed):
    return {
        "id": game_id,
        "date": "2025-10-22T00:00Z",
        "competitions": [{
            "status": {"type": {"completed": completed}},
            "competitors": [
                {"homeAway": "away", "team": {"id": "2"}},
                {"homeAway": "home", "team": {"id": "1"}},
            ],
        }],
    }


class ScrapeEspnTests(unittest.TestCase):
    def test_split_made_attempted_returns_integer_counts(self):
        for value, expected in [("10-17", (10, 17)), ("0-0", (0, 0))]:
            with self.subTest(value=value):
                self.assertEqual(scrape_espn.split_made_att(value), expected)

    def test_schedule_skips_unfinished_games_and_deduplicates_completed_games(self):
        completed = schedule_event("101", True)
        unfinished = schedule_event("102", False)
        with patch.object(scrape_espn, "get", side_effect=[
            {"events": [completed, unfinished]},
            {"events": [completed]},
        ]):
            games = scrape_espn.scrape_season_games(["1", "2"], 2026)

        self.assertEqual(games, {101: (101, "2025-10-22T00:00Z", 2026, 1, 2)})

    def test_schedule_without_events_returns_no_games(self):
        with patch.object(scrape_espn, "get", return_value={}):
            self.assertEqual(scrape_espn.scrape_season_games(["1"], 2026), {})
