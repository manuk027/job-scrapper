from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional

@dataclass
class SkillItem:
    name: str
    category: str
    level: str  # "Beginner", "Intermediate", "Experienced"
    importance: str  # "Core / Must-Have", "Important", "Advanced / Specialized"
    description: str
    demand_frequency: Optional[str] = None  # e.g. "88% of openings"
    learning_url: Optional[str] = None     # Redirection link to docs/tutorials
    sample_project: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class SkillProfile:
    role: str
    total_skills: int = 0
    beginner_skills: List[SkillItem] = field(default_factory=list)
    intermediate_skills: List[SkillItem] = field(default_factory=list)
    experienced_skills: List[SkillItem] = field(default_factory=list)
    market_insights: Dict[str, Any] = field(default_factory=dict)
    scraped_at: str = ""

    def get_by_level(self, level: str) -> List[SkillItem]:
        lvl = level.lower().strip()
        if "beg" in lvl:
            return self.beginner_skills
        elif "inter" in lvl or "mid" in lvl:
            return self.intermediate_skills
        elif "exp" in lvl or "adv" in lvl or "sen" in lvl:
            return self.experienced_skills
        else:
            return self.beginner_skills + self.intermediate_skills + self.experienced_skills

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "total_skills": len(self.beginner_skills) + len(self.intermediate_skills) + len(self.experienced_skills),
            "beginner_skills": [s.to_dict() for s in self.beginner_skills],
            "intermediate_skills": [s.to_dict() for s in self.intermediate_skills],
            "experienced_skills": [s.to_dict() for s in self.experienced_skills],
            "market_insights": self.market_insights,
            "scraped_at": self.scraped_at
        }
