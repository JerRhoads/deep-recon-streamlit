"""
Deep Recon v3 — AI-Powered Profile Intelligence & Outreach
Streamlit application with Apollo.io enrichment + Clay-style waterfall search
"""

import streamlit as st
import anthropic
import requests
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Deep Recon — Profile Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=Fira+Code:wght@400;500;600;700&display=swap');

/* Global */
.stApp { background-color: #0b0b0b; }
h1, h2, h3, h4 { font-family: 'Fira Code', monospace !important; }
p, li, span, div { font-family: 'Outfit', sans-serif; }

/* Header */
.main-header {
    padding: 1.5rem 0 1rem;
    border-bottom: 1px solid #1a1a1a;
    margin-bottom: 1.5rem;
}
.main-header h1 {
    font-size: 1.4rem;
    letter-spacing: 3px;
    color: #ffffff;
    margin: 0;
}
.main-header p {
    font-size: 0.7rem;
    color: #555;
    letter-spacing: 1px;
    margin: 0;
}

/* Cards */
.dossier-card {
    background: #121212;
    border: 1px solid #1c1c1c;
    border-radius: 10px;
    padding: 1.2rem;
    margin-bottom: 0.8rem;
}
.dossier-card-accent {
    background: #121212;
    border: 1px solid #1c1c1c;
    border-top: 2px solid #d4a843;
    border-radius: 10px;
    padding: 1.2rem;
    margin-bottom: 0.8rem;
}
.card-label {
    font-size: 0.75rem;
    font-weight: 700;
    color: #888;
    margin-bottom: 0.6rem;
    letter-spacing: 0.3px;
}
.card-text { font-size: 0.85rem; line-height: 1.7; color: #bbb; }
.sub-label {
    font-size: 0.65rem;
    font-weight: 600;
    color: #666;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-top: 0.8rem;
    margin-bottom: 0.25rem;
}

/* Tags */
.tag {
    display: inline-block;
    font-size: 0.65rem;
    padding: 3px 9px;
    background: rgba(212,168,67,0.06);
    border: 1px solid rgba(212,168,67,0.1);
    border-radius: 3px;
    color: #d4a843;
    font-family: 'Fira Code', monospace;
    margin: 2px 4px 2px 0;
}
.gap-tag {
    display: inline-block;
    font-size: 0.65rem;
    padding: 3px 9px;
    background: rgba(212,168,67,0.03);
    border: 1px solid rgba(212,168,67,0.06);
    border-radius: 3px;
    color: #888;
    font-style: italic;
    margin: 2px 4px 2px 0;
}
.badge {
    display: inline-block;
    font-size: 0.6rem;
    padding: 3px 8px;
    border-radius: 3px;
    font-family: 'Fira Code', monospace;
    font-weight: 700;
    letter-spacing: 0.8px;
}
.badge-high { background: rgba(0,184,148,0.1); color: #00b894; }
.badge-medium { background: rgba(212,168,67,0.1); color: #d4a843; }
.badge-low { background: rgba(255,99,99,0.1); color: #ff6363; }
.badge-apollo { background: rgba(0,184,148,0.1); color: #00b894; }

/* Message variant cards */
.msg-card {
    background: #121212;
    border: 1px solid #1c1c1c;
    border-radius: 9px;
    overflow: hidden;
    margin-bottom: 0.8rem;
}
.msg-header {
    padding: 0.6rem 1rem;
    background: #151515;
    border-bottom: 1px solid #181818;
    font-size: 0.8rem;
    font-weight: 600;
    color: #ccc;
}
.msg-body {
    padding: 1rem 1.2rem;
    font-size: 0.85rem;
    line-height: 1.75;
    color: #ccc;
}

/* Name styling */
.profile-name { font-size: 1.4rem; font-weight: 700; color: #ffffff; }
.profile-meta { font-size: 0.85rem; color: #d4a843; font-weight: 500; margin-top: 0.2rem; }
.profile-detail { font-size: 0.75rem; color: #666; margin-top: 0.2rem; }

/* Section headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 1.8rem 0 1rem;
    font-size: 0.85rem;
    font-weight: 600;
    color: #999;
}
.section-tag {
    font-size: 0.6rem;
    padding: 3px 8px;
    background: rgba(212,168,67,0.08);
    color: #d4a843;
    border-radius: 3px;
    font-family: 'Fira Code', monospace;
    font-weight: 700;
    letter-spacing: 0.8px;
}

/* Work items */
.work-item {
    padding: 0.4rem 0;
    border-bottom: 1px solid #1a1a1a;
}
.work-title { font-size: 0.85rem; font-weight: 600; color: #ddd; }
.work-desc { font-size: 0.75rem; color: #888; margin-top: 0.15rem; line-height: 1.5; }

/* Starter boxes */
.starter-box {
    font-size: 0.78rem;
    color: #bbb;
    padding: 0.6rem 0.8rem;
    background: #181818;
    border-radius: 5px;
    margin-bottom: 0.4rem;
    line-height: 1.5;
}

/* Bullet */
.bullet-line { font-size: 0.85rem; color: #bbb; padding: 0.2rem 0; line-height: 1.5; }

/* Hide streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Input styling */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background-color: #181818 !important;
    border-color: #242424 !important;
    color: #ffffff !important;
    font-family: 'Outfit', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #d4a843 !important;
    box-shadow: 0 0 0 2px rgba(212,168,67,0.07) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #0e0e0e;
    border-right: 1px solid #1a1a1a;
}
section[data-testid="stSidebar"] .stTextInput > div > div > input {
    font-family: 'Fira Code', monospace !important;
    font-size: 0.8rem;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
TONES = {
    "⚡ Direct & Bold": "Write in a direct, confident tone. Lead with value. No fluff. Be bold and specific. Short sentences. Clear ask.",
    "☀️ Warm & Genuine": "Write in a warm, genuine tone. Show authentic curiosity about their work. Conversational but substantive.",
    "💬 Casual & Brief": "Write casually — like a DM to a smart peer. Under 80 words. Lowercase ok. Skip formalities entirely.",
    "🏛️ Executive": "Write in a polished, executive tone. Sophisticated vocabulary. Well-structured. Reference strategic themes.",
}


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def name_from_url(url: str) -> str:
    m = re.search(r"linkedin\.com/in/([^/?#]+)", url)
    if m:
        slug = m.group(1)
        name = re.sub(r"\d+", "", slug).replace("-", " ").strip()
        return name.title()
    return ""


def call_claude(system: str, user: str, api_key: str, use_search: bool = True) -> str:
    """Call Claude API with optional web search."""
    client = anthropic.Anthropic(api_key=api_key)

    kwargs = dict(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    if use_search:
        kwargs["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]

    response = client.messages.create(**kwargs)

    texts = [block.text for block in response.content if hasattr(block, "text")]
    return "\n".join(texts)


def call_apollo(api_key: str, linkedin_url: str) -> dict:
    """
    Apollo People Enrichment — POST /api/v1/people/match
    Free tier: ~50 credits/month. 1 credit per successful match.
    """
    try:
        resp = requests.post(
            "https://api.apollo.io/api/v1/people/match",
            json={
                "api_key": api_key,
                "linkedin_url": linkedin_url,
                "reveal_personal_emails": False,
                "reveal_phone_number": False,
            },
            headers={"Content-Type": "application/json", "Cache-Control": "no-cache"},
            timeout=15,
        )
        if resp.status_code == 429:
            return {"ok": False, "reason": "rate_limit", "data": None}
        if resp.status_code == 401:
            return {"ok": False, "reason": "auth_error", "data": None}
        if resp.status_code != 200:
            return {"ok": False, "reason": f"http_{resp.status_code}", "data": None}

        data = resp.json()
        if data.get("person"):
            return {"ok": True, "reason": None, "data": data["person"]}
        return {"ok": False, "reason": "no_match", "data": None}
    except requests.exceptions.Timeout:
        return {"ok": False, "reason": "timeout", "data": None}
    except Exception as e:
        return {"ok": False, "reason": str(e), "data": None}


def format_apollo_context(person: dict) -> str:
    """Format Apollo person data into a readable context string."""
    lines = [
        f"- Name: {person.get('name', 'N/A')}",
        f"- Title: {person.get('title', 'N/A')}",
        f"- Headline: {person.get('headline', 'N/A')}",
        f"- LinkedIn: {person.get('linkedin_url', 'N/A')}",
        f"- Email Status: {person.get('email_status', 'N/A')}",
        f"- Seniority: {person.get('seniority', 'N/A')}",
        f"- Departments: {', '.join(person.get('departments', [])) or 'N/A'}",
        f"- Functions: {', '.join(person.get('functions', [])) or 'N/A'}",
    ]

    loc_parts = [person.get("city"), person.get("state"), person.get("country")]
    lines.append(f"- Location: {', '.join(p for p in loc_parts if p) or 'N/A'}")

    org = person.get("organization", {})
    if org:
        lines.append(f"- Company: {org.get('name', 'N/A')}")
        lines.append(f"- Company Domain: {org.get('website_url', 'N/A')}")
        lines.append(f"- Industry: {org.get('industry', 'N/A')}")
        lines.append(f"- Employee Count: {org.get('estimated_num_employees', 'N/A')}")

    history = person.get("employment_history", [])
    if history:
        hist_strs = []
        for h in history[:5]:
            current = " (current)" if h.get("current") else ""
            hist_strs.append(f"  • {h.get('title', '?')} at {h.get('organization_name', '?')}{current}")
        lines.append("- Employment History:\n" + "\n".join(hist_strs))

    return "\n".join(lines)


# ─────────────────────────────────────────────
# MAIN RESEARCH PIPELINE
# ─────────────────────────────────────────────
def run_research(
    linkedin_url: str,
    claude_api_key: str,
    apollo_api_key: str | None,
    your_role: str,
    purpose: str,
    writing_sample: str,
    selected_tones: list[str],
    status_container,
):
    """Run the full 6-phase research pipeline."""

    name = name_from_url(linkedin_url)
    apollo_data = None

    # ═══ Phase 1: Apollo Enrichment ═══
    with status_container.status("◆ Phase 1 — Apollo Enrichment", expanded=True) as s:
        if apollo_api_key:
            s.write("Calling Apollo People Match API...")
            result = call_apollo(apollo_api_key, linkedin_url)
            if result["ok"]:
                apollo_data = result["data"]
                s.write(f"✅ Apollo returned: **{apollo_data.get('name', 'N/A')}** — {apollo_data.get('title', 'N/A')}")
            else:
                reasons = {
                    "rate_limit": "Rate limit hit (free tier: ~50/month)",
                    "auth_error": "API key invalid or expired",
                    "no_match": "No matching person found in Apollo's database",
                    "timeout": "Request timed out",
                }
                s.write(f"⚠️ {reasons.get(result['reason'], result['reason'])} — falling back to web search")
        else:
            s.write("No Apollo key configured — skipping API enrichment")
        s.update(label="✓ Phase 1 — Apollo Enrichment", state="complete")

    apollo_context = ""
    if apollo_data:
        apollo_context = f"\n\nAPOLLO ENRICHMENT DATA (structured):\n{format_apollo_context(apollo_data)}"

    # ═══ Phase 2: Waterfall Web Enrichment ═══
    with status_container.status("◈ Phase 2 — Waterfall Enrichment (3 parallel passes)", expanded=True) as s:
        s.write("Running Clay-style waterfall enrichment via web search...")

        def _identity():
            return call_claude(
                "You are a professional data enrichment engine. Use web search to find comprehensive identity data.",
                f"Enrich this LinkedIn profile: {linkedin_url}{f' (Name: {name})' if name else ''}{apollo_context}\n\nFind ALL:\n1. Full name, current title, seniority\n2. Current company and specific team/department\n3. Previous roles and career trajectory\n4. Education\n5. Location\n6. Professional summary\n\nReturn structured identity enrichment report.",
                claude_api_key, True,
            )

        def _firmographic():
            return call_claude(
                "You are a B2B firmographic data enrichment engine. Research the person's company deeply.",
                f"Person: {linkedin_url}{f' ({name})' if name else ''}{apollo_context}\n\nEnrich FIRMOGRAPHIC data:\n1. Company name, domain, founding year\n2. Industry\n3. Employee count\n4. Funding stage and total raised\n5. Revenue range\n6. Tech stack\n7. HQ location\n8. Key competitors\n9. Recent company news\n10. Mission/values\n\nReturn structured firmographic report.",
                claude_api_key, True,
            )

        def _social():
            return call_claude(
                "You are a social media and content enrichment engine.",
                f"Person: {linkedin_url}{f' ({name})' if name else ''}{apollo_context}\n\nFind ONLINE PRESENCE:\n1. Twitter/X handle + recent posts\n2. GitHub profile + repos\n3. Personal website/blog\n4. Newsletter/Substack/Medium\n5. Podcast appearances\n6. Conference talks\n7. Published articles/papers\n8. Topics they post about most\n\nReturn structured social/content report.",
                claude_api_key, True,
            )

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                executor.submit(_identity): "identity",
                executor.submit(_firmographic): "firmographic",
                executor.submit(_social): "social",
            }
            results = {}
            for future in as_completed(futures):
                label = futures[future]
                results[label] = future.result()
                s.write(f"  ✅ {label.title()} pass complete")

        identity_res = results["identity"]
        firmographic_res = results["firmographic"]
        social_res = results["social"]
        s.update(label="✓ Phase 2 — Waterfall Enrichment", state="complete")

    enriched_context = f"IDENTITY DATA:\n{identity_res}\n\nFIRMOGRAPHIC DATA:\n{firmographic_res}\n\nSOCIAL/CONTENT DATA:\n{social_res}"

    # ═══ Phase 3: Deep Research ═══
    with status_container.status("◇ Phase 3 — Deep Research (3 parallel tracks)", expanded=True) as s:
        s.write("Running deep research on company strategy, work output, and recent activity...")

        def _company():
            return call_claude(
                "You are a competitive intelligence analyst.",
                f"Context:\n{enriched_context}\n\nDEEP DIVE company + team:\n1. Current strategic direction\n2. Recent product launches\n3. Their team's contribution\n4. Leadership changes\n5. Press coverage\n6. Engineering blog/tech content\n7. Open job postings (reveals priorities)\n\nReturn comprehensive company strategy report.",
                claude_api_key, True,
            )

        def _work():
            return call_claude(
                "You are an expert at finding intellectual and professional output.",
                f"Context:\n{enriched_context}\n\nFind NOTABLE WORK:\n1. Products/features they built\n2. Published papers (with titles)\n3. Blog posts they authored\n4. Open source contributions (repo names)\n5. Patents\n6. Awards\n7. Specific talk titles\n8. Books/courses\n\nReturn detailed work output report.",
                claude_api_key, True,
            )

        def _recent():
            return call_claude(
                "You are an expert at tracking real-time professional activity.",
                f"Context:\n{enriched_context}\n\nRECENT ACTIVITY (last 3-6 months):\n1. Recent LinkedIn posts + topics\n2. Recent tweets\n3. Conference appearances\n4. Job changes/promotions\n5. Media mentions\n6. Current projects\n7. Causes they champion\n8. Strong opinions shared publicly\n\nReturn detailed recent activity report.",
                claude_api_key, True,
            )

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                executor.submit(_company): "company",
                executor.submit(_work): "work",
                executor.submit(_recent): "recent",
            }
            deep_results = {}
            for future in as_completed(futures):
                label = futures[future]
                deep_results[label] = future.result()
                s.write(f"  ✅ {label.title()} research complete")

        company_deep = deep_results["company"]
        work_deep = deep_results["work"]
        recent_deep = deep_results["recent"]
        s.update(label="✓ Phase 3 — Deep Research", state="complete")

    full_research = f"{enriched_context}\n\nCOMPANY STRATEGY:\n{company_deep}\n\nWORK OUTPUT:\n{work_deep}\n\nRECENT ACTIVITY:\n{recent_deep}"

    # ═══ Phase 4: Gap Analysis ═══
    with status_container.status("△ Phase 4 — Gap Analysis & Fill", expanded=True) as s:
        s.write("Reviewing all research for blind spots, then running targeted follow-up searches...")
        gap_res = call_claude(
            "You are a meticulous research QA analyst. Identify gaps then search to fill the TOP 3-5.",
            f"ALL RESEARCH:\n{full_research}\n\nIDENTIFY GAPS:\n1. Missing project/product names?\n2. Missing recent content they posted?\n3. Personal interests, hobbies, causes?\n4. Quotes or public statements revealing values?\n5. Mutual themes for outreach?\n\nSearch to fill gaps. Return: gaps found, new info, what remains unknown.",
            claude_api_key, True,
        )
        s.write("✅ Gap analysis and follow-up searches complete")
        s.update(label="✓ Phase 4 — Gap Analysis", state="complete")

    # ═══ Phase 5: Synthesis ═══
    with status_container.status("○ Phase 5 — Dossier Synthesis", expanded=True) as s:
        s.write("Compiling intelligence dossier with confidence scoring...")
        dossier_raw = call_claude(
            """Synthesize all research into structured JSON. Return ONLY valid JSON — no markdown fences, no preamble. Schema:
{
  "name": "string", "title": "string", "company": "string", "location": "string",
  "seniority": "string", "department": "string",
  "summary": "3-4 sentence exec summary",
  "companyIntel": {"overview": "string", "recentNews": "string", "marketPosition": "string", "teamContext": "string"},
  "expertise": ["area1", "area2"],
  "recentFocus": "paragraph",
  "notableWork": [{"title": "string", "description": "string"}],
  "onlinePresence": {"platforms": ["p1"], "contentThemes": ["t1"]},
  "personalInsights": "string",
  "connectionPoints": ["point1", "point2"],
  "conversationStarters": ["s1", "s2"],
  "confidence": "high/medium/low",
  "dataGaps": ["gap1"],
  "apolloEnriched": """ + str(apollo_data is not None).lower() + """
}""",
            f"Synthesize ALL:\n{full_research}\n\nGAP ANALYSIS:\n{gap_res}\n\n{f'APOLLO DATA:\\n{json.dumps(apollo_data, indent=2)}' if apollo_data else ''}\n\nReturn ONLY valid JSON.",
            claude_api_key, False,
        )

        try:
            cleaned = re.sub(r"```json|```", "", dossier_raw).strip()
            dossier = json.loads(cleaned)
        except json.JSONDecodeError:
            dossier = {"raw": dossier_raw, "parseError": True, "name": name or "Unknown"}

        s.write("✅ Dossier compiled")
        s.update(label="✓ Phase 5 — Dossier Synthesis", state="complete")

    # ═══ Phase 6: Message Craft ═══
    with status_container.status("□ Phase 6 — Message Craft", expanded=True) as s:
        s.write(f"Generating {len(selected_tones)} message variant(s) in parallel...")
        messages = {}

        def _craft_msg(tone_name: str, tone_prompt: str):
            is_casual = "casual" in tone_name.lower()
            style_instruction = ""
            if writing_sample:
                style_instruction = f'\nCRITICAL — match this writing style:\n"{writing_sample}"\nMimic tone, sentence structure, vocabulary, personality.'

            return call_claude(
                f"You are an expert outreach writer. {tone_prompt}{style_instruction}\n\nRULES:\n- Open with something SPECIFIC about their recent work\n- Reference 2-3 concrete named details (projects, papers, talks)\n- Show genuine domain understanding\n- NO generic phrases like 'I came across your profile'\n- End with a specific, low-friction ask\n{'- Under 80 words' if is_casual else '- 150-250 words'}",
                f"Write a {tone_name} outreach message:\n\n{full_research}\n\nGAP ANALYSIS:\n{gap_res}\n\nDOSSIER:\n{json.dumps(dossier, indent=2)}\n\nSENDER: {your_role or 'Not specified'}\nPURPOSE: {purpose or 'General networking'}\n\nReturn ONLY the message text.",
                claude_api_key, False,
            )

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {}
            for tone_name in selected_tones:
                tone_prompt = TONES[tone_name]
                futures[executor.submit(_craft_msg, tone_name, tone_prompt)] = tone_name

            for future in as_completed(futures):
                tone = futures[future]
                messages[tone] = future.result().strip()
                s.write(f"  ✅ {tone} variant complete")

        s.update(label="✓ Phase 6 — Message Craft", state="complete")

    return {
        "dossier": dossier,
        "messages": messages,
        "apollo_data": apollo_data,
    }


# ─────────────────────────────────────────────
# RENDER FUNCTIONS
# ─────────────────────────────────────────────
def render_dossier(dossier: dict):
    """Render the intelligence dossier as styled HTML + Streamlit components."""

    if dossier.get("parseError"):
        st.markdown(f'<div class="dossier-card"><div class="card-text">{dossier.get("raw", "No data")}</div></div>', unsafe_allow_html=True)
        return

    # Header card
    badges_html = ""
    if dossier.get("apolloEnriched"):
        badges_html += '<span class="badge badge-apollo">APOLLO ✓</span> '
    conf = dossier.get("confidence", "")
    if conf:
        badges_html += f'<span class="badge badge-{conf}">{conf.upper()} CONFIDENCE</span>'

    detail_parts = []
    if dossier.get("location"):
        detail_parts.append(f"📍 {dossier['location']}")
    if dossier.get("seniority"):
        detail_parts.append(f"📊 {dossier['seniority']}")
    if dossier.get("department"):
        detail_parts.append(f"🏢 {dossier['department']}")
    detail_html = " &nbsp;·&nbsp; ".join(detail_parts)

    expertise_html = ""
    for e in dossier.get("expertise", []):
        expertise_html += f'<span class="tag">{e}</span>'

    summary_html = f'<p class="card-text" style="margin-top:1rem; padding-top:1rem; border-top:1px solid #1a1a1a;">{dossier.get("summary", "")}</p>' if dossier.get("summary") else ""

    st.markdown(f"""
    <div class="dossier-card-accent">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:8px;">
            <div>
                <div class="profile-name">{dossier.get('name', 'Unknown')}</div>
                <div class="profile-meta">{dossier.get('title', '')} · {dossier.get('company', '')}</div>
                <div class="profile-detail">{detail_html}</div>
            </div>
            <div>{badges_html}</div>
        </div>
        {summary_html}
        <div style="margin-top:0.8rem;">{expertise_html}</div>
    </div>
    """, unsafe_allow_html=True)

    # Two-column layout for detail cards
    col1, col2 = st.columns(2)

    # Company Intel
    ci = dossier.get("companyIntel", {})
    if ci:
        with col1:
            ci_html = '<div class="card-label">🏢 Company Intel</div>'
            if isinstance(ci, str):
                ci_html += f'<p class="card-text">{ci}</p>'
            else:
                if ci.get("overview"):
                    ci_html += f'<p class="card-text">{ci["overview"]}</p>'
                if ci.get("teamContext"):
                    ci_html += f'<div class="sub-label">Their Team</div><p class="card-text">{ci["teamContext"]}</p>'
                if ci.get("recentNews"):
                    ci_html += f'<div class="sub-label">Recent News</div><p class="card-text">{ci["recentNews"]}</p>'
                if ci.get("marketPosition"):
                    ci_html += f'<div class="sub-label">Market Position</div><p class="card-text">{ci["marketPosition"]}</p>'
            st.markdown(f'<div class="dossier-card">{ci_html}</div>', unsafe_allow_html=True)

    # Recent Focus
    if dossier.get("recentFocus"):
        with col2:
            st.markdown(f'<div class="dossier-card"><div class="card-label">📡 Current Focus</div><p class="card-text">{dossier["recentFocus"]}</p></div>', unsafe_allow_html=True)

    # Notable Work
    nw = dossier.get("notableWork", [])
    if nw:
        with col1:
            work_html = '<div class="card-label">🏆 Notable Work</div>'
            for w in nw:
                if isinstance(w, str):
                    work_html += f'<div class="work-item"><div class="work-title">{w}</div></div>'
                else:
                    desc = f'<div class="work-desc">{w.get("description", "")}</div>' if w.get("description") else ""
                    work_html += f'<div class="work-item"><div class="work-title">{w.get("title", "")}</div>{desc}</div>'
            st.markdown(f'<div class="dossier-card">{work_html}</div>', unsafe_allow_html=True)

    # Online Presence
    op = dossier.get("onlinePresence", {})
    if op:
        with col2:
            op_html = '<div class="card-label">🌐 Online Presence</div>'
            for p in op.get("platforms", []):
                op_html += f'<span class="tag" style="background:#181818; border-color:#242424; color:#aaa;">{p}</span> '
            themes = op.get("contentThemes", [])
            if themes:
                op_html += '<div class="sub-label">Content Themes</div>'
                for t in themes:
                    op_html += f'<span class="tag">{t}</span> '
            st.markdown(f'<div class="dossier-card">{op_html}</div>', unsafe_allow_html=True)

    # Personal Insights
    if dossier.get("personalInsights"):
        with col2:
            st.markdown(f'<div class="dossier-card"><div class="card-label">💡 Personal Insights</div><p class="card-text">{dossier["personalInsights"]}</p></div>', unsafe_allow_html=True)

    # Connection Points & Conversation Starters
    cp_col, cs_col = st.columns(2)
    cps = dossier.get("connectionPoints", [])
    if cps:
        with cp_col:
            cp_html = '<div class="card-label">🔗 Connection Points</div>'
            for c in cps:
                cp_html += f'<div class="bullet-line">▸ {c}</div>'
            st.markdown(f'<div class="dossier-card">{cp_html}</div>', unsafe_allow_html=True)

    css = dossier.get("conversationStarters", [])
    if css:
        with cs_col:
            cs_html = '<div class="card-label">💬 Conversation Starters</div>'
            for c in css:
                cs_html += f'<div class="starter-box">{c}</div>'
            st.markdown(f'<div class="dossier-card">{cs_html}</div>', unsafe_allow_html=True)

    # Data Gaps
    gaps = dossier.get("dataGaps", [])
    if gaps:
        gap_html = '<div class="card-label">⚠️ Research Gaps</div>'
        for g in gaps:
            gap_html += f'<span class="gap-tag">{g}</span> '
        st.markdown(f'<div class="dossier-card" style="border-left:2px solid rgba(212,168,67,0.2);">{gap_html}</div>', unsafe_allow_html=True)


def render_messages(messages: dict):
    """Render message variants with copy buttons."""
    cols = st.columns(2)
    for idx, (tone, text) in enumerate(messages.items()):
        with cols[idx % 2]:
            st.markdown(f"""
            <div class="msg-card">
                <div class="msg-header">{tone}</div>
                <div class="msg-body">{text.replace(chr(10), '<br>')}</div>
            </div>
            """, unsafe_allow_html=True)
            st.code(text, language=None)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:1rem;">
        <svg width="26" height="26" viewBox="0 0 26 26" fill="none"><path d="M13 2L23 8V18L13 24L3 18V8L13 2Z" stroke="#d4a843" stroke-width="1.5"/><circle cx="13" cy="13" r="3" fill="#d4a843" opacity="0.3"/><circle cx="13" cy="13" r="1.2" fill="#d4a843"/></svg>
        <div>
            <div style="font-family:'Fira Code',monospace; font-weight:700; letter-spacing:2px; color:#fff; font-size:0.95rem;">DEEP RECON</div>
            <div style="font-size:0.6rem; color:#555; letter-spacing:0.5px;">Profile Intelligence Platform</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("##### 🔑 API Keys")

    claude_key = st.text_input(
        "Anthropic API Key",
        type="password",
        help="Required. Get one at console.anthropic.com",
        placeholder="sk-ant-...",
    )

    apollo_key = st.text_input(
        "Apollo.io API Key",
        type="password",
        help="Optional. Adds structured enrichment data. Free tier ≈ 50 credits/month.",
        placeholder="Your Apollo key",
    )

    if apollo_key:
        st.markdown('<span style="font-size:0.7rem; color:#00b894;">● Apollo connected</span>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("##### ℹ️ Architecture")
    st.markdown("""
    <div style="font-size:0.7rem; color:#888; line-height:1.6;">
    <strong style="color:#ccc;">6-phase pipeline:</strong><br>
    1. Apollo People Match API<br>
    2. Waterfall enrichment (3 parallel web searches)<br>
    3. Deep research (company + work + recent)<br>
    4. AI gap analysis + follow-up searches<br>
    5. Dossier synthesis with confidence scoring<br>
    6. Multi-tone message generation<br><br>
    <strong style="color:#d4a843;">Why no Clay API?</strong><br>
    Clay doesn't offer a public API. We replicate their waterfall enrichment pattern using AI web search — same data points, no Clay subscription needed.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        '<div style="font-size:0.6rem; color:#333; font-family:\'Fira Code\',monospace; letter-spacing:0.5px;">Deep Recon v3 · Streamlit Edition</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────

# Mode tabs
mode = st.radio("Mode", ["Single Profile", "Batch Mode (β)"], horizontal=True, label_visibility="collapsed")

if mode == "Single Profile":
    linkedin_url = st.text_input(
        "🎯 Target LinkedIn Profile",
        placeholder="https://linkedin.com/in/person-name",
    )
else:
    linkedin_urls_raw = st.text_area(
        "🎯 LinkedIn URLs (one per line)",
        placeholder="https://linkedin.com/in/person-one\nhttps://linkedin.com/in/person-two",
        height=120,
    )

col_a, col_b = st.columns(2)
with col_a:
    your_role = st.text_input("👤 Your Role", placeholder="VP Engineering at Acme Corp")
with col_b:
    purpose = st.text_input("🎯 Outreach Purpose", placeholder="Recruiting, partnership, sales...")

writing_sample = st.text_area(
    "✍️ Writing Style Sample *(optional — paste a message you've written)*",
    placeholder="Hey Sarah — saw your talk at SaaStr on PLG metrics and it really resonated, especially the bit about...",
    height=80,
)

selected_tones = st.multiselect(
    "📨 Message Variants *(select 1+)*",
    options=list(TONES.keys()),
    default=["⚡ Direct & Bold", "☀️ Warm & Genuine"],
)

# Enrichment sources indicator
sources = ["Claude Web Search"]
if apollo_key:
    sources.append("Apollo People Match")
sources.append("Waterfall Enrichment (3-pass)")
st.caption(f"**Sources:** {' · '.join(sources)}")

# Launch button
if mode == "Single Profile":
    can_launch = bool(linkedin_url and linkedin_url.strip() and claude_key and selected_tones)
    if st.button("🚀 INITIATE DEEP RESEARCH", use_container_width=True, disabled=not can_launch, type="primary"):
        if not claude_key:
            st.error("Please add your Anthropic API key in the sidebar.")
        elif not selected_tones:
            st.error("Please select at least one message tone.")
        else:
            status_area = st.container()
            try:
                result = run_research(
                    linkedin_url=linkedin_url.strip(),
                    claude_api_key=claude_key.strip(),
                    apollo_api_key=apollo_key.strip() if apollo_key else None,
                    your_role=your_role,
                    purpose=purpose,
                    writing_sample=writing_sample,
                    selected_tones=selected_tones,
                    status_container=status_area,
                )

                st.markdown('<div class="section-header"><span class="section-tag">INTEL</span> Intelligence Dossier</div>', unsafe_allow_html=True)
                render_dossier(result["dossier"])

                st.markdown('<div class="section-header"><span class="section-tag">OUT</span> Tailored Outreach Messages</div>', unsafe_allow_html=True)
                render_messages(result["messages"])

            except Exception as e:
                st.error(f"**Research failed:** {e}")

else:
    urls = [u.strip() for u in linkedin_urls_raw.split("\n") if "linkedin.com/in/" in u] if "linkedin_urls_raw" in dir() else []
    can_launch = bool(urls and claude_key and selected_tones)

    st.caption(f"{len(urls)} valid LinkedIn URL(s) detected" if urls else "Paste LinkedIn URLs above")

    if st.button("🚀 LAUNCH BATCH RESEARCH", use_container_width=True, disabled=not can_launch, type="primary"):
        if not claude_key:
            st.error("Please add your Anthropic API key in the sidebar.")
        else:
            progress = st.progress(0, text="Starting batch research...")
            for idx, url in enumerate(urls):
                progress.progress((idx) / len(urls), text=f"Researching profile {idx + 1}/{len(urls)}...")
                st.markdown(f"---\n### Profile #{idx + 1}: `{url}`")

                status_area = st.container()
                try:
                    result = run_research(
                        linkedin_url=url,
                        claude_api_key=claude_key.strip(),
                        apollo_api_key=apollo_key.strip() if apollo_key else None,
                        your_role=your_role,
                        purpose=purpose,
                        writing_sample=writing_sample,
                        selected_tones=selected_tones,
                        status_container=status_area,
                    )
                    render_dossier(result["dossier"])
                    render_messages(result["messages"])
                except Exception as e:
                    st.error(f"Failed for {url}: {e}")

            progress.progress(1.0, text="Batch research complete!")
