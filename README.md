# Multi-Platform Job and Skill Intelligence Platform

An all-in-one Python platform featuring two engines:
1. **Job Openings Finder**: Aggregates live openings across 18 platforms with company intelligence, logos, websites, and direct application links.
2. **Skill Scraper and Competency Roadmap**: Scrapes and categorizes skills, technologies, and projects associated with target roles into Beginner, Intermediate, and Experienced tiers with direct learning links.

---

## Mode Selection

When you start the application (`./run.sh` or `python3 job_hunter.py`), choose your desired mode:
- **`[1] Job Openings Finder`**: Search across 18 job portals with direct apply links.
  - **Status Selection Prompt**: Filter for **Ongoing / Active Only**, **Closed / Expired Only**, or **All (Both Ongoing & Closed)**.
- **`[2] Skill Scraper and Competency Roadmap`**: Scrapes skills for a role and separates them by level.

---

## Skill Scraper Engine

When selecting Skill Scraper (e.g. for **Game Development**):
1. **Live Market Scraping**: Extracts skills actively demanded in current job postings across job boards.
2. **Level Categorization**: Separates competencies based on prerequisites and industry seniority:
   - **Beginner**: Foundational syntax, core languages, basic math/physics, essential tooling (e.g., C#, C++ basics, Vector Math, Unity Engine basics, Git).
   - **Intermediate**: Production engines, frameworks, shaders, state machines, game AI/NavMesh, audio integration (e.g., Unreal Engine & Blueprints, Quaternions, Shader Graph, Behavior Trees, Object Pooling).
   - **Experienced / Advanced**: Engine architecture, low-level graphics APIs (DirectX 12/Vulkan), compute shaders, authoritative multiplayer netcode, GPU/CPU profiling, DOTS/ECS.
3. **Manual Level Selection**:
   - Filter directly for `Beginner`, `Intermediate`, `Experienced`, or view `All Levels`.
4. **Learning and Project Redirections**:
   - Every skill includes a direct learning/tutorial link (GeeksforGeeks, official documentation) and a recommended practical project to build.
5. **Interactive Skill Dashboard (`skills.html`)**:
   - Tab switcher for levels.
   - Interactive checklist to track mastery ("Mark as Mastered") with a live progress bar.

---

## Supported Job Platforms (18 Platforms)

1. LinkedIn
2. Naukri
3. Indeed
4. Instahyre
5. GeeksforGeeks
6. TopTech & Game Studios ATS (Riot Games, Roblox, Scopely, Krafton, Bungie, Twitch, Discord, GitLab, Cloudflare, Canonical)
7. Internshala (Playwright-Powered Dynamic Scraping)
8. Glassdoor
9. ZipRecruiter
10. Remotive
11. Himalayas
12. Jobicy
13. CryptoJobsList
14. Nodesk
15. Hacker News (Who is Hiring)
16. RemoteOK
17. WeWorkRemotely
18. Arbeitnow

---

## Quick Start and Usage

### 1. Interactive Guided Wizard (Recommended)

```bash
./run.sh
```

---

### 2. Skill Scraper CLI Commands

```bash
# Scrape all skills for Game Development across all levels:
python3 job_hunter.py --mode skills -q "Game Development" --level all --all-formats

# Scrape only Beginner skills for Game Development:
python3 job_hunter.py --mode skills -q "Game Development" --level beginner

# Scrape only Experienced / Advanced skills for Game Development:
python3 job_hunter.py --mode skills -q "Game Development" --level experienced

# Open the interactive Skills Roadmap Dashboard:
open skills.html
```

---

### 3. Job Finder CLI Commands

```bash
# Search active/ongoing openings across all 18 platforms:
python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status active --limit all --all-formats

# Search closed / expired openings:
python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status closed --all-formats

# Search all openings (both active and closed):
python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status all --all-formats

# Search specific platforms with status filter:
python3 job_hunter.py --mode jobs -q "Game Developer" -p linkedin,naukri,instahyre --status all

# Disable Playwright headless browser (fallback to HTTP requests):
python3 job_hunter.py --mode jobs -q "Python" -p internshala --no-playwright

# Open the interactive Job Dashboard:
open jobs.html
```

---

## Generated Reports and Deliverables

- `jobs.csv` / `jobs.json` / `jobs.html`: Cleanly structured job openings catalog containing Platform, Job Role, Company, Job Location, Job Type, Workplace Type (Remote/Hybrid/Onsite), Salary, Experience, Skills, Status, and Apply Links.
- `skills_by_role.csv` / `skills_by_role.json`: Dedicated database mapping technical skills, demand frequency, tools, projects, and learning links based on specific game development job roles.
- `ROLE_SKILLS_CATALOG.md`: Comprehensive reference document organizing competencies and portfolio projects by game dev role.
- `skills.csv` / `skills.json` / `skills.html`: Competency roadmap and mastery tracking dashboard by level.
- `REPORT.md` / `REPORT.html`: Formal comprehensive evaluation and data analysis report.
