from __future__ import annotations

import csv
import logging
from typing import List
from scrapers.models import JobPost

logger = logging.getLogger(__name__)

def export_to_csv(jobs: List[JobPost], file_path: str):
    fieldnames = [
        "Platform",
        "Job Role",
        "Company",
        "Job Location",
        "Job Type",
        "Workplace Type",
        "Salary",
        "Experience",
        "Skills",
        "Status",
        "Apply Link",
        "Company Website",
        "Company Industry",
        "Date Posted",
        "Scraped At"
    ]

    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for job in jobs:
                raw_exp = job.experience
                if isinstance(raw_exp, list):
                    exp_clean = ", ".join(str(e).strip("'\" ") for e in raw_exp)
                elif isinstance(raw_exp, str) and raw_exp.startswith("[") and raw_exp.endswith("]"):
                    exp_clean = raw_exp.strip("[]'\" ")
                else:
                    exp_clean = str(raw_exp) if raw_exp else "Not Specified"

                writer.writerow({
                    "Platform": job.platform,
                    "Job Role": job.title,
                    "Company": job.company,
                    "Job Location": job.location,
                    "Job Type": job.job_type or "Full Time",
                    "Workplace Type": getattr(job, "workplace_type", "Onsite"),
                    "Salary": job.salary or "Not Disclosed",
                    "Experience": exp_clean,
                    "Skills": ", ".join(job.skills) if job.skills else "Not Specified",
                    "Status": getattr(job, "status", "Active"),
                    "Apply Link": job.url,
                    "Company Website": job.company_website or "",
                    "Company Industry": job.company_industry or "",
                    "Date Posted": str(job.date_posted or ""),
                    "Scraped At": job.scraped_at
                })
        logger.info(f"Successfully exported {len(jobs)} jobs to CSV: {file_path}")
    except Exception as e:
        logger.error(f"Failed to export CSV to {file_path}: {e}")
        raise
