"""
utils.py - Shared utility functions
"""

from __future__ import annotations

import os


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    """Return True if *filename* has an allowed extension."""
    return (
        "." in filename
        and filename.rsplit(".", 1)[-1].lower() in allowed_extensions
    )


def get_file_size_mb(path: str) -> float:
    """Return the size of *path* in megabytes."""
    return os.path.getsize(path) / (1024 * 1024)


def clean_uploads(upload_folder: str, max_age_seconds: int = 3600) -> int:
    """
    Remove files older than *max_age_seconds* from *upload_folder*.
    Returns the number of files deleted.
    Useful as a periodic cleanup task.
    """
    import time

    now     = time.time()
    deleted = 0

    for fname in os.listdir(upload_folder):
        fpath = os.path.join(upload_folder, fname)
        if os.path.isfile(fpath):
            age = now - os.path.getmtime(fpath)
            if age > max_age_seconds:
                try:
                    os.remove(fpath)
                    deleted += 1
                except OSError:
                    pass

    return deleted
