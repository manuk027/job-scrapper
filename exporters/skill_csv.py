from __future__ import annotations

import csv
import logging
from typing import List
from scrapers.skill_models import SkillItem

logger = logging.getLogger(__name__)

def export_skills_to_csv(skills: List[SkillItem], file_path: str, role: str):
    fieldnames = [
        "Role",
        "Level",
        "Skill_Name",
        "Category",
        "Importance",
        "Demand_Frequency",
        "Description",
        "Sample_Project",
        "Learning_URL"
    ]

    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for s in skills:
                writer.writerow({
                    "Role": role,
                    "Level": s.level,
                    "Skill_Name": s.name,
                    "Category": s.category,
                    "Importance": s.importance,
                    "Demand_Frequency": s.demand_frequency or "",
                    "Description": s.description,
                    "Sample_Project": s.sample_project or "",
                    "Learning_URL": s.learning_url or ""
                })
        logger.info(f"Successfully exported {len(skills)} skills to CSV: {file_path}")
    except Exception as e:
        logger.error(f"Failed to export skills CSV: {e}")
        raise
