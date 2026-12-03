from __future__ import annotations

import html
import json
from typing import List, Dict, Any
from scrapers.models import JobPost

def export_to_html(jobs: List[JobPost], file_path: str, query: str = "", location: str = "", status: str = "active"):
    jobs_data = [j.to_dict() for j in jobs]
    jobs_json = json.dumps(jobs_data, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job & Company Intelligence - {html.escape(query)}</title>
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: #151e2e;
            --card-hover: #1b263b;
            --border-color: #243247;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent: #38bdf8;
            --accent-hover: #0ea5e9;
            --accent-glow: rgba(56, 189, 248, 0.15);
            --success: #10b981;
            --warning: #f59e0b;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
        body {{ background-color: var(--bg-color); color: var(--text-primary); line-height: 1.5; padding: 28px 20px; min-height: 100vh; }}
        .container {{ max-width: 1280px; margin: 0 auto; }}
        header {{ margin-bottom: 28px; padding-bottom: 20px; border-bottom: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }}
        h1 {{ font-size: 28px; font-weight: 800; color: #fff; display: flex; align-items: center; gap: 12px; }}
        .header-meta {{ color: var(--text-secondary); font-size: 14px; margin-top: 6px; }}
        .header-meta strong {{ color: var(--accent); }}
        .stats-badge {{ background: var(--accent-glow); color: var(--accent); padding: 6px 14px; border-radius: 9999px; font-weight: 700; border: 1px solid rgba(56, 189, 248, 0.3); font-size: 14px; }}
        
        .controls {{ display: flex; gap: 14px; margin-bottom: 24px; flex-wrap: wrap; }}
        .search-box {{ flex: 1; min-width: 280px; position: relative; }}
        .search-box input {{ width: 100%; padding: 13px 18px; background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 10px; color: #fff; font-size: 15px; outline: none; transition: all 0.2s; }}
        .search-box input:focus {{ border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-glow); }}
        .filter-select {{ padding: 13px 18px; background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 10px; color: #fff; font-size: 14px; outline: none; cursor: pointer; transition: border-color 0.2s; }}
        .filter-select:focus {{ border-color: var(--accent); }}

        .jobs-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 20px; }}
        .job-card {{ background: var(--card-bg); border: 1px solid var(--border-color); border-radius: 14px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between; transition: all 0.2s ease; position: relative; }}
        .job-card:hover {{ transform: translateY(-3px); border-color: var(--accent); background: var(--card-hover); box-shadow: 0 12px 24px -10px rgba(0,0,0,0.5); }}
        
        .card-top {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; gap: 10px; }}
        .company-header {{ display: flex; align-items: center; gap: 12px; }}
        .company-logo {{ width: 44px; height: 44px; border-radius: 10px; object-fit: contain; background: #fff; padding: 3px; border: 1px solid var(--border-color); flex-shrink: 0; }}
        .company-initial {{ width: 44px; height: 44px; border-radius: 10px; background: #1e293b; color: var(--accent); display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 18px; border: 1px solid var(--border-color); flex-shrink: 0; }}
        .company-info {{ display: flex; flex-direction: column; }}
        .company-name {{ font-size: 15px; font-weight: 600; color: #fbbf24; display: flex; align-items: center; gap: 6px; }}
        .company-link {{ color: var(--accent); font-size: 12px; text-decoration: none; opacity: 0.85; transition: opacity 0.2s; }}
        .company-link:hover {{ opacity: 1; text-decoration: underline; }}
        .platform-badge {{ font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 6px; text-transform: uppercase; letter-spacing: 0.5px; }}
        .status-badge {{ font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 6px; text-transform: uppercase; letter-spacing: 0.5px; }}
        .status-active {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.35); }}
        .status-closed {{ background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.35); }}
        .apply-btn-closed {{ background: #334155; color: #94a3b8; box-shadow: none; }}
        .apply-btn-closed:hover {{ background: #475569; color: #fff; box-shadow: none; }}

        .badge-linkedin {{ background: rgba(10, 102, 194, 0.15); color: #38bdf8; border: 1px solid rgba(10, 102, 194, 0.35); }}
        .badge-naukri {{ background: rgba(74, 144, 226, 0.15); color: #60a5fa; border: 1px solid rgba(74, 144, 226, 0.35); }}
        .badge-indeed {{ background: rgba(33, 100, 243, 0.15); color: #93c5fd; border: 1px solid rgba(33, 100, 243, 0.35); }}
        .badge-geeksforgeeks {{ background: rgba(47, 141, 70, 0.15); color: #4ade80; border: 1px solid rgba(47, 141, 70, 0.35); }}
        .badge-internshala {{ background: rgba(18, 149, 203, 0.15); color: #38bdf8; border: 1px solid rgba(18, 149, 203, 0.35); }}
        .badge-instahyre {{ background: rgba(234, 179, 8, 0.15); color: #facc15; border: 1px solid rgba(234, 179, 8, 0.35); }}
        .badge-toptech {{ background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.35); }}
        .badge-cryptojobs {{ background: rgba(168, 85, 247, 0.15); color: #c084fc; border: 1px solid rgba(168, 85, 247, 0.35); }}
        .badge-nodesk {{ background: rgba(20, 184, 166, 0.15); color: #2dd4bf; border: 1px solid rgba(20, 184, 166, 0.35); }}
        .badge-remotive {{ background: rgba(45, 212, 191, 0.15); color: #2dd4bf; border: 1px solid rgba(45, 212, 191, 0.35); }}
        .badge-himalayas {{ background: rgba(14, 165, 233, 0.15); color: #38bdf8; border: 1px solid rgba(14, 165, 233, 0.35); }}
        .badge-jobicy {{ background: rgba(99, 102, 241, 0.15); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.35); }}
        .badge-hackernews {{ background: rgba(249, 115, 22, 0.15); color: #fb923c; border: 1px solid rgba(249, 115, 22, 0.35); }}
        .badge-default {{ background: #1e293b; color: #cbd5e1; border: 1px solid #334155; }}

        .job-title {{ font-size: 19px; font-weight: 700; color: #fff; margin: 12px 0 8px 0; line-height: 1.35; }}
        
        .pill-row {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }}
        .pill {{ font-size: 12px; padding: 3px 8px; border-radius: 5px; background: #1e293b; color: #cbd5e1; border: 1px solid #334155; }}
        .pill-salary {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border-color: rgba(16, 185, 129, 0.3); font-weight: 600; }}
        .pill-remote {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border-color: rgba(245, 158, 11, 0.3); font-weight: 600; }}
        .pill-hybrid {{ background: rgba(168, 85, 247, 0.15); color: #c084fc; border-color: rgba(168, 85, 247, 0.3); font-weight: 600; }}
        .pill-onsite {{ background: rgba(100, 116, 139, 0.15); color: #94a3b8; border-color: rgba(100, 116, 139, 0.3); font-weight: 600; }}

        .job-meta {{ display: flex; flex-direction: column; gap: 6px; font-size: 13px; color: var(--text-secondary); margin-bottom: 14px; }}
        .meta-item {{ display: flex; align-items: center; gap: 8px; }}

        .skills-list {{ display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 14px; }}
        .skill-tag {{ font-size: 11px; padding: 2px 7px; border-radius: 4px; background: rgba(56, 189, 248, 0.08); color: var(--accent); border: 1px solid rgba(56, 189, 248, 0.2); }}

        .about-company-snippet {{ font-size: 12px; color: #94a3b8; background: #0f172a; padding: 8px 10px; border-radius: 6px; border-left: 3px solid var(--accent); margin-bottom: 16px; line-height: 1.4; max-height: 70px; overflow: hidden; text-overflow: ellipsis; }}

        .apply-btn {{ display: inline-flex; align-items: center; justify-content: center; width: 100%; padding: 12px 18px; background: var(--accent); color: #0b0f19; font-weight: 700; text-decoration: none; border-radius: 9px; transition: all 0.2s; font-size: 14px; gap: 8px; box-shadow: 0 4px 12px rgba(56, 189, 248, 0.25); }}
        .apply-btn:hover {{ background: var(--accent-hover); color: #fff; transform: translateY(-1px); box-shadow: 0 6px 16px rgba(56, 189, 248, 0.4); }}
        .no-results {{ text-align: center; padding: 60px 20px; color: var(--text-secondary); grid-column: 1 / -1; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>💼 Job & Company Intelligence Platform</h1>
                <div class="header-meta">
                    Query: <strong>{html.escape(query or "All Roles")}</strong> &bull; Location: <strong>{html.escape(location or "Global / Remote")}</strong>
                </div>
            </div>
            <div>
                <span class="stats-badge" id="job-count-badge">Loading...</span>
            </div>
        </header>

        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="Search by role, company, skills, or location..." oninput="filterJobs()">
            </div>
            <select id="statusFilter" class="filter-select" onchange="filterJobs()">
                <option value="ALL">All Statuses (Active & Closed)</option>
                <option value="Active">🟢 Ongoing / Active Only</option>
                <option value="Closed">🔴 Closed / Expired Only</option>
            </select>
            <select id="platformFilter" class="filter-select" onchange="filterJobs()">
                <option value="ALL">All Platforms</option>
            </select>
        </div>

        <div class="jobs-grid" id="jobsGrid"></div>
        <div id="noResults" class="no-results" style="display: none;">
            <h3>No jobs found matching your filters</h3>
            <p>Try searching with broader terms or selecting All Platforms.</p>
        </div>
    </div>

    <script>
        const allJobs = {jobs_json};

        function getPlatformBadgeClass(plat) {{
            const p = plat.toLowerCase();
            if (p.includes('linkedin')) return 'badge-linkedin';
            if (p.includes('naukri')) return 'badge-naukri';
            if (p.includes('indeed')) return 'badge-indeed';
            if (p.includes('geeks')) return 'badge-geeksforgeeks';
            if (p.includes('instahyre')) return 'badge-instahyre';
            if (p.includes('toptech')) return 'badge-toptech';
            if (p.includes('cryptojobs')) return 'badge-cryptojobs';
            if (p.includes('nodesk')) return 'badge-nodesk';
            if (p.includes('internshala')) return 'badge-internshala';
            if (p.includes('remotive')) return 'badge-remotive';
            if (p.includes('himalayas')) return 'badge-himalayas';
            if (p.includes('jobicy')) return 'badge-jobicy';
            if (p.includes('hackernews')) return 'badge-hackernews';
            return 'badge-default';
        }}

        function initPlatforms() {{
            const select = document.getElementById('platformFilter');
            const platforms = new Set();
            allJobs.forEach(j => {{ if (j.platform) platforms.add(j.platform); }});
            platforms.forEach(plat => {{
                const opt = document.createElement('option');
                opt.value = plat;
                opt.textContent = plat;
                select.appendChild(opt);
            }});
        }}

        function renderJobs(jobs) {{
            const grid = document.getElementById('jobsGrid');
            const noRes = document.getElementById('noResults');
            const badge = document.getElementById('job-count-badge');
            
            badge.textContent = `${{jobs.length}} Openings Found`;
            grid.innerHTML = '';

            if (jobs.length === 0) {{
                noRes.style.display = 'block';
                return;
            }}
            noRes.style.display = 'none';

            jobs.forEach((job, idx) => {{
                const card = document.createElement('div');
                card.className = 'job-card';
                const badgeClass = getPlatformBadgeClass(job.platform || '');
                
                // Company logo or initial
                let logoHtml = '';
                const initialChar = (job.company || 'C').charAt(0).toUpperCase();
                if (job.company_logo && job.company_logo.startsWith('http')) {{
                    logoHtml = `<img src="${{job.company_logo}}" alt="${{job.company}}" class="company-logo" onerror="this.style.display='none'">`;
                }} else {{
                    logoHtml = `<div class="company-initial">${{initialChar}}</div>`;
                }}

                // Website link
                const websiteHtml = job.company_website 
                    ? `<a href="${{job.company_website}}" target="_blank" rel="noopener noreferrer" class="company-link">🌐 Visit Company Website ↗</a>` 
                    : '';

                // Pills
                let pillsHtml = '';
                const workplace = job.workplace_type || (job.is_remote ? 'Remote' : 'Onsite');
                const wpClass = workplace.toLowerCase();
                pillsHtml += `<span class="pill pill-${{wpClass}}">🏢 ${{workplace}}</span>`;
                if (job.salary) pillsHtml += `<span class="pill pill-salary">💰 ${{job.salary}}</span>`;
                if (job.experience) pillsHtml += `<span class="pill">⏳ ${{job.experience}}</span>`;
                if (job.job_type) pillsHtml += `<span class="pill">${{job.job_type}}</span>`;

                // Skills
                let skillsHtml = '';
                if (job.skills && job.skills.length > 0) {{
                    const skillsPills = job.skills.slice(0, 5).map(s => `<span class="skill-tag">${{s}}</span>`).join('');
                    skillsHtml = `<div class="skills-list">${{skillsPills}}</div>`;
                }}

                // Company Description snippet
                let companyDescHtml = '';
                if (job.company_description) {{
                    companyDescHtml = `<div class="about-company-snippet" title="${{job.company_description}}"><strong>About Company:</strong> ${{job.company_description}}</div>`;
                }}

                const dateHtml = job.date_posted ? `<div class="meta-item">📅 <span>Posted: ${{job.date_posted}}</span></div>` : '';

                const isClosed = (job.status === 'Closed');
                const statusBadgeClass = isClosed ? 'status-closed' : 'status-active';
                const statusText = isClosed ? 'Closed' : 'Active';
                const statusBadgeHtml = `<span class="status-badge ${{statusBadgeClass}}">${{statusText}}</span>`;
                const applyBtnText = isClosed ? 'View Closed Opening &rarr;' : 'Apply / View Opening &rarr;';
                const applyBtnClass = isClosed ? 'apply-btn apply-btn-closed' : 'apply-btn';

                card.innerHTML = `
                    <div>
                        <div class="card-top">
                            <div class="company-header">
                                ${{logoHtml}}
                                <div class="company-info">
                                    <div class="company-name">${{job.company}}</div>
                                    ${{websiteHtml}}
                                </div>
                            </div>
                            <div style="display: flex; gap: 6px; align-items: center;">
                                ${{statusBadgeHtml}}
                                <span class="platform-badge ${{badgeClass}}">${{job.platform}}</span>
                            </div>
                        </div>

                        <h2 class="job-title">${{job.title}}</h2>

                        <div class="pill-row">
                            ${{pillsHtml}}
                        </div>

                        <div class="job-meta">
                            <div class="meta-item">📍 <span>${{job.location || 'Location Not Specified'}}</span></div>
                            ${{dateHtml}}
                        </div>

                        ${{skillsHtml}}
                        ${{companyDescHtml}}
                    </div>

                    <a href="${{job.url}}" target="_blank" rel="noopener noreferrer" class="${{applyBtnClass}}">
                        ${{applyBtnText}}
                    </a>
                `;
                grid.appendChild(card);
            }});
        }}

        function filterJobs() {{
            const text = document.getElementById('searchInput').value.toLowerCase().trim();
            const platform = document.getElementById('platformFilter').value;
            const statusFilter = document.getElementById('statusFilter').value;

            const filtered = allJobs.filter(j => {{
                const jobStatus = j.status || 'Active';
                const matchStatus = (statusFilter === 'ALL' || jobStatus === statusFilter);
                const matchPlatform = (platform === 'ALL' || j.platform === platform);
                const skillsStr = (j.skills || []).join(' ');
                const fullText = `${{j.title}} ${{j.company}} ${{j.location}} ${{j.salary || ''}} ${{j.platform}} ${{skillsStr}} ${{j.company_description || ''}} ${{jobStatus}}`.toLowerCase();
                const matchText = !text || fullText.includes(text);
                return matchStatus && matchPlatform && matchText;
            }});

            renderJobs(filtered);
        }}

        initPlatforms();
        renderJobs(allJobs);
    </script>
</body>
</html>
"""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html_content)
