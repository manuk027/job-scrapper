from __future__ import annotations

from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from scrapers.skill_models import SkillItem, SkillProfile

console = Console()

LEVEL_COLORS = {
    "Beginner": "bright_green",
    "Intermediate": "bright_yellow",
    "Experienced": "bright_red"
}

LEVEL_EMOJIS = {
    "Beginner": "🟢",
    "Intermediate": "🟡",
    "Experienced": "🔴"
}

def print_skill_banner(role: str, selected_level: str):
    lvl_display = selected_level.title() if selected_level.lower() != "all" else "All Levels (Beginner ➔ Intermediate ➔ Experienced)"
    panel_content = Text()
    panel_content.append("🧠 Skill Scraper & Competency Roadmap\n", style="bold cyan")
    panel_content.append(f"• Target Role/Domain : ", style="bold white")
    panel_content.append(f"{role}\n", style="bold yellow")
    panel_content.append(f"• Level Selection    : ", style="bold white")
    panel_content.append(f"{lvl_display}\n", style="bold green")
    panel_content.append("• Insights Source    : ", style="bold white")
    panel_content.append("Live Job Portals & Industry Standards", style="dim cyan")
    
    console.print(Panel(panel_content, border_style="cyan", expand=False))

def display_skills_table(skills: List[SkillItem], role: str, level_name: str):
    if not skills:
        console.print(f"[bold red]No skills found for level: {level_name}[/bold red]")
        return

    table = Table(
        title=f"🎯 Competency Roadmap: {role} ({len(skills)} Skills - {level_name})",
        header_style="bold magenta",
        border_style="dim white",
        show_lines=True
    )

    table.add_column("#", justify="center", style="dim", width=4)
    table.add_column("Level", justify="center", width=14)
    table.add_column("Skill / Technology", style="bold white", width=26)
    table.add_column("Category & Demand", style="bold yellow", width=22)
    table.add_column("What You Need to Know", style="dim white", width=36)
    table.add_column("Sample Project", style="cyan", width=26)
    table.add_column("Learning Link (Click to Open)", style="bright_blue", no_wrap=False)

    for idx, skill in enumerate(skills, 1):
        color = LEVEL_COLORS.get(skill.level, "white")
        emoji = LEVEL_EMOJIS.get(skill.level, "•")
        level_styled = f"[{color} bold]{emoji} {skill.level}[/{color} bold]"

        cat_demand = f"{skill.category}\n[dim cyan]📈 {skill.demand_frequency or 'High Demand'}[/dim cyan]"
        
        url_text = skill.learning_url or "https://www.geeksforgeeks.org/"
        clickable_url = f"[link={url_text}]{url_text}[/link]"

        table.add_row(
            str(idx),
            level_styled,
            skill.name,
            cat_demand,
            skill.description,
            skill.sample_project or "Demonstration app",
            clickable_url
        )

    console.print(table)
