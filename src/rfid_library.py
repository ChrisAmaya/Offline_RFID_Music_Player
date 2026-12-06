#!/usr/bin/env python3
"""Database-backed RFID tag to album/playlist mapping."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from src.album_tracklist import build_tracklist_file, discover_album_track_order


AUDIO_SUFFIXES = {".mp3", ".m4a", ".flac", ".wav", ".ogg"}


def clear_library(db_path: Path) -> None:
    """Remove all tag mappings and album content while preserving the schema."""
    db_path = db_path.expanduser().resolve()
    initialize_database(db_path)
    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("DELETE FROM tag_mappings")
        db.execute("DELETE FROM content_entries")
        db.execute("DELETE FROM content")
        db.commit()


def normalize_tag_id(tag_id: object) -> str:
    """Normalize decimal or hexadecimal RFID serial input to decimal text."""
    if isinstance(tag_id, int):
        if tag_id < 0:
            raise ValueError("RFID tag ID cannot be negative")
        return str(tag_id)

    value = str(tag_id).strip()
    if not value:
        raise ValueError("tag_id is required")

    compact = value.replace(":", "").replace("-", "").replace(" ", "")
    try:
        if value.lower().startswith("0x"):
            return str(int(value, 16))
        if any(character.isalpha() for character in compact) or any(separator in value for separator in ":- "):
            return str(int(compact, 16))
        return str(int(value, 10))
    except ValueError as exc:
        raise ValueError(
            f"Invalid RFID tag ID {value!r}; use decimal or hexadecimal bytes such as 35:49:C0:A4"
        ) from exc


def initialize_database(db_path: Path) -> None:
    """Create the RFID library schema if it does not already exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as db:
        db.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                kind TEXT NOT NULL,
                path TEXT,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS content_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content_id INTEGER NOT NULL,
                path TEXT NOT NULL,
                title TEXT,
                sort_order INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(content_id) REFERENCES content(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS tag_mappings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_id TEXT NOT NULL UNIQUE,
                content_id INTEGER NOT NULL,
                FOREIGN KEY(content_id) REFERENCES content(id)
            );
            """
        )


def ensure_tracklist(album_dir: Path) -> Path:
    """Return an album tracklist, creating it when it is absent."""
    album_dir = album_dir.expanduser().resolve()
    if not album_dir.is_dir():
        raise FileNotFoundError(f"Album directory not found: {album_dir}")

    tracklist_path = album_dir / "tracklist.txt"
    discovered_tracks = discover_album_track_order(album_dir)
    supported_tracks = [
        track for track in discovered_tracks
        if track.suffix.lower() in AUDIO_SUFFIXES
    ]
    if not supported_tracks:
        raise FileNotFoundError(f"No supported audio files found in {album_dir}")

    tracklist_needs_refresh = True
    if tracklist_path.is_file():
        entries = [
            Path(line.strip()).expanduser().resolve()
            for line in tracklist_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        tracklist_needs_refresh = entries != [track.resolve() for track in supported_tracks]

    if tracklist_needs_refresh:
        build_tracklist_file(album_dir, tracklist_path)

    if not tracklist_path.is_file():
        raise FileNotFoundError(f"Tracklist could not be created: {tracklist_path}")
    return tracklist_path.resolve()


def _content_id_for_directory(db: sqlite3.Connection, album_dir: Path) -> Optional[int]:
    row = db.execute(
        "SELECT id FROM content WHERE kind = 'album' AND path = ? ORDER BY id LIMIT 1",
        (str(album_dir),),
    ).fetchone()
    return row[0] if row else None


def register_tag(tag_id: str, album_dir: Path, db_path: Path) -> Path:
    """Map a unique RFID tag to an album directory and return its tracklist."""
    normalized_tag = normalize_tag_id(tag_id)

    album_dir = album_dir.expanduser().resolve()
    tracklist_path = ensure_tracklist(album_dir)
    initialize_database(db_path)

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        content_id = _content_id_for_directory(db, album_dir)
        if content_id is None:
            cursor = db.execute(
                "INSERT INTO content (name, kind, path, description) VALUES (?, 'album', ?, ?)",
                (album_dir.name, str(album_dir), f"Album directory: {album_dir}"),
            )
            content_id = cursor.lastrowid

        db.execute(
            "INSERT INTO tag_mappings (tag_id, content_id) VALUES (?, ?) "
            "ON CONFLICT(tag_id) DO UPDATE SET content_id = excluded.content_id",
            (normalized_tag, content_id),
        )
        db.commit()

    return tracklist_path


def playlist_for_tag(tag_id: str, db_path: Path) -> Optional[Path]:
    """Resolve an RFID tag to its existing tracklist, or return None."""
    normalized_tag = normalize_tag_id(tag_id)
    initialize_database(db_path)
    with sqlite3.connect(db_path) as db:
        row = db.execute(
            "SELECT content.path FROM tag_mappings "
            "JOIN content ON content.id = tag_mappings.content_id "
            "WHERE tag_mappings.tag_id = ? AND content.kind = 'album'",
            (normalized_tag,),
        ).fetchone()

    if not row:
        return None

    album_dir = Path(row[0]).expanduser().resolve()
    try:
        return ensure_tracklist(album_dir)
    except (FileNotFoundError, OSError):
        return None
