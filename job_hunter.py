#!/usr/bin/env python3
"""
Multi-Platform Job & Skill Intelligence Platform
Mode 1: Job Openings Finder (18 platforms, company intelligence & redirection links)
Mode 2: Skill Scraper & Competency Roadmap (Beginner, Intermediate, Experienced breakdown)
"""

from __future__ import annotations

import sys
import os
from pathlib import Path

# Automatically inject local ./libs directory into sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
LIBS_DIR = PROJECT_ROOT / "libs"
if LIBS_DIR.exists() and str(LIBS_DIR) not in sys.path:
    sys.path.insert(0, str(LIBS_DIR))

import argparse
import logging
from typing import List, Optional
from rich.console import Console
from rich.prompt import Prompt, Confirm

# Configure logging to file to preserve clean terminal interface
logging.basicConfig(
    filename="job_hunter.log",
    level=logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
for logger_name in ["jobspy", "urllib3", "requests", "bs4", "scrapers"]:
    logging.getLogger(logger_name).setLevel(logging.WARNING)

from scrapers.aggregator import JobAggregator, SUPPORTED_PLATFORMS
from scrapers.skill_scraper import SkillScraper
from exporters import (
    display_job_table,
    print_banner,
    export_to_csv,
    export_to_json,
    export_to_html,
    display_skills_table,
    print_skill_banner,
    export_skills_to_csv,
    export_skills_to_json,
    export_skills_to_html
)

console = Console()

def run_job_mode(query: str, location: str, platforms: List[str], limit: str, status: str, csv_path: Optional[str], json_path: Optional[str], html_path: Optional[str], workers: int, use_playwright: bool = True):
    print_banner(
        query=query,
        location=location,
        platforms=[SUPPORTED_PLATFORMS.get(p, p) for p in platforms],
        limit=limit,
        status=status
    )

    aggregator = JobAggregator(max_workers=workers, use_playwright=use_playwright)

    with console.status("[bold green]Searching across platforms in parallel...[/bold green]", spinner="dots") as status_ctx:
        def on_progress(platform_name: str, count: int, completed: int):
            status_ctx.update(f"[bold green]Scraping: completed {completed}/{len(platforms)} | Latest: {platform_name} ({count} found)[/bold green]")

        jobs = aggregator.search_all(
            query=query,
            location=location,
            platforms=platforms,
            limit_per_platform=limit,
            status_filter=status,
            progress_callback=on_progress
        )

    console.print()
    display_job_table(jobs)

    if csv_path:
        export_to_csv(jobs, csv_path)
        console.print(f"[bold green]✓ CSV export saved to:[/bold green] [cyan]{csv_path}[/cyan]")

    if json_path:
        meta = {"query": query, "location": location, "platforms": platforms, "limit": str(limit), "status": status}
        export_to_json(jobs, json_path, metadata=meta)
        console.print(f"[bold green]✓ JSON export saved to:[/bold green] [cyan]{json_path}[/cyan]")

    if html_path:
        export_to_html(jobs, html_path, query=query, location=location, status=status)
        console.print(f"[bold green]✓ Interactive HTML report saved to:[/bold green] [cyan]{html_path}[/cyan]")
        console.print(f"  [dim]Tip: You can open it in your browser with:[/dim] [bold yellow]open {html_path}[/bold yellow]")

    console.print("\n[bold cyan]🎉 Search complete! Happy job hunting![/bold cyan]\n")


def run_skill_mode(role: str, level: str, csv_path: Optional[str], json_path: Optional[str], html_path: Optional[str]):
    print_skill_banner(role=role, selected_level=level)

    scraper = SkillScraper()
    with console.status(f"[bold green]Scraping & categorizing skills for '{role}' from job market & taxonomy...[/bold green]", spinner="dots"):
        profile = scraper.scrape_skills(role=role, manual_level=level)

    target_skills = profile.get_by_level(level)

    console.print()
    display_skills_table(
        skills=target_skills,
        role=role,
        level_name=level.title() if level.lower() != "all" else "All Levels"
    )

    if csv_path:
        export_skills_to_csv(target_skills, csv_path, role=role)
        console.print(f"[bold green]✓ Skills CSV export saved to:[/bold green] [cyan]{csv_path}[/cyan]")

    if json_path:
        export_skills_to_json(profile, json_path)
        console.print(f"[bold green]✓ Skills JSON profile saved to:[/bold green] [cyan]{json_path}[/cyan]")

    if html_path:
        export_skills_to_html(profile, html_path, default_level=level)
        console.print(f"[bold green]✓ Interactive Skills Roadmap Dashboard saved to:[/bold green] [cyan]{html_path}[/cyan]")
        console.print(f"  [dim]Tip: You can open it in your browser with:[/dim] [bold yellow]open {html_path}[/bold yellow]")

    console.print("\n[bold cyan]🎉 Skill scraping complete! Happy learning![/bold cyan]\n")


def interactive_wizard():
    console.print("\n[bold cyan]================================================================[/bold cyan]")
    console.print("[bold cyan]🚀 Career & Job Intelligence Engine[/bold cyan]")
    console.print("[bold cyan]================================================================[/bold cyan]\n")
    
    console.print("[bold white]Select Mode:[/bold white]")
    console.print("  [bold green][1][/bold green] 💼 [bold white]Job Openings Finder[/bold white] (Search across 18 job portals with direct apply links)")
    console.print("  [bold green][2][/bold green] 🧠 [bold white]Skill Scraper & Competency Roadmap[/bold white] (Extract skills by level: Beginner, Intermediate, Experienced)")
    
    mode_choice = Prompt.ask("\nEnter choice [1 or 2]", choices=["1", "2"], default="1")

    if mode_choice == "2":
        # Skill Scraper Mode
        role = Prompt.ask("\n[bold yellow]Enter Role / Domain to scrape skills for[/bold yellow]", default="Game Development")
        
        console.print("\n[bold cyan]Select Skill Level to Filter:[/bold cyan]")
        console.print("  [bold green][1][/bold green] All Levels (Full Breakdown: Beginner ➔ Intermediate ➔ Experienced)")
        console.print("  [bold green][2][/bold green] 🟢 Beginner (Core Fundamentals & Foundational Skills)")
        console.print("  [bold green][3][/bold green] 🟡 Intermediate (Engines, Frameworks & Core Systems)")
        console.print("  [bold green][4][/bold green] 🔴 Experienced / Advanced (Architecture, Graphics, Optimization & Netcode)")
        
        lvl_choice = Prompt.ask("Choose level [1-4]", choices=["1", "2", "3", "4"], default="1")
        lvl_map = {"1": "all", "2": "beginner", "3": "intermediate", "4": "experienced"}
        selected_level = lvl_map[lvl_choice]

        exp_html = Confirm.ask("\n[bold yellow]Generate interactive Skill Roadmap Dashboard (skills.html)?[/bold yellow]", default=True)
        exp_csv = Confirm.ask("[bold yellow]Export skills to CSV?[/bold yellow]", default=True)

        csv_path = "skills.csv" if exp_csv else None
        html_path = "skills.html" if exp_html else None
        json_path = "skills.json"

        run_skill_mode(role=role, level=selected_level, csv_path=csv_path, json_path=json_path, html_path=html_path)

    else:
        # Job Finder Mode
        query = Prompt.ask("\n[bold yellow]Enter Job Title / Role / Keyword[/bold yellow]", default="Software Engineer")
        location = Prompt.ask("[bold yellow]Enter Location (e.g. India, Bengaluru, Remote, USA)[/bold yellow]", default="India")
        
        console.print("\n[bold cyan]Supported Platforms (18 Platforms):[/bold cyan]")
        plat_keys = list(SUPPORTED_PLATFORMS.keys())
        for i, key in enumerate(plat_keys, 1):
            console.print(f"  [bold green]{i:2d}.[/bold green] {SUPPORTED_PLATFORMS[key]} [dim]({key})[/dim]")
        console.print(f"  [bold green]{len(plat_keys) + 1:2d}.[/bold green] [bold white]All Platforms[/bold white]")

        plat_choice = Prompt.ask(
            "\nSelect platforms (comma-separated numbers or names, or Enter for All)",
            default="All"
        )

        selected_platforms = []
        if plat_choice.lower() in ["all", str(len(plat_keys) + 1)]:
            selected_platforms = list(SUPPORTED_PLATFORMS.keys())
        else:
            parts = [p.strip() for p in plat_choice.split(",")]
            for part in parts:
                if part.isdigit():
                    idx = int(part) - 1
                    if 0 <= idx < len(plat_keys):
                        selected_platforms.append(plat_keys[idx])
                elif part.lower() in SUPPORTED_PLATFORMS:
                    selected_platforms.append(part.lower())
            if not selected_platforms:
                selected_platforms = list(SUPPORTED_PLATFORMS.keys())

        limit_choice = Prompt.ask(
            "[bold yellow]Results per platform[/bold yellow] (Enter a number e.g. 10, 25, 50, or [bold cyan]'all'[/bold cyan] for all available openings)",
            default="all"
        )

        console.print("\n[bold cyan]Select Job Opening Status:[/bold cyan]")
        console.print("  [bold green][1][/bold green] Ongoing / Active Only (Default)")
        console.print("  [bold green][2][/bold green] Closed / Expired Only")
        console.print("  [bold green][3][/bold green] All (Both Ongoing & Closed)")

        status_choice = Prompt.ask("Choose status [1-3]", choices=["1", "2", "3"], default="1")
        status_map = {"1": "active", "2": "closed", "3": "all"}
        selected_status = status_map[status_choice]

        exp_html = Confirm.ask("[bold yellow]Generate interactive HTML dashboard with company profiles?[/bold yellow]", default=True)
        exp_csv = Confirm.ask("[bold yellow]Export to CSV?[/bold yellow]", default=True)

        csv_path = "jobs.csv" if exp_csv else None
        html_path = "jobs.html" if exp_html else None
        json_path = "jobs.json"

        run_job_mode(
            query=query,
            location=location,
            platforms=selected_platforms,
            limit=limit_choice,
            status=selected_status,
            csv_path=csv_path,
            json_path=json_path,
            html_path=html_path,
            workers=8
        )


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Platform Job Search & Skill Competency Intelligence Engine.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Mode 1: Search Active Jobs (Default)
  python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status active

  # Search Closed / Expired Openings:
  python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status closed

  # Search All Openings (Both Active and Closed):
  python3 job_hunter.py --mode jobs -q "Game Developer" -l "India" --status all --all-formats

  # Mode 2: Scrape Skills by Level
  python3 job_hunter.py --mode skills -q "Game Development" --level all --all-formats
  python3 job_hunter.py --mode skills -q "Game Development" --level beginner
  python3 job_hunter.py --mode skills -q "Machine Learning" --level experienced

  # Interactive Wizard:
  python3 job_hunter.py --interactive
        """
    )

    parser.add_argument("-m", "--mode", choices=["jobs", "skills"], default=None, help="Choose mode: 'jobs' (Job Openings Finder) or 'skills' (Skill Scraper)")
    parser.add_argument("-q", "--query", "-r", "--role", dest="query", type=str, help="Job title / keyword for jobs, or target role for skills (e.g. 'Game Development')")
    parser.add_argument("-l", "--location", type=str, default="India", help="Target location for jobs (e.g., 'India', 'Bengaluru', 'Remote')")
    parser.add_argument("--level", type=str, choices=["all", "beginner", "intermediate", "experienced"], default="all", help="Skill level filter for skills mode ('all', 'beginner', 'intermediate', 'experienced')")
    parser.add_argument(
        "-p", "--platforms",
        type=str,
        default="all",
        help=f"Comma-separated platforms or 'all' for jobs mode. Available: {', '.join(SUPPORTED_PLATFORMS.keys())}"
    )
    parser.add_argument(
        "--limit",
        type=str,
        default="all",
        help="Results count per platform: enter a number (e.g. 10, 25) or 'all' for all available openings (default: all)"
    )
    parser.add_argument(
        "-s", "--status",
        type=str,
        choices=["active", "ongoing", "closed", "expired", "all"],
        default="active",
        help="Filter by opening status: 'active'/'ongoing' (default), 'closed'/'expired', or 'all' (both)"
    )
    parser.add_argument("--csv", type=str, help="Output CSV file path")
    parser.add_argument("--json", type=str, help="Output JSON file path")
    parser.add_argument("--html", type=str, help="Output Interactive HTML report file path")
    parser.add_argument("--all-formats", action="store_true", help="Automatically export to CSV, JSON, and HTML")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive wizard")
    parser.add_argument("--workers", type=int, default=8, help="Number of concurrent scraper threads (default: 8)")
    parser.add_argument("--no-playwright", action="store_true", help="Disable Playwright headless browser and fallback to HTTP requests")

    args = parser.parse_args()

    # Interactive mode check
    if args.interactive or (not args.mode and not args.query and len(sys.argv) == 1):
        interactive_wizard()
        return

    mode = args.mode or "jobs"
    if not args.query:
        console.print("[bold red]Error:[/bold red] Missing search term. Use -q 'Role/Topic' or run interactively with `python3 job_hunter.py`.")
        sys.exit(1)

    if mode == "skills":
        csv_path = args.csv or ("skills.csv" if args.all_formats else None)
        json_path = args.json or ("skills.json" if args.all_formats else None)
        html_path = args.html or ("skills.html" if args.all_formats else None)
        run_skill_mode(role=args.query, level=args.level, csv_path=csv_path, json_path=json_path, html_path=html_path)
    else:
        if args.platforms.lower() == "all":
            platforms = list(SUPPORTED_PLATFORMS.keys())
        else:
            platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]

        csv_path = args.csv or ("jobs.csv" if args.all_formats else None)
        json_path = args.json or ("jobs.json" if args.all_formats else None)
        html_path = args.html or ("jobs.html" if args.all_formats else None)
        run_job_mode(
            query=args.query,
            location=args.location,
            platforms=platforms,
            limit=args.limit,
            status=args.status,
            csv_path=csv_path,
            json_path=json_path,
            html_path=html_path,
            workers=args.workers,
            use_playwright=not args.no_playwright
        )


if __name__ == "__main__":
    main()
