from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Optional, Dict, Any, List
from datetime import datetime

@dataclass
class JobPost:
    platform: str
    title: str
    company: str
    location: str
    url: str  # Direct redirection link to the job opening
    company_website: Optional[str] = None
    company_logo: Optional[str] = None
    company_description: Optional[str] = None
    company_industry: Optional[str] = None
    experience: Optional[str] = None
    salary: Optional[str] = None
    date_posted: Optional[str] = None
    job_type: Optional[str] = None
    is_remote: bool = False
    workplace_type: str = "Onsite"  # "Remote", "Hybrid", or "Onsite"
    skills: List[str] = field(default_factory=list)
    description: Optional[str] = None
    status: str = "Active"  # "Active" or "Closed"
    scraped_at: str = ""

    def __post_init__(self):
        if not self.scraped_at:
            self.scraped_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.title = self.title.strip() if self.title else "Untitled Opening"
        self.company = self.company.strip() if self.company else "Unknown Company"
        self.location = self.location.strip() if self.location else "Not Specified"
        self.url = self.url.strip() if self.url else ""
        if self.company_website:
            self.company_website = self.company_website.strip()
            if self.company_website and not self.company_website.startswith("http"):
                self.company_website = "https://" + self.company_website

        # Classify workplace type (Remote, Hybrid, Onsite)
        loc_lower = (self.location or "").lower()
        title_lower = (self.title or "").lower()
        desc_lower = (self.description or "").lower()[:250]

        if self.workplace_type not in ["Remote", "Hybrid", "Onsite"]:
            self.workplace_type = "Onsite"

        if "hybrid" in loc_lower or "hybrid" in title_lower or "hybrid" in desc_lower:
            self.workplace_type = "Hybrid"
        elif (
            self.is_remote
            or "remote" in loc_lower
            or "home based" in loc_lower
            or "telecommute" in loc_lower
            or "anywhere" in loc_lower
            or "remote" in title_lower
        ):
            self.workplace_type = "Remote"
            self.is_remote = True
        elif not self.workplace_type or self.workplace_type == "Onsite":
            self.workplace_type = "Onsite"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def is_valid(self) -> bool:
        return bool(self.url and self.title)
