# Multi-Platform Job and Skill Intelligence Platform

An all-in-one Python CLI and scraping platform that searches **any job title** across **18 job portals and ATS boards**, extracts company intelligence and direct application links, tracks active vs. closed openings, and generates competency skill roadmaps.

---

## Key Capabilities

1. **Universal Job Title Search (`--mode jobs`)**:
   - Search for **any role or job title** on input (e.g., `"Software Engineer"`, `"Python Developer"`, `"Data Scientist"`, `"Product Manager"`, `"UI/UX Designer"`, `"Game Developer"`, `"QA Engineer"`, `"Business Analyst"`).
   - Enforces word-boundary and discipline-aware relevance filtering (`scrapers/relevance_filter.py`) so returned openings accurately match the requested role.
   - Supports filtering by **Active / Ongoing**, **Closed / Expired**, or **All** openings.
   - Extracts Workplace Type (`Remote`, `Hybrid`, `Onsite`), Salary, Experience, Skills, Company Website, and direct Apply Links.
2. **Skill Scraper and Competency Roadmap (`--mode skills`)**:
   - Scrapes and categorizes skills required for a target role into **Beginner**, **Intermediate**, and **Experienced** tiers with portfolio project ideas and learning links.
3. **Multi-Format Exports**:
   - Displays formatted tables in the terminal and exports to **CSV**, **JSON**, and interactive **HTML** dashboards.

---

## Prerequisites and Setup

- **Python**: Python 3.9 or higher
- **Dependencies**: Listed in `requirements.txt` (pre-bundled dependencies can be placed in `./libs`, or installed into your Python environment)

### Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. (Optional) Install Playwright Chromium browser for dynamic Internshala scraping
playwright install chromium
```

> Note: If Playwright is not installed or you prefer lightweight HTTP requests, pass `--no-playwright` when running. The included `./run.sh` launcher also automatically adds `./libs` to `PYTHONPATH`.

---

## How to Run

### 1. Quick Start — Search Any Job Title (CLI)

Use `-q` (or `--query` / `--role`) to pass **any job title** you want to search:

```bash
# Search active Software Engineer jobs in India and export all formats (CSV, JSON, HTML)
./run.sh -q "Software Engineer" -l "India" --all-formats

# Search Python Developer openings in Bengaluru
python3 job_hunter.py -q "Python Developer" -l "Bengaluru" --all-formats

# Search Data Scientist jobs (Remote)
python3 job_hunter.py -q "Data Scientist" -l "Remote" --all-formats

# Search Product Manager roles across both active and closed listings
python3 job_hunter.py -q "Product Manager" -l "India" --status all --all-formats

# Search Game Developer roles on specific platforms
python3 job_hunter.py -q "Game Developer" -l "India" -p linkedin,naukri,indeed,instahyre --status all --all-formats
```

### 2. Interactive Guided Wizard

Run without arguments (or with `-i` / `--interactive`) to enter job titles, locations, platforms, and status interactively:

```bash
./run.sh
# or
python3 job_hunter.py --interactive
```

The wizard will prompt you for:
1. **Mode**: `[1] Job Openings Finder` or `[2] Skill Scraper & Competency Roadmap`
2. **Job Title / Role / Keyword**: Any job title you want to search
3. **Location**: e.g. `India`, `Bengaluru`, `Remote`, `USA`
4. **Platforms**: Individual platform numbers/names or `All`
5. **Results per platform**: A number (e.g. `10`, `25`, `50`) or `all`
6. **Job Opening Status**: Ongoing/Active Only, Closed/Expired Only, or All
7. **Export Formats**: HTML dashboard and CSV

### 3. Status Filtering (Active vs. Closed Openings)

```bash
# Ongoing / Active openings only (default)
python3 job_hunter.py --mode jobs -q "DevOps Engineer" -l "India" --status active --all-formats

# Closed / Expired openings only
python3 job_hunter.py --mode jobs -q "DevOps Engineer" -l "India" --status closed --all-formats

# Both Active and Closed openings
python3 job_hunter.py --mode jobs -q "DevOps Engineer" -l "India" --status all --all-formats
```

### 4. Skill Scraper Mode

```bash
# Generate a full competency roadmap (Beginner, Intermediate, Experienced) for a role
python3 job_hunter.py --mode skills -q "Game Development" --level all --all-formats

# Filter by a specific experience level
python3 job_hunter.py --mode skills -q "Machine Learning" --level beginner --all-formats
python3 job_hunter.py --mode skills -q "Game Development" --level experienced --all-formats
```

---

## Command-Line Arguments Reference

| Flag | Short | Default | Description |
| :--- | :---: | :---: | :--- |
| `--mode` | `-m` | `jobs` | Execution mode: `jobs` or `skills` |
| `--query` / `--role` | `-q` / `-r` | *(required in CLI)* | Any job title / keyword (jobs mode) or target role (skills mode) |
| `--location` | `-l` | `India` | Target location (e.g. `India`, `Bengaluru`, `Remote`, `USA`) |
| `--platforms` | `-p` | `all` | Comma-separated platform keys or `all` |
| `--limit` | — | `all` | Max results per platform (integer or `all`) |
| `--status` | `-s` | `active` | Opening status: `active`/`ongoing`, `closed`/`expired`, or `all` |
| `--level` | — | `all` | Skill level for skills mode: `all`, `beginner`, `intermediate`, `experienced` |
| `--csv` | — | — | Custom output path for CSV export |
| `--json` | — | — | Custom output path for JSON export |
| `--html` | — | — | Custom output path for HTML dashboard |
| `--all-formats` | — | `False` | Export to CSV, JSON, and HTML simultaneously (`jobs.*` or `skills.*`) |
| `--interactive` | `-i` | `False` | Launch the interactive terminal wizard |
| `--workers` | — | `8` | Number of concurrent scraper threads |
| `--no-playwright` | — | `False` | Disable Playwright browser and use HTTP requests fallback |

---

## Supported Job Platforms (18 Platforms)

| Key | Platform | Key | Platform |
| :--- | :--- | :--- | :--- |
| `linkedin` | LinkedIn | `remotive` | Remotive |
| `naukri` | Naukri | `himalayas` | Himalayas |
| `indeed` | Indeed | `jobicy` | Jobicy |
| `instahyre` | Instahyre | `cryptojobs` | CryptoJobsList |
| `geeksforgeeks` | GeeksforGeeks | `nodesk` | Nodesk |
| `internshala` | Internshala | `hackernews` | Hacker News (Who is Hiring) |
| `glassdoor` | Glassdoor | `remoteok` | RemoteOK |
| `ziprecruiter` | ZipRecruiter | `weworkremotely` | WeWorkRemotely |
| `toptech` | TopTech & Studios ATS (Greenhouse) | `arbeitnow` | Arbeitnow |

---

## Output Files

- **`jobs.csv` / `jobs.json` / `jobs.html`**: Structured job listings with `Platform`, `Job Role`, `Company`, `Job Location`, `Job Type`, `Workplace Type`, `Salary`, `Experience`, `Skills`, `Status`, `Apply Link`, `Company Website`, `Company Industry`, `Date Posted`, and `Scraped At`.
- **`skills.csv` / `skills.json` / `skills.html`**: Role competency roadmap organized by `Beginner`, `Intermediate`, and `Experienced` tiers.
- **`job_hunter.log`**: Diagnostic log file capturing network warnings, HTTP timeouts, or third-party rate-limit messages without cluttering terminal output.

Open the generated interactive HTML dashboards in your browser:

```bash
open jobs.html
open skills.html
```
