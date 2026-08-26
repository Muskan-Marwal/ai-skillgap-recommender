import sqlite3
import json
import os
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

from app.models.schemas import (
    CandidateProfile,
    MatchResult,
    JobProfile,
    FeedbackLog,
    AdaptiveRoadmap,
    InterviewPrepKit
)
from app.core.config import settings

class DatabaseService:
    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Profiles table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                profile_id TEXT PRIMARY KEY,
                name TEXT,
                target_role TEXT,
                target_role_suggested TEXT,
                location_preference TEXT,
                profile_data TEXT,
                created_at TEXT,
                updated_at TEXT
            )
            """)

            # Cached Jobs table
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_cache (
                job_id TEXT PRIMARY KEY,
                role_query TEXT,
                title TEXT,
                company TEXT,
                location TEXT,
                is_remote INTEGER,
                job_data TEXT,
                fetched_at TEXT
            )
            """)

            # Match History table (T7)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS match_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id TEXT,
                target_role TEXT,
                match_timestamp TEXT,
                readiness_summary TEXT,
                top_match_score REAL,
                results_data TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(profile_id)
            )
            """)

            # Saved Roadmaps table (T8)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS roadmaps (
                profile_id TEXT PRIMARY KEY,
                target_role TEXT,
                roadmap_data TEXT,
                generated_at TEXT,
                FOREIGN KEY (profile_id) REFERENCES profiles(profile_id)
            )
            """)

            # Interview Prep cache table (T9)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS interview_prep (
                prep_id TEXT PRIMARY KEY,
                profile_id TEXT,
                job_id TEXT,
                prep_data TEXT,
                generated_at TEXT
            )
            """)

            # Feedback logging table (T13)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id TEXT,
                job_id TEXT,
                thumbs_up INTEGER,
                applied INTEGER,
                notes TEXT,
                timestamp TEXT
            )
            """)

            conn.commit()

    def save_profile(self, profile: CandidateProfile) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute("""
            INSERT INTO profiles (profile_id, name, target_role, target_role_suggested, location_preference, profile_data, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(profile_id) DO UPDATE SET
                name=excluded.name,
                target_role=excluded.target_role,
                target_role_suggested=excluded.target_role_suggested,
                location_preference=excluded.location_preference,
                profile_data=excluded.profile_data,
                updated_at=excluded.updated_at
            """, (
                profile.profile_id,
                profile.name,
                profile.target_role,
                profile.target_role_suggested,
                profile.location_preference,
                profile.model_dump_json(),
                profile.created_at or now,
                now
            ))
            conn.commit()

    def get_profile(self, profile_id: str) -> Optional[CandidateProfile]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT profile_data FROM profiles WHERE profile_id = ?", (profile_id,))
            row = cursor.fetchone()
            if row and row["profile_data"]:
                data = json.loads(row["profile_data"])
                return CandidateProfile(**data)
        return None

    def list_recent_profiles(self, limit: int = 10) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT profile_id, name, target_role, updated_at FROM profiles ORDER BY updated_at DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

    def delete_profile(self, profile_id: str) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM profiles WHERE profile_id = ?", (profile_id,))
            cursor.execute("DELETE FROM match_history WHERE profile_id = ?", (profile_id,))
            cursor.execute("DELETE FROM roadmaps WHERE profile_id = ?", (profile_id,))
            cursor.execute("DELETE FROM interview_prep WHERE profile_id = ?", (profile_id,))
            cursor.execute("DELETE FROM feedback_logs WHERE profile_id = ?", (profile_id,))
            conn.commit()
            return True

    def save_cached_jobs(self, role_query: str, jobs: List[JobProfile]) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            for job in jobs:
                cursor.execute("""
                INSERT OR REPLACE INTO job_cache (job_id, role_query, title, company, location, is_remote, job_data, fetched_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    job.id,
                    role_query.lower(),
                    job.title,
                    job.company,
                    job.location,
                    1 if job.is_remote else 0,
                    job.model_dump_json(),
                    now
                ))
            conn.commit()

    def get_cached_jobs(self, role_query: str, location: Optional[str] = None, limit: int = 60) -> List[JobProfile]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            query = """
            SELECT job_data FROM job_cache 
            WHERE (role_query = ? OR role_query LIKE ?)
            """
            params: List[Any] = [role_query.lower(), f"%{role_query.lower()}%"]
            
            if location and location.lower() not in ("remote", "all", "global"):
                query += " AND (location LIKE ? OR location LIKE '%Remote%' OR location LIKE '%Global%')"
                params.append(f"%{location}%")
                
            query += " ORDER BY fetched_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, tuple(params))
            rows = cursor.fetchall()
            jobs = []
            for r in rows:
                try:
                    jobs.append(JobProfile(**json.loads(r["job_data"])))
                except Exception:
                    pass
            return jobs

    def save_match_history(self, profile_id: str, target_role: str, matches: List[MatchResult]) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            
            ready_count = sum(1 for m in matches if m.readiness == "Ready")
            dev_count = sum(1 for m in matches if m.readiness == "Developing")
            gap_count = sum(1 for m in matches if m.readiness == "Skill Gap")
            top_score = matches[0].match_score if matches else 0.0
            
            readiness_summary = f"{ready_count} Ready | {dev_count} Developing | {gap_count} Skill Gap"
            results_json = json.dumps([m.model_dump() for m in matches])

            cursor.execute("""
            INSERT INTO match_history (profile_id, target_role, match_timestamp, readiness_summary, top_match_score, results_data)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                profile_id,
                target_role,
                now,
                readiness_summary,
                top_score,
                results_json
            ))
            conn.commit()
            return cursor.lastrowid

    def get_match_history(self, profile_id: str, limit: int = 15) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT id, profile_id, target_role, match_timestamp, readiness_summary, top_match_score, results_data
            FROM match_history
            WHERE profile_id = ?
            ORDER BY id DESC LIMIT ?
            """, (profile_id, limit))
            rows = cursor.fetchall()
            history = []
            for r in rows:
                item = dict(r)
                if item["results_data"]:
                    item["results"] = json.loads(item["results_data"])
                    del item["results_data"]
                history.append(item)
            return history

    def save_roadmap(self, profile_id: str, target_role: str, roadmap: AdaptiveRoadmap) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute("""
            INSERT OR REPLACE INTO roadmaps (profile_id, target_role, roadmap_data, generated_at)
            VALUES (?, ?, ?, ?)
            """, (
                profile_id,
                target_role,
                roadmap.model_dump_json(),
                now
            ))
            conn.commit()

    def get_roadmap(self, profile_id: str) -> Optional[AdaptiveRoadmap]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT roadmap_data FROM roadmaps WHERE profile_id = ?", (profile_id,))
            row = cursor.fetchone()
            if row and row["roadmap_data"]:
                return AdaptiveRoadmap(**json.loads(row["roadmap_data"]))
        return None

    def save_interview_prep(self, profile_id: str, job_id: str, prep: InterviewPrepKit) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            prep_id = f"{profile_id}_{job_id}"
            now = datetime.now(timezone.utc).isoformat()
            cursor.execute("""
            INSERT OR REPLACE INTO interview_prep (prep_id, profile_id, job_id, prep_data, generated_at)
            VALUES (?, ?, ?, ?, ?)
            """, (
                prep_id,
                profile_id,
                job_id,
                prep.model_dump_json(),
                now
            ))
            conn.commit()

    def get_interview_prep(self, profile_id: str, job_id: str) -> Optional[InterviewPrepKit]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            prep_id = f"{profile_id}_{job_id}"
            cursor.execute("SELECT prep_data FROM interview_prep WHERE prep_id = ?", (prep_id,))
            row = cursor.fetchone()
            if row and row["prep_data"]:
                return InterviewPrepKit(**json.loads(row["prep_data"]))
        return None

    def log_feedback(self, log: FeedbackLog) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO feedback_logs (profile_id, job_id, thumbs_up, applied, notes, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                log.profile_id,
                log.job_id,
                1 if log.thumbs_up else (0 if log.thumbs_up is False else None),
                1 if log.applied else 0,
                log.notes,
                log.timestamp or datetime.now(timezone.utc).isoformat()
            ))
            conn.commit()

    def get_feedback_logs(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM feedback_logs ORDER BY id DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

db_service = DatabaseService()
