from __future__ import annotations

import re
from typing import List, Optional

# Core functional disciplines with matching terms and forbidden conflicts
# Ordered from more specific disciplines to general ones so e.g. "QA Engineer" matches "qa" before "developer".
FUNCTIONAL_DISCIPLINES = {
    "qa": {
        "match_terms": {
            "qa", "sdet", "quality assurance", "tester", "testers", "testing",
            "test engineer", "qa engineer", "automation engineer"
        },
        "forbidden_conflicts": {
            "recruiter", "sales", "account executive", "marketing", "designer", "artist", "hr"
        }
    },
    "scientist": {
        "match_terms": {"scientist", "scientists", "researcher", "researchers"},
        "forbidden_conflicts": {
            "entry", "operator", "clerk", "analyst", "analysts", "sales", "recruiter", "hr", "marketing"
        }
    },
    "analyst": {
        "match_terms": {"analyst", "analysts", "analytics"},
        "forbidden_conflicts": {
            "business development", "sales", "recruiter", "account executive", "marketing", "hr"
        }
    },
    "manager": {
        "match_terms": {"manager", "managers", "director", "vp", "head"},
        "forbidden_conflicts": {
            "designer", "designers", "artist", "animators", "intern", "recruiter", "sales"
        }
    },
    "developer": {
        "match_terms": {
            "developer", "developers", "development", "programmer", "programmers", "engineer", "engineers",
            "engineering", "coder", "coders", "dev", "devs", "architect", "architects",
            "tech lead", "technical lead", "technical artist", "gameplay engineer",
            "sde", "sde1", "sde2", "sde3", "sde-1", "sde-2"
        },
        "forbidden_conflicts": {
            "designer", "designers", "producer", "producers", "artist", "artists",
            "animator", "animators", "writer", "writers", "recruiter", "recruiters",
            "sales", "account executive", "marketing", "customer support", "community support",
            "community specialist", "support specialist", "specialist", "specialists",
            "analyst", "analysts", "qa", "tester", "testers", "hr"
        }
    },
    "designer": {
        "match_terms": {"designer", "designers", "design", "level designer", "game designer"},
        "forbidden_conflicts": {
            "developer", "developers", "programmer", "programmers", "engineer", "engineers",
            "producer", "sales", "account executive", "recruiter"
        }
    },
    "producer": {
        "match_terms": {"producer", "producers", "production", "game producer"},
        "forbidden_conflicts": {
            "developer", "developers", "programmer", "programmers", "engineer", "engineers",
            "designer", "designers", "artist", "animator"
        }
    },
    "artist": {
        "match_terms": {"artist", "artists", "animator", "animators", "art", "3d artist", "2d artist"},
        "forbidden_conflicts": {
            "developer", "developers", "programmer", "programmers", "engineer", "engineers",
            "producer", "sales", "account executive", "recruiter"
        }
    }
}

# Domain vocabulary and synonyms
DOMAIN_MAPPINGS = {
    "game": {
        "game", "games", "gaming", "gameplay", "unity", "unreal", "godot",
        "phaser", "pixi", "defold", "lumen", "rendering", "graphics programmer",
        "game engine", "game programmer", "game developer", "game software"
    },
    "gaming": {
        "game", "games", "gaming", "gameplay", "unity", "unreal", "godot",
        "phaser", "pixi", "defold", "lumen", "rendering", "graphics programmer", "game engine"
    },
    "unity": {"unity", "game", "gaming"},
    "unreal": {"unreal", "ue4", "ue5", "game", "gaming"},
    "python": {"python", "django", "fastapi", "flask", "pyspark"},
    "javascript": {"javascript", "js", "typescript", "ts", "react", "node", "nodejs", "vue", "angular", "frontend"},
    "frontend": {"frontend", "front-end", "front end", "react", "vue", "angular", "javascript", "ui developer"},
    "backend": {"backend", "back-end", "back end", "server side", "node", "django", "fastapi", "spring", "golang", "java"},
    "fullstack": {"fullstack", "full stack", "full-stack"},
    "full stack": {"fullstack", "full stack", "full-stack"},
    "full-stack": {"fullstack", "full stack", "full-stack"},
    "ui/ux": {"ui", "ux", "ui/ux", "user interface", "user experience", "product design"},
    "ml": {"machine learning", "ml", "deep learning", "ai", "artificial intelligence", "data science"},
    "machine learning": {"machine learning", "ml", "deep learning", "ai", "artificial intelligence"},
    "devops": {"devops", "dev-ops", "site reliability", "sre", "cloud engineer", "infrastructure"}
}


def _word_in_text(term: str, text: str, word_set: set) -> bool:
    """
    Checks if a term exists as a distinct whole word (never as a partial substring like 'unity' in 'community').
    """
    clean_term = term.lower().strip()
    if not clean_term:
        return False
    if " " in clean_term or "-" in clean_term or "/" in clean_term:
        pattern = r"\b" + re.escape(clean_term) + r"\b"
        return bool(re.search(pattern, text))
    return clean_term in word_set


def is_job_strictly_relevant(
    title: str,
    query: str,
    skills: Optional[List[str]] = None,
    description: Optional[str] = None
) -> bool:
    """
    Validates whether a job opening strictly matches the user's intended role.
    Ensures that for a query like 'Game Developer', the scraped title genuinely matches
    the game development engineering role and rejects non-developer disciplines (e.g. Designer,
    Producer, Animator, UI/UX Artist, Community Support Specialist, Account Executive).
    """
    if not query or not query.strip():
        return True

    title_clean = title.lower().strip()
    query_clean = query.lower().strip()
    title_words = set(re.findall(r"\b[a-z0-9+#.-]+\b", title_clean))
    query_words = set(re.findall(r"\b[a-z0-9+#.-]+\b", query_clean))

    # 1. Exact full phrase match
    if _word_in_text(query_clean, title_clean, title_words):
        return True

    # 2. Identify target functional discipline in query
    target_discipline_key = None
    target_discipline = None
    for disc_key, disc_data in FUNCTIONAL_DISCIPLINES.items():
        if any(_word_in_text(t, query_clean, query_words) for t in disc_data["match_terms"]):
            target_discipline_key = disc_key
            target_discipline = disc_data
            break

    # 3. Identify target domain in query
    target_domain_syns = set()
    for dom_key, dom_syns in DOMAIN_MAPPINGS.items():
        if _word_in_text(dom_key, query_clean, query_words):
            target_domain_syns.update(dom_syns)

    # 4. Strict Functional Discipline Validation
    if target_discipline:
        has_matching_discipline = any(_word_in_text(t, title_clean, title_words) for t in target_discipline["match_terms"])
        has_conflicting_discipline = any(_word_in_text(c, title_clean, title_words) for c in target_discipline["forbidden_conflicts"])

        # Override only for developer discipline if title explicitly specifies developer/programmer/engineer/technical artist
        is_dev_override = (
            target_discipline_key == "developer"
            and any(
                d in title_words or d in title_clean
                for d in ["developer", "programmer", "engineer", "coder", "technical artist", "gameplay engineer"]
            )
        )

        if has_conflicting_discipline and not is_dev_override:
            return False

        if not has_matching_discipline:
            return False

    # 5. Strict Domain Validation
    if target_domain_syns:
        has_matching_domain = any(_word_in_text(d, title_clean, title_words) for d in target_domain_syns)
        if not has_matching_domain:
            return False
    else:
        # Fallback for arbitrary domain: all non-generic domain words must be in title
        generic_stop_words = {
            "job", "jobs", "role", "roles", "senior", "junior", "jr", "sr", "lead", "staff",
            "principal", "intern", "fresher", "developer", "engineer", "programmer",
            "manager", "analyst", "scientist", "designer", "producer", "artist",
            "specialist", "executive", "associate", "coordinator", "director", "head", "vp"
        }
        if target_discipline:
            generic_stop_words = generic_stop_words | target_discipline["match_terms"]
        non_generic = [w for w in query_words if w not in generic_stop_words]
        if non_generic and not all(_word_in_text(ng, title_clean, title_words) for ng in non_generic):
            return False

    return True
