from __future__ import annotations

from typing import List, Dict, Union
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from scrapers.models import JobPost

console = Console()

PLATFORM_COLORS = {
    "LinkedIn": "bright_cyan",
    "Naukri": "dodger_blue1",
    "Indeed": "bright_blue",
    "GeeksforGeeks": "bright_green",
    "Instahyre": "bright_yellow",
    "Internshala": "bright_magenta",
    "Glassdoor": "chartreuse3",
    "ZipRecruiter": "green1",
    "TopTech ATS": "spring_green3",
    "Remotive": "turquoise2",
    "Himalayas": "deep_sky_blue1",
    "Jobicy": "sky_blue1",
    "CryptoJobsList": "purple",
    "Nodesk": "dark_sea_green2",
    "HackerNews": "orange1",
    "RemoteOK": "coral",
    "WeWorkRemotely": "gold1",
    "Arbeitnow": "yellow1"
}

def print_banner(query: str, location: str, platforms: List[str], limit: Union[int, str] = 10, status: str = "active"):
    plat_str = ", ".join(platforms) if platforms else "All Supported Platforms"
    loc_str = location if location else "Any / Remote"
    
    if str(limit).lower() in ["all", "0", "unlimited", "max", "*"] or (isinstance(limit, int) and limit >= 500):
        limit_display = "All Available Openings (Unlimited)"
    else:
        limit_display = f"{limit} per platform"

    clean_status = status.lower().strip()
    if clean_status in ["closed", "expired"]:
        status_label = "Closed / Expired Only"
        status_style = "bold red"
    elif clean_status in ["all", "*"]:
        status_label = "All (Both Active & Closed)"
        status_style = "bold yellow"
    else:
        status_label = "Ongoing / Active Only"
        status_style = "bold green"

    panel_content = Text()
    panel_content.append("🔍 Multi-Platform Job & Company Intelligence\n", style="bold cyan")
    panel_content.append(f"• Keyword / Role : ", style="bold white")
    panel_content.append(f"{query}\n", style="bold yellow")
    panel_content.append(f"• Location       : ", style="bold white")
    panel_content.append(f"{loc_str}\n", style="bold green")
    panel_content.append(f"• Opening Status : ", style="bold white")
    panel_content.append(f"{status_label}\n", style=status_style)
    panel_content.append(f"• Fetch Limit    : ", style="bold white")
    panel_content.append(f"{limit_display}\n", style="bold magenta")
    panel_content.append(f"• Platforms      : ", style="bold white")
    panel_content.append(f"{plat_str}", style="dim cyan")
    
    console.print(Panel(panel_content, border_style="cyan", expand=False))

def display_job_table(jobs: List[JobPost]):
    if not jobs:
        console.print("[bold red]No job openings found matching your criteria.[/bold red]")
        return

    table = Table(
        title=f"💼 Job Openings Found ({len(jobs)} Openings with Direct Redirection Links)",
        header_style="bold magenta",
        border_style="dim white",
        show_lines=True
    )

    table.add_column("#", justify="center", style="dim", width=4)
    table.add_column("Status", justify="center", width=10)
    table.add_column("Platform", justify="center", width=14)
    table.add_column("Job Title", style="bold white", width=26)
    table.add_column("Company & Website", style="bold yellow", width=22)
    table.add_column("Location", style="cyan", width=18)
    table.add_column("Salary / Experience", style="green", width=18)
    table.add_column("Redirection Link (Click to Apply)", style="bright_blue", no_wrap=False)

    for idx, job in enumerate(jobs, 1):
        color = PLATFORM_COLORS.get(job.platform, "white")
        platform_styled = f"[{color} bold]{job.platform}[/{color} bold]"
        status_styled = "[green bold]Active[/green bold]" if job.status == "Active" else "[red bold]Closed[/red bold]"
        
        # Company + Website
        company_text = job.company
        if job.company_website:
            company_text += f"\n[dim underline link={job.company_website}]🌐 Website[/dim underline link]"
        
        # Info: Salary + Exp
        info_parts = []
        if job.salary:
            info_parts.append(job.salary)
        if job.experience:
            info_parts.append(f"Exp: {job.experience}")
        if job.job_type and not job.salary:
            info_parts.append(job.job_type)
        info = "\n".join(info_parts) if info_parts else "—"
        
        url = job.url
        clickable_link = f"[link={url}]{url}[/link]"

        # Location + Workplace Type
        loc_display = job.location
        wp = getattr(job, "workplace_type", "Onsite")
        wp_color = "bright_yellow" if wp == "Remote" else ("magenta" if wp == "Hybrid" else "dim cyan")
        loc_display += f"\n[{wp_color}]({wp})[/{wp_color}]"

        table.add_row(
            str(idx),
            status_styled,
            platform_styled,
            job.title,
            company_text,
            loc_display,
            info,
            clickable_link
        )

    console.print(table)

    platform_counts: Dict[str, int] = {}
    for j in jobs:
        platform_counts[j.platform] = platform_counts.get(j.platform, 0) + 1

    summary_text = Text("\n📊 Breakdown by Platform: ", style="bold white")
    for plat, count in sorted(platform_counts.items(), key=lambda x: x[1], reverse=True):
        col = PLATFORM_COLORS.get(plat, "white")
        summary_text.append(f"{plat}: ", style=f"bold {col}")
        summary_text.append(f"{count}  ", style="bold white")

    console.print(summary_text)
