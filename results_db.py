#!/usr/bin/env python3
"""
RESULTS DATABASE (SQLite)
Stores parlay predictions and actual results for calibration and reporting.
"""

import sqlite3
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
import os


class ResultsDB:
    def __init__(self, db_path: str = "data/results.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self._init_schema()

    def _init_schema(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                source TEXT,
                player TEXT NOT NULL,
                team TEXT,
                opponent TEXT,
                market TEXT NOT NULL,
                line REAL NOT NULL,
                recommendation TEXT NOT NULL,
                confidence REAL,
                game_id TEXT,
                parlay_id TEXT,
                parlay_name TEXT,
                week INTEGER,
                sport TEXT DEFAULT 'NFL'
            );
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prediction_id INTEGER,
                ts TEXT NOT NULL,
                player TEXT NOT NULL,
                team TEXT,
                market TEXT NOT NULL,
                line REAL,
                recommendation TEXT,
                actual REAL,
                hit INTEGER, -- 1 hit, 0 miss, NULL unknown
                game_id TEXT,
                event_date TEXT,
                FOREIGN KEY(prediction_id) REFERENCES predictions(id)
            );
            """
        )
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_predictions_player ON predictions(player);
            """
        )
        cur.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_results_player ON results(player);
            """
        )
        self.conn.commit()

    def insert_prediction(self, row: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        ts = row.get('ts') or datetime.now().isoformat()
        cur.execute(
            """
            INSERT INTO predictions (ts, source, player, team, opponent, market, line, recommendation, confidence,
                                     game_id, parlay_id, parlay_name, week, sport)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ts,
                row.get('source'),
                row['player'],
                row.get('team'),
                row.get('opponent'),
                row['market'],
                float(row['line']),
                row.get('recommendation', 'OVER'),
                float(row.get('confidence', 0.0)),
                row.get('game_id'),
                row.get('parlay_id'),
                row.get('parlay_name'),
                row.get('week'),
                row.get('sport', 'NFL')
            )
        )
        self.conn.commit()
        return cur.lastrowid

    def insert_result(self, prediction_id: Optional[int], row: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        ts = row.get('ts') or datetime.now().isoformat()
        actual = row.get('actual')
        hit_val = None
        if actual is not None:
            try:
                actual_f = float(actual)
                line_f = float(row.get('line')) if row.get('line') is not None else None
                rec = (row.get('recommendation') or 'OVER').upper()
                if line_f is not None:
                    hit_val = 1 if (actual_f > line_f if rec == 'OVER' else actual_f < line_f) else 0
                actual = actual_f
            except Exception:
                pass

        cur.execute(
            """
            INSERT INTO results (prediction_id, ts, player, team, market, line, recommendation, actual, hit, game_id, event_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prediction_id,
                ts,
                row['player'],
                row.get('team'),
                row['market'],
                float(row.get('line')) if row.get('line') is not None else None,
                row.get('recommendation'),
                actual,
                hit_val,
                row.get('game_id'),
                row.get('event_date')
            )
        )
        self.conn.commit()
        return cur.lastrowid

    def get_summary(self) -> Dict[str, Any]:
        cur = self.conn.cursor()
        summary: Dict[str, Any] = {}
        cur.execute("SELECT COUNT(1) FROM predictions")
        summary['predictions'] = cur.fetchone()[0]
        cur.execute("SELECT COUNT(1) FROM results WHERE hit IS NOT NULL")
        completed = cur.fetchone()[0]
        summary['scored_results'] = completed
        cur.execute("SELECT SUM(hit) FROM results WHERE hit IS NOT NULL")
        hits = cur.fetchone()[0] or 0
        summary['hits'] = hits
        summary['misses'] = completed - hits
        summary['hit_rate'] = (hits / completed * 100.0) if completed > 0 else 0.0
        return summary

    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    db = ResultsDB()
    pid = db.insert_prediction({
        'source': 'test', 'player': 'Test Player', 'market': 'receptions', 'line': 5.5,
        'recommendation': 'OVER', 'confidence': 72.0
    })
    db.insert_result(pid, {'player': 'Test Player', 'market': 'receptions', 'line': 5.5, 'recommendation': 'OVER', 'actual': 7})
    print(db.get_summary())
    db.close()
