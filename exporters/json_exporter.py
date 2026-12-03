from __future__ import annotations

import json
import logging
from typing import List, Dict, Any
from scrapers.models import JobPost

logger = logging.getLogger(__name__)

def export_to_json(jobs: List[JobPost], file_path: str, metadata: Dict[str, Any] = None):
    try:
        data = {
            "metadata": metadata or {},
            "total_openings": len(jobs),
            "jobs": [job.to_dict() for job in jobs]
        }
        with open(file_path, mode="w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Successfully exported {len(jobs)} jobs to JSON: {file_path}")
    except Exception as e:
        logger.error(f"Failed to export JSON to {file_path}: {e}")
        raise
