from __future__ import annotations

import html
import json
from scrapers.skill_models import SkillProfile

def export_skills_to_html(profile: SkillProfile, file_path: str, default_level: str = "all"):
    profile_data = profile.to_dict()
    profile_json = json.dumps(profile_data, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skill & Competency Roadmap - {html.escape(profile.role)}</title>
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: #151e2e;
            --card-hover: #1b263b;
            --border-color: #243247;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent: #38bdf8;
            --accent-glow: rgba(56, 189, 248, 0.15);
            --beginner: #10b981;
            --beginner-bg: rgba(16, 185, 129, 0.15);
            --intermediate: #f59e0b;
            --intermediate-bg: rgba(245, 158, 11, 0.15);
            --experienced: #ef4444;
            --experienced-bg: rgba(239, 68, 68, 0.15);
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        body {{ background-color: var(--bg-color); color: var(--text-primary); line-height: 1.5; padding: 28px 20px; min-height: 100vh; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        
        header {{ margin-bottom: 24px; padding-bottom: 18px; border-bottom: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }}
        h1 {{ font-size: 28px; font-weight: 800; color: #fff; display: flex; align-items: center; gap: 10px; }}
        .role-highlight {{ color: var(--accent); }}
        .header-meta {{ color: var(--text-secondary); font-size: 14px; margin-top: 4px; }}
        
        .progress-container {{ background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 12px; padding: 16px 20px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }}
        .progress-info {{ font-size: 14px; font-weight: 600; }}
        .progress-bar-bg {{ width: 280px; height: 10px; background: #1e293b; border-radius: 999px; overflow: hidden; }}
        .progress-bar-fill {{ width: 0%; height: 100%; background: linear-gradient(90deg, #10b981, #38bdf8); transition: width 0.3s; }}

        .tab-bar {{ display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }}
        .tab-btn {{ padding: 10px 18px; background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 8px; color: #fff; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.2s; }}
        .tab-btn:hover {{ border-color: var(--accent); background: var(--card-hover); }}
        .tab-btn.active {{ background: var(--accent); color: #0b0f19; border-color: var(--accent); }}

        .search-box {{ width: 100%; margin-bottom: 20px; }}
        .search-box input {{ width: 100%; padding: 13px 18px; background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 10px; color: #fff; font-size: 15px; outline: none; }}
        .search-box input:focus {{ border-color: var(--accent); }}

        .skills-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 18px; }}
        .skill-card {{ background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px; display: flex; flex-direction: column; justify-content: space-between; transition: all 0.2s; }}
        .skill-card:hover {{ transform: translateY(-2px); border-color: var(--accent); background: var(--card-hover); }}
        .skill-card.completed {{ opacity: 0.65; border-color: var(--beginner); }}
        
        .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; gap: 10px; }}
        .level-badge {{ font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 6px; letter-spacing: 0.5px; text-transform: uppercase; }}
        .badge-beginner {{ background: var(--beginner-bg); color: var(--beginner); border: 1px solid rgba(16, 185, 129, 0.4); }}
        .badge-intermediate {{ background: var(--intermediate-bg); color: var(--intermediate); border: 1px solid rgba(245, 158, 11, 0.4); }}
        .badge-experienced {{ background: var(--experienced-bg); color: var(--experienced); border: 1px solid rgba(239, 68, 68, 0.4); }}

        .skill-name {{ font-size: 18px; font-weight: 700; color: #fff; margin-bottom: 6px; }}
        .skill-cat {{ font-size: 13px; color: var(--accent); font-weight: 500; margin-bottom: 12px; }}
        .skill-desc {{ font-size: 13px; color: var(--text-secondary); line-height: 1.5; margin-bottom: 14px; }}
        
        .project-box {{ background: #0b0f19; border: 1px dashed var(--border-color); border-radius: 8px; padding: 10px 12px; font-size: 12px; color: #e2e8f0; margin-bottom: 16px; }}
        .project-box strong {{ color: #fbbf24; }}

        .card-bottom {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-top: auto; padding-top: 12px; border-top: 1px solid var(--border-color); }}
        .checkbox-label {{ display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); cursor: pointer; user-select: none; }}
        .learn-btn {{ display: inline-flex; align-items: center; padding: 8px 14px; background: rgba(56, 189, 248, 0.15); color: var(--accent); border: 1px solid rgba(56, 189, 248, 0.35); border-radius: 6px; text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.2s; }}
        .learn-btn:hover {{ background: var(--accent); color: #0b0f19; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>🧠 <span class="role-highlight">{html.escape(profile.role)}</span> Skill Roadmap</h1>
                <div class="header-meta">Extracted & categorized into Beginner, Intermediate, and Experienced competencies</div>
            </div>
        </header>

        <div class="progress-container">
            <div class="progress-info">
                Mastery Tracker: <span id="progressText" style="color: var(--accent);">0 / 0 Completed (0%)</span>
            </div>
            <div class="progress-bar-bg">
                <div class="progress-bar-fill" id="progressBar"></div>
            </div>
        </div>

        <div class="tab-bar">
            <button class="tab-btn active" onclick="switchTab('ALL')">All Levels</button>
            <button class="tab-btn" onclick="switchTab('Beginner')">🟢 Beginner</button>
            <button class="tab-btn" onclick="switchTab('Intermediate')">🟡 Intermediate</button>
            <button class="tab-btn" onclick="switchTab('Experienced')">🔴 Experienced</button>
        </div>

        <div class="search-box">
            <input type="text" id="searchInput" placeholder="Filter skills by keyword, tool, or concept..." oninput="renderFiltered()">
        </div>

        <div class="skills-grid" id="skillsGrid"></div>
    </div>

    <script>
        const profile = {profile_json};
        let currentTab = '{default_level.title() if default_level.lower() != "all" else "ALL"}';
        const completedSkills = new Set();

        const allSkills = [
            ...(profile.beginner_skills || []),
            ...(profile.intermediate_skills || []),
            ...(profile.experienced_skills || [])
        ];

        function switchTab(tab) {{
            currentTab = tab;
            document.querySelectorAll('.tab-btn').forEach(btn => {{
                btn.classList.toggle('active', btn.textContent.includes(tab) || (tab === 'ALL' && btn.textContent.includes('All')));
            }});
            renderFiltered();
        }}

        function toggleComplete(name) {{
            if (completedSkills.has(name)) {{
                completedSkills.delete(name);
            }} else {{
                completedSkills.add(name);
            }}
            updateProgress();
            renderFiltered();
        }}

        function updateProgress() {{
            const total = allSkills.length;
            const done = completedSkills.size;
            const pct = total > 0 ? Math.round((done / total) * 100) : 0;
            document.getElementById('progressText').textContent = `${{done}} / ${{total}} Skills Mastered (${{pct}}%)`;
            document.getElementById('progressBar').style.width = `${{pct}}%`;
        }}

        function renderFiltered() {{
            const grid = document.getElementById('skillsGrid');
            const query = document.getElementById('searchInput').value.toLowerCase().trim();

            const filtered = allSkills.filter(s => {{
                const matchTab = (currentTab === 'ALL' || s.level.toLowerCase() === currentTab.toLowerCase());
                const matchText = !query || `${{s.name}} ${{s.category}} ${{s.description}}`.toLowerCase().includes(query);
                return matchTab && matchText;
            }});

            grid.innerHTML = '';
            filtered.forEach(skill => {{
                const isDone = completedSkills.has(skill.name);
                const badgeClass = `badge-${{skill.level.toLowerCase()}}`;
                const card = document.createElement('div');
                card.className = `skill-card ${{isDone ? 'completed' : ''}}`;

                const url = skill.learning_url || 'https://www.geeksforgeeks.org/';

                card.innerHTML = `
                    <div>
                        <div class="card-top">
                            <span class="level-badge ${{badgeClass}}">${{skill.level}}</span>
                            <span style="font-size: 11px; color: #94a3b8;">${{skill.demand_frequency || 'High Demand'}}</span>
                        </div>
                        <h2 class="skill-name">${{skill.name}}</h2>
                        <div class="skill-cat">📂 ${{skill.category}} &bull; ${{skill.importance}}</div>
                        <p class="skill-desc">${{skill.description}}</p>
                        ${{skill.sample_project ? `<div class="project-box"><strong>💡 Recommended Project:</strong> ${{skill.sample_project}}</div>` : ''}}
                    </div>
                    <div class="card-bottom">
                        <label class="checkbox-label">
                            <input type="checkbox" ${{isDone ? 'checked' : ''}} onchange="toggleComplete('${{skill.name.replace(/'/g, "\\\\'")}}')">
                            <span>Mastered</span>
                        </label>
                        <a href="${{url}}" target="_blank" rel="noopener noreferrer" class="learn-btn">
                            Learn Skill &rarr;
                        </a>
                    </div>
                `;
                grid.appendChild(card);
            }});
        }}

        updateProgress();
        renderFiltered();
    </script>
</body>
</html>
"""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html_content)
