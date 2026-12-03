from __future__ import annotations

import json
import logging
from scrapers.skill_models import SkillProfile

logger = logging.getLogger(__name__)

def export_skills_to_json(profile: SkillProfile, file_path: str):
    try:
        with open(file_path, mode="w", encoding="utf-8") as f:
            json.dump(profile.to_dict(), f, indent=2, ensure_ascii=False)
        logger.info(f"Successfully exported skills profile to JSON: {file_path}")
    except Exception as e:
        logger.error(f"Failed to export skills JSON: {e}")
        raise
