"""Regenerate the content sections of portfolio.html (product view) and
website.html (engineering view, the site's landing page).

Keeps each page's <head>, nav shell, hero, contact section and footer, and
rebuilds everything between the hero and the contact section from the
content below. Facts come from the master CV (../cv.md); do not add
metrics that are not there.

Usage: python3 tools/build_pages.py   (run from the portfolio folder)
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ─────────────────────────── components ───────────────────────────

def section_head(idx, pill, pill_cls, h2, desc):
    return f"""        <header class="section-head">
          <div class="section-tag-row">
            <span class="section-index-badge">{idx}</span>
            <span class="pill-tag pill-tag--{pill_cls}">{pill}</span>
          </div>
          <h2 class="section-heading-editorial">{h2}</h2>
          <p class="section-desc-editorial">{desc}</p>
        </header>"""


def pills(items, strong=0):
    out = []
    for i, it in enumerate(items):
        out.append(f'<li><span class="kw-pill">{it}</span></li>' if i < strong else f"<li>{it}</li>")
    return "\n              ".join(out)


def case(c, num):
    bullets = "\n".join(
        f'                    <li><strong class="text-accent">{b[0]}:</strong> {b[1]}</li>' for b in c["bullets"])
    parts = [f"""                <div class="case-box">
                  <span class="case-box__label">PROBLEM</span>
                  <p>{c['problem']}</p>
                </div>
                <div class="case-box">
                  <span class="case-box__label">MY ROLE</span>
                  <p>{c['role']}</p>
                </div>
                <div class="case-box case-box--wide">
                  <span class="case-box__label">{c.get('bullets_label', 'KEY DECISIONS')}</span>
                  <ul class="case-check-list">
{bullets}
                  </ul>
                </div>"""]
    if c.get("flow"):
        steps = []
        for i, (chip, sub, kind) in enumerate(c["flow"]):
            if i:
                steps.append('                    <div class="arch-arrow" aria-hidden="true">→</div>')
            steps.append(f"""                    <div class="arch-step">
                      <span class="arch-chip arch-chip--{kind}">{i + 1}. {chip}</span>
                      <span class="arch-sub">{sub}</span>
                    </div>""")
        parts.append(f"""                <div class="case-box case-box--diagram">
                  <span class="case-box__label">{c.get('flow_label', 'HOW IT WORKS')}</span>
                  <div class="arch-flow arch-flow--evlm">
{chr(10).join(steps)}
                  </div>
                </div>""")
    if c.get("outcomes") or c.get("stack"):
        inner = []
        if c.get("outcomes"):
            stats = "\n".join(f"""                    <div class="outcome-stat">
                      <span class="outcome-stat__num">{n}</span>
                      <span class="outcome-stat__text">{t}</span>
                    </div>""" for n, t in c["outcomes"])
            inner.append(f"""                  <span class="case-box__label">OUTCOME</span>
                  <div class="outcome-stat-row">
{stats}
                  </div>""")
        if c.get("stack"):
            inner.append(f"""                  <span class="case-box__label case-stack-label">STACK</span>
                  <ul class="cap-pill-list">
                    {''.join(f'<li>{s}</li>' for s in c['stack'])}
                  </ul>""")
        parts.append('                <div class="case-box case-box--metric">\n' + "\n".join(inner) + "\n                </div>")

    flagship = " case-card--flagship" if num == 1 else ""
    return f"""          <article class="case-card{flagship}" id="{c['id']}">
            <div class="case-card__header" role="button" tabindex="0" aria-expanded="false">
              <div class="case-card__num">{num:02d}</div>
              <div class="case-card__meta">
                <h3 class="case-card__title">{c['title']}</h3>
                <p class="case-card__subheading">{c['sub']}</p>
                <div class="case-card__tags">
                  <span class="case-badge">{c['badge']}</span>
                  <span class="case-sep">·</span>
                  <span class="case-corp">{c['corp']}</span>
                  <span class="case-sep">·</span>
                  <span class="case-metric">{c['metric']}</span>
                </div>
              </div>
              <div class="case-card__chevron" aria-hidden="true">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
              </div>
            </div>
            <div class="case-card__drawer">
              <div class="case-card__grid">
{chr(10).join(parts)}
              </div>
            </div>
          </article>"""


def cap_card(mark, title, items, strong, full=False, note=None):
    note_html = f'\n            <p class="cap-footnote">{note}</p>' if note else ""
    return f"""          <div class="cap-card{' cap-card--full' if full else ''}">
            <div class="cap-card__header">
              <span class="cap-card__mark">{mark}</span>
              <h3 class="cap-card__title">{title}</h3>
            </div>
            <ul class="cap-pill-list">
              {pills(items, strong)}
            </ul>{note_html}
          </div>"""


def timeline_row(years, role, corp, pill, pill_cls, desc, current=False):
    badge = '\n              <span class="timeline-badge timeline-badge--current">PRESENT</span>' if current else ""
    line = '' if role.startswith("B.Tech") else '\n              <div class="timeline-node-line"></div>'
    return f"""          <div class="timeline-row{' timeline-row--active' if current else ''}">
            <div class="timeline-row__side">{badge}
              <span class="timeline-year">{years}</span>
            </div>
            <div class="timeline-row__node">
              <div class="timeline-node-dot"></div>{line}
            </div>
            <div class="timeline-row__card">
              <div class="timeline-row__card-head">
                <div>
                  <h3 class="timeline-role">{role}</h3>
                  <span class="timeline-corp">{corp}</span>
                </div>
                <span class="pill-tag pill-tag--{pill_cls}">{pill}</span>
              </div>
              <p class="timeline-desc">{desc}</p>
            </div>
          </div>"""


ICONS = {
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 15h3"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "shop": '<path d="M3 9l1.5-5h15L21 9"/><path d="M4 9v11h16V9"/><path d="M3 9h18"/><path d="M10 20v-6h4v6"/>',
}


def build_card(icon, pill, pill_cls, title, desc, meta):
    return f"""          <div class="domain-card">
            <div class="domain-card__icon"><svg class="eng-ico" viewBox="0 0 24 24" aria-hidden="true">{ICONS[icon]}</svg></div>
            <span class="pill-tag pill-tag--{pill_cls}">{pill}</span>
            <h3 class="domain-card__title">{title}</h3>
            <p class="domain-card__desc">{desc}</p>
            <p class="build-meta">{meta}</p>
          </div>"""


HONORS = """            <div class="about-side-card">
              <h3 class="about-side-title">Honours &amp; Recognition</h3>
              <ul class="awards-list">
                <li>
                  <strong class="award-name">SAP Catalyst Award (2020)</strong>
                  <span class="award-desc">Engineering delivery and banking-connector reliability.</span>
                </li>
                <li>
                  <strong class="award-name">Appreciation Letter, RubyPixels (2017)</strong>
                  <span class="award-desc">Early technical contribution.</span>
                </li>
                <li>
                  <strong class="award-name">Best Outgoing Student Award (2012)</strong>
                  <span class="award-desc">Academic excellence and leadership.</span>
                </li>
              </ul>
            </div>"""


def about(creds, paras, other_href, other_label, at_a_glance):
    p = "\n".join(f"              <p>{x}</p>" for x in paras)
    glance = "\n".join(f'                <li><strong class="text-accent">{k}:</strong> {v}</li>' for k, v in at_a_glance)
    return f"""    <section class="section-editorial about-section" id="about">
      <div class="section-container">
{section_head('05', 'ABOUT', 'berry', 'About', 'Engineer by training, product owner by practice.')}
        <div class="about-grid-editorial">
          <div class="about-bio-card">
            <div class="about-profile-header">
              <div class="about-avatar-frame">
                <img src="assets/profile-pic.png" alt="Deepak Bharadwaj" width="80" height="80" loading="lazy">
              </div>
              <div>
                <h3 class="about-name">Deepak Bharadwaj</h3>
                <span class="about-creds">{creds}</span>
                <div class="about-meta-row">
                  <span class="about-loc">Bangalore, India</span>
                  <span class="about-sep">·</span>
                  <span class="about-exp">9 Years</span>
                </div>
              </div>
            </div>
            <div class="about-narrative">
{p}
              <p><a class="text-accent cross-view-link" href="{other_href}">{other_label} ↗</a></p>
            </div>
          </div>
          <div class="about-side-stack">
            <div class="about-side-card">
              <h3 class="about-side-title">At a Glance</h3>
              <ul class="principles-list">
{glance}
              </ul>
            </div>
{HONORS}
          </div>
        </div>
      </div>
    </section>"""


def middle(page):
    cases = "\n\n".join(case(c, i + 1) for i, c in enumerate(page["cases"]))
    caps = "\n\n".join(cap_card(*c[:4], **(c[4] if len(c) > 4 else {})) for c in page["caps"])
    rows = "\n\n".join(timeline_row(*r) for r in page["career"])
    builds = "\n".join(build_card(*b) for b in page["builds"])
    return f"""    <!-- ═══════════════ SELECTED WORK ═══════════════ -->
    <section class="section-editorial work-section" id="projects">
      <div class="section-container">
{section_head('01', page['work_pill'], 'coral', page['work_h2'], page['work_desc'])}
        <div class="cases-editorial">
{cases}
        </div>
      </div>
    </section>

    <!-- ═══════════════ EXPERTISE ═══════════════ -->
    <section class="section-editorial capabilities-section" id="capabilities">
      <div class="section-container">
{section_head('02', 'EXPERTISE', 'gold', page['caps_h2'], page['caps_desc'])}
        <div class="cap-grid-editorial">
{caps}
        </div>
      </div>
    </section>

    <!-- ═══════════════ CAREER ═══════════════ -->
    <section class="section-editorial career-section" id="career">
      <div class="section-container">
{section_head('03', 'CAREER', 'navy', 'Career', page['career_desc'])}
        <div class="editorial-timeline">
{rows}
        </div>
      </div>
    </section>

    <!-- ═══════════════ BUILT OUTSIDE WORK ═══════════════ -->
    <section class="section-editorial ev-domain-section" id="builds">
      <div class="section-container">
{section_head('04', 'SIDE PROJECTS', 'coral', 'Built Outside Work', page['builds_desc'])}
        <div class="ev-grid-editorial">
{builds}
        </div>
      </div>
    </section>

    <!-- ═══════════════ ABOUT ═══════════════ -->
{about(*page['about'])}

"""


# ─────────────────────────── shared content ───────────────────────────

OPS_FLOW = [
    ("Operator Question", "Natural language", "client"),
    ("AMS OAuth", "Tenant-scoped identity", "gw"),
    ("MCP Tools + RAG", "Platform data &amp; runbooks", "srv"),
    ("Verify Numbers", "Deterministic checks", "db"),
    ("Answer", "Eval-gated releases", "srv"),
]
EVLM_FLOW = [
    ("Transformer Telemetry", "Load vs rated limits", "client"),
    ("Evaluate", "Deficit (kW)", "gw"),
    ("Allocate", "Per-charger power limits", "srv"),
    ("Dispatch", "OCPP charging profiles", "db"),
    ("Verify", "Closed-loop telemetry", "srv"),
]

BUILDS_ENG = [
    ("calendar", "FULL-STACK · PAYMENTS", "mint", "Event Booking Platform",
     "Event discovery, time-slot booking and Razorpay payments for a dance studio's events, built and run solo. ₹10L+ in bookings; saves 20+ person-days of operations per event.",
     "Slot inventory · Razorpay · Automation"),
    ("chart", "DATA ENGINEERING", "gold", "SAP-Connected Dashboards for BIAL",
     "Automated pipelines from SAP systems into dashboards for Bangalore International Airport, with no manual exports.",
     "SAP → Automated ingestion → Dashboards"),
    ("shop", "REAL-TIME &amp; SMB APPS", "navy", "Game Server &amp; Small-Business Apps",
     "A multiplayer poker and rummy server on NestJS and Socket.io, plus applications for early-stage businesses, each scoped and shipped end to end.",
     "NestJS · Socket.io · WebSockets"),
]
BUILDS_PM = [
    ("calendar", "0 → 1 PRODUCT", "mint", "Event Booking Platform",
     "Discovery, slot booking and Razorpay checkout for a dance studio's events. I owned the journey, booking rules, payments and build. ₹10L+ in bookings; 20+ person-days saved per event.",
     "Discovery → Slot selection → Checkout"),
    ("chart", "OPERATIONS ANALYTICS", "gold", "SAP-Connected Dashboards for BIAL",
     "Reporting for Bangalore International Airport straight from SAP source data, automated end to end instead of manual extracts.",
     "SAP → Automated pipeline → Dashboards"),
    ("shop", "SMALL-BUSINESS SOFTWARE", "navy", "Apps for Early-Stage Businesses",
     "Several applications for new businesses: learning how each one runs, choosing the smallest useful first version, and shipping it.",
     "Discovery → MVP scope → Delivery"),
]

CAREER_SAP = ("2018 — 2022", "Software Developer", "SAP Labs · Bangalore", "SAP CATALYST AWARD", "gold",
              "Enterprise SaaS for banking and insurance clients in JavaScript, Node.js and SQL. Concurrency control that made the SAP PM module 5&times; faster; production support for Multi-Bank Connectivity across 115+ banks; four client implementations, including on-site delivery in Belgium.")
CAREER_EDU = ("2014 — 2018", "B.Tech, Computer Science &amp; Engineering", "SJCE, Mysore · GPA 9.2 / 10", "FOUNDATIONS", "navy",
              "SAP Labs internship (enterprise chatbot proof of concept, Python email adapter). Founding engineer at PiRuby: data platform over 5 GB of text and 1M metadata records.")


# ─────────────────────────── engineering view (/website) ───────────────────────────

WEBSITE = {
    "work_pill": "SELECTED WORK",
    "work_h2": "Systems I Designed, Built &amp; Ran",
    "work_desc": "One line each. Open a card for the problem, the decisions and the outcome.",
    "cases": [
        dict(id="case-ops-copilot",
             title="Ops Copilot: Production LLM Assistant on a Multi-Tenant Platform",
             sub="Natural-language analytics and charger diagnostics for operators, on a stateless MCP server with tenant-isolated tool calls, RAG and eval-gated releases.",
             badge="AI · LLM Agents", corp="Elocity CPMS", metric="MCP · RAG · Evals",
             problem="Operators needed fast answers from multi-tenant operational data. The assistant could never cross a tenant boundary, and every number it reported had to be right.",
             role="Designed and delivered it end to end: scope, tool design over existing platform services, identity, retrieval, verification and the release gate.",
             bullets=[("Stateless MCP server on EKS", "platform capabilities exposed as Model Context Protocol tools; scales and deploys like any other service."),
                      ("Tenant isolation by identity", "every tool call runs under the caller's AMS OAuth identity."),
                      ("RAG over runbooks", "diagnostic answers grounded in the team's own operational runbooks."),
                      ("Verified numbers", "figures checked deterministically against source data before they reach the user."),
                      ("Evals as a release gate", "no prompt, tool or model change ships without passing the harness.")],
             flow=OPS_FLOW, flow_label="REQUEST PATH",
             stack=["LLM tool calling", "MCP", "RAG", "Eval harness", "OAuth", "AWS EKS"]),
        dict(id="case-platform-scale",
             title="Event-Driven EV Charging Platform at 500K+ Daily Transactions",
             sub="Took a multi-tenant charge point management system from synchronous request chains to Kafka-backed microservices on Kubernetes, at 99.9% availability.",
             badge="Distributed Systems", corp="Elocity", metric="500K+ txns/day",
             problem="Bursty charger telemetry and session events were coupled to synchronous validation, persistence and payment calls, so one slow dependency could stall unrelated charging flows.",
             role="Founding engineer on the platform team and backend lead for the NestJS / TypeScript services: design, code, tuning and operations.",
             bullets=[("Kafka between domains", "telemetry, sessions and payments moved off the HTTP path; idempotent consumers handle redelivery."),
                      ("Redis Sentinel on hot reads", "charger status and session lookups served from cache, with failover tested."),
                      ("PostgreSQL tuning", "indexes and query plans reworked on the endpoints profiling flagged."),
                      ("Horizontal scaling on EKS", "stateless services scale by pod count; OCPP WebSockets handled separately.")],
             outcomes=[("500K+", "Daily transactions"), ("99.9%", "Availability"), ("Multi", "Tenants &amp; environments")],
             stack=["NestJS", "TypeScript", "Kafka", "Redis Sentinel", "PostgreSQL", "Elasticsearch", "EKS", "Helm", "Argo CD", "Istio"]),
        dict(id="case-evlm",
             title="EVLM: Greenfield Load Management, Scratch to Production in ~3 Months",
             sub="Utility demand-response product: transformer telemetry in, OCPP charging profiles out, built on reused platform services with AI-assisted development.",
             badge="0 → 1 Architecture", corp="Utilities", metric="~3 months",
             problem="Utilities must curtail EV charging before transformers exceed their limits, reconciling transformer readings with asynchronous telemetry from many charger vendors.",
             role="Architect and hands-on technical lead: service boundaries, Kafka pipelines, OCPP profile schemas, data model, EKS deployment and alerting.",
             bullets=[("Reuse, don't rebuild", "consumes the existing AMS identity and charging-platform services."),
                      ("Isolated control path", "a fault in the new product cannot destabilize the mature platform."),
                      ("Closed-loop control", "each curtailment is an OCPP SetChargingProfile, confirmed against later telemetry."),
                      ("Simulate before live control", "synthetic transformer load and mock OCPP exchanges exercised failure states."),
                      ("AI-assisted delivery", "Claude and Cursor for scaffolding, tests and simulation; design review stayed human.")],
             flow=EVLM_FLOW, flow_label="CONTROL LOOP",
             outcomes=[("~3 Mo", "Scratch to production"), ("Live", "Production deployment")]),
        dict(id="case-payments-identity",
             title="Payments, Billing &amp; Identity Redesign: 5&times; Concurrent Sessions",
             sub="Led the payments and user-management redesign that enabled 5&times; more concurrent sessions; built billing engines, tariffs and shared AMS identity.",
             badge="Financial Systems", corp="Elocity", metric="5&times; sessions",
             problem="Session prices combine kWh, time-of-use, idle and load-based dimensions with operator and host revenue splits, over networks where webhooks retry and chargers drop offline.",
             role="Built authentication, RBAC and subscription billing as a senior engineer, then led the payments and user-management redesign.",
             bullets=[("Explicit state machines", "payment and session states resolve retries and late events deterministically."),
                      ("Idempotency at the edges", "idempotency keys and idempotent consumers make redelivery safe."),
                      ("Exact arithmetic", "fixed-precision decimals for tariffs and revenue splits."),
                      ("One identity service", "JWT (RS256), social OAuth, RBAC and tenancy shared by every product.")],
             outcomes=[("5&times;", "Concurrent sessions"), ("1", "Shared identity service")],
             stack=["State machines", "Idempotency", "PostgreSQL", "Kafka", "JWT RS256", "OAuth", "RBAC", "Row-level security"]),
        dict(id="case-security-review",
             title="Platform Security &amp; Trust-Boundary Review",
             sub="Inventoried about 25 repositories and Helm releases, mapped trust boundaries and tenant isolation, and set an 8-item hardening roadmap.",
             badge="Architecture Governance", corp="Elocity", metric="~25 repos",
             problem="As services multiplied, the way each one verified identity and enforced tenant isolation had drifted apart.",
             role="Led the review: service inventory, ownership and trust-boundary mapping, and a prioritized roadmap with owners.",
             bullets=[("One token-verification model", "a single documented approach across the Istio edge and in-service checks."),
                      ("Tenant isolation coverage", "assessment of PostgreSQL row-level security against application-level filtering."),
                      ("Operational gaps closed", "OpenAPI specifications, service ownership and disaster-recovery runbooks added to the roadmap.")],
             outcomes=[("~25", "Repositories inventoried"), ("8", "Hardening items")]),
        dict(id="case-ev-interop",
             title="Device Protocol Engine: OCPP 1.6 / 2.0.1 &amp; OCPI Roaming",
             sub="Stateful WebSocket protocol layer that isolates core charging logic from charger vendor and firmware differences.",
             badge="IoT &amp; Protocols", corp="Elocity", metric="OCPP · OCPI",
             problem="Chargers from many manufacturers deviate from the specification, drop connections mid-session and reconnect with stale state.",
             role="Designed the adapter boundaries and worked through integration testing on physical chargers and an OCPP simulator.",
             bullets=[("Fault-tolerant session state machine", "reconciliation on reconnect keeps session and billing state correct."),
                      ("Version translation", "one internal model across OCPP 1.6J and 2.0.1, including smart-charging profiles."),
                      ("OCPI roaming", "tokens, sessions and CDRs exchanged with partner e-mobility service providers.")],
             stack=["OCPP 1.6J", "OCPP 2.0.1", "OCPI", "WebSockets", "Smart charging"]),
    ],
    "caps_h2": "Expertise &amp; Stack",
    "caps_desc": "Used in production, not just studied.",
    "caps": [
        ("◎", "AI &amp; LLM Systems",
         ["LLM Assistants", "MCP Servers", "LLM Tool Calling", "RAG", "Evaluation Harness", "AI Agents", "Prompt Caching", "SSE Streaming", "Conversational Analytics", "Output Verification", "AI-Assisted Development (Claude, Cursor)"],
         5, dict(full=True)),
        ("▣", "Backend &amp; Distributed Systems",
         ["TypeScript &amp; Node.js", "NestJS Microservices", "Event-Driven Architecture", "Python", "Java", "REST APIs", "Concurrency Control", "Idempotency"], 3),
        ("◈", "Data &amp; Streaming",
         ["PostgreSQL", "Apache Kafka", "Redis Sentinel", "Elasticsearch / OpenSearch", "TypeORM", "Row-Level Security", "AWS SNS"], 3),
        ("☸", "Cloud &amp; DevOps",
         ["AWS (EKS, S3, Route 53, CloudFront)", "Kubernetes &amp; Helm", "Argo CD GitOps", "Istio", "Nginx Ingress", "Cloudflare WAF / CDN", "Docker", "GitLab CI/CD", "Sentry"], 3),
        ("⌁", "EV &amp; Energy Domain",
         ["OCPP 1.6J &amp; 2.0.1", "OCPI Roaming", "CPMS", "Load Management &amp; Demand Response", "Smart Charging", "Tariff Engines", "Payments &amp; Billing", "Fleet Management"], 3),
        ("✦", "Leadership",
         ["Led 10+ Direct Reports", "Architecture Governance", "Hiring &amp; Performance Reviews", "Code Review &amp; Reliability Standards", "Requirements to Technical Specs", "Incident Response &amp; RCA", "Agile / Scrum"],
         3, dict(full=True)),
    ],
    "career_desc": "SAP Labs enterprise systems, then founding-engineer ownership of a multi-tenant EV charging platform.",
    "career": [
        ("2023 — Now", "Staff Software Engineer &amp; Technical Product Manager", "Elocity · Bangalore", "AI · ARCHITECTURE", "mint",
         "Platform architecture and technical product direction at a smart electric vehicle charging technology company. Shipped Ops Copilot (LLM, MCP, RAG), took EVLM from scratch to production in about three months, led the payments and identity redesign (5&times; concurrent sessions), and managed 10+ direct reports.", True),
        ("2022 — 2023", "Senior Software Engineer", "Elocity · Bangalore", "DISTRIBUTED SYSTEMS", "coral",
         "Founding engineer on the platform team. Built CPMS, AMS identity, payments, billing and tariffs from scratch in NestJS, PostgreSQL, Elasticsearch and Kafka; scaled EKS to 500K+ daily transactions at 99.9% availability; GitOps with Helm and Argo CD."),
        CAREER_SAP,
        CAREER_EDU,
    ],
    "builds_desc": "Designed, built and run solo, for real users.",
    "builds": BUILDS_ENG,
    "about": ("Backend, platform &amp; AI engineer · Product-minded",
              ["At <strong>SAP Labs</strong> I learned correctness under concurrency, building for banks and insurers.",
               "At <strong>Elocity</strong> I helped build a multi-tenant EV charging platform from scratch, ran product for it, and now build AI on top of it. Running product taught me to question what needs building, and then build it to stay up."],
              "portfolio", "Product view of this work",
              [("Now", "LLM assistants with MCP, RAG and evals on a live platform"),
               ("Scale", "500K+ daily transactions at 99.9% availability"),
               ("Speed", "Greenfield product to production in about three months"),
               ("Team", "10+ direct reports")]),
}


# ─────────────────────────── product view (/portfolio) ───────────────────────────

PORTFOLIO = {
    "work_pill": "SELECTED WORK",
    "work_h2": "Products I Led from Idea to Production",
    "work_desc": "One line each. Open a card for the problem, my decisions and the outcome.",
    "cases": [
        dict(id="case-ops-copilot",
             title="Ops Copilot: AI Assistant for Operator Analytics &amp; Diagnostics",
             sub="Operators ask in plain language and get answers grounded in their own data and the team's runbooks. Built on LLMs, MCP and RAG, with every release gated by evals.",
             badge="AI Product · 0 → 1", corp="Elocity CPMS", metric="LLM · MCP · RAG",
             problem="Operators and internal teams spent too long pulling analytics and diagnosing charger issues across a multi-tenant platform. They needed answers, not more dashboards.",
             role="Drove AI product strategy across intelligent assistants, conversational analytics and natural-language insights, then owned Ops Copilot's scope, trust requirements, architecture and release bar.",
             bullets_label="PRODUCT DECISIONS THAT BUILT TRUST",
             bullets=[("Tenant isolation first", "every answer runs under the caller's own identity, so no tenant sees another's data."),
                      ("Grounded, not guessed", "diagnostics come from the team's runbooks through retrieval (RAG)."),
                      ("Verified numbers", "figures are checked against source data before they reach the operator."),
                      ("Evals as a release gate", "no prompt, tool or model change ships without passing."),
                      ("Built on the platform", "a stateless MCP server reuses existing services instead of a parallel stack.")],
             flow=OPS_FLOW, flow_label="REQUEST PATH",
             outcomes=[("2", "Use cases: analytics &amp; diagnostics"), ("Gated", "Evals before every release")]),
        dict(id="case-evlm",
             title="EVLM: Utility Load-Management Product, Concept to Production in ~3 Months",
             sub="Greenfield demand-response product that lets utilities see transformer load against EV demand and curtail charging before limits are hit.",
             badge="0 → 1 Product", corp="Utilities", metric="~3 months",
             problem="EV adoption puts concentrated load on neighbourhood transformers. Utilities need visibility of that load and a way to coordinate charging before assets reach their limits.",
             role="Led product strategy and architecture: scope, utility personas, PRDs, and the call to reuse mature CPMS services instead of rebuilding them.",
             bullets_label="PRODUCT DECISIONS",
             bullets=[("Reuse over rebuild", "shared identity and charging services cut time to market and duplicated engineering."),
                      ("Contract-first PRDs", "curtailment logic, failure states and acceptance criteria defined before sprints."),
                      ("Works across charger brands", "control through standard OCPP charging profiles."),
                      ("Simulate before going live", "synthetic load and mock charger exchanges before touching real hardware."),
                      ("AI-assisted delivery", "Claude and Cursor for PRD drafting, scaffolding, tests and simulation.")],
             flow=EVLM_FLOW, flow_label="CONTROL LOOP",
             outcomes=[("~3 Mo", "Concept to production"), ("Live", "Production deployment")]),
        dict(id="case-platform-scale",
             title="Multi-Tenant EV Charging SaaS at 500K+ Daily Transactions",
             sub="Owned the end-to-end lifecycle of a B2B charging platform for operators, utilities and fleets, running at 99.9% uptime.",
             badge="Platform Product", corp="Elocity", metric="500K+ txns/day",
             problem="Fast-growing operator accounts and bursty charging peaks strained a platform where requests were tightly coupled.",
             role="Product owner and architect: PRDs and system specs, roadmap prioritization with B2B customers and utilities, and the event-driven architecture behind it.",
             bullets_label="WHAT I DROVE",
             bullets=[("Event-driven core", "Kafka-backed microservices absorb peaks without slowing users."),
                      ("Performance", "Redis caching and PostgreSQL tuning on the busiest paths."),
                      ("Elastic infrastructure", "horizontal scaling on AWS EKS as traffic grows."),
                      ("Faster incident resolution", "revamped monitoring, alerting and incident response with QA, DevOps and customer success.")],
             outcomes=[("500K+", "Daily transactions"), ("99.9%", "Uptime")]),
        dict(id="case-platform-modules",
             title="Payments, Billing, Identity &amp; Protocols: 5&times; Concurrent Sessions",
             sub="Shipped the platform's mission-critical modules and led the payments and user-management redesign that enabled 5&times; more concurrent sessions.",
             badge="Core Modules", corp="Elocity", metric="5&times; sessions",
             problem="EV charging pricing is multi-dimensional, revenue is split between operators and site hosts, and every charger brand speaks the protocol slightly differently.",
             role="Owned requirements and architecture for the modules below and led the payments and user-management redesign.",
             bullets_label="MODULES SHIPPED",
             bullets=[("Payments &amp; billing", "payment state machines, subscription billing and revenue-share reporting."),
                      ("Tariffs", "kWh, time-of-use, idle and load-based pricing."),
                      ("Identity (AMS)", "federated identity, RBAC and tenancy shared by every product."),
                      ("Fleet management", "accounts and controls for commercial fleets."),
                      ("Interoperability", "OCPP 1.6 / 2.0.1 charger control and OCPI roaming.")],
             outcomes=[("5&times;", "Concurrent sessions"), ("1", "Identity service for all products")]),
        dict(id="case-product-lifecycle",
             title="Product &amp; Team Leadership",
             sub="Managed 10+ engineers as direct reports and ran delivery on PRDs, OKRs, SQL analytics and A/B experiments.",
             badge="Leadership", corp="Elocity", metric="10+ reports",
             problem="A growing customer base asked for divergent features while one platform team had to keep shipping reliably.",
             role="Dual Technical Product Manager and Staff Engineer: owned the roadmap and the team delivering it.",
             bullets_label="HOW I RAN IT",
             bullets=[("People", "hiring, interviews, performance reviews, 1:1s and career growth."),
                      ("Delivery", "Agile / Scrum in Jira: sprint planning, backlog prioritization, release coordination."),
                      ("Metrics", "OKRs and KPIs for adoption, activation and retention."),
                      ("Evidence", "SQL product analytics and A/B experiments behind roadmap calls."),
                      ("Standards", "architecture governance and peer-review and reliability standards across squads.")],
             outcomes=[("10+", "Direct reports")]),
    ],
    "caps_h2": "Expertise",
    "caps_desc": "Product management backed by hands-on engineering.",
    "caps": [
        ("◎", "AI Products",
         ["AI Product Strategy", "LLM Assistants", "Conversational Analytics", "Natural-Language Insights", "MCP &amp; Tool Calling", "RAG", "Eval-Gated Releases", "AI Agents", "AI-Assisted Development (Claude, Cursor)"],
         4, dict(full=True)),
        ("◈", "Product Management",
         ["Roadmaps", "PRDs &amp; System Specs", "Prioritization", "OKRs &amp; KPIs", "User Stories &amp; Acceptance Criteria", "Stakeholder Alignment", "B2B SaaS"], 3),
        ("▤", "Delivery &amp; Analytics",
         ["Agile / Scrum", "Jira", "SQL Product Analytics", "A/B Testing", "Sprint Planning", "Release Coordination"], 3),
        ("▣", "Engineering Depth",
         ["Distributed Systems", "Kafka", "NestJS &amp; TypeScript", "PostgreSQL &amp; Redis", "AWS EKS &amp; Kubernetes", "System Design Trade-offs"], 3),
        ("⌁", "EV &amp; Energy",
         ["CPMS", "Load Management &amp; Demand Response", "OCPP 1.6 / 2.0.1", "OCPI Roaming", "Smart Charging", "Tariffs &amp; Billing", "Fleet Management"], 3),
        ("✦", "Leadership",
         ["Led 10+ Direct Reports", "Hiring &amp; Performance Reviews", "Cross-Functional Delivery", "Enterprise B2B &amp; Utility Customers", "Architecture Governance"],
         2, dict(full=True)),
    ],
    "career_desc": "From enterprise engineering at SAP Labs to owning product and architecture for a multi-tenant EV charging platform.",
    "career": [
        ("2023 — Now", "Technical Product Manager &amp; Staff Software Engineer", "Elocity · Bangalore", "AI · PRODUCT", "mint",
         "Product lifecycle for a multi-tenant B2B EV charging SaaS at a smart electric vehicle charging technology company. Drove AI product strategy and shipped Ops Copilot; took EVLM from concept to production in about three months; led the payments and identity redesign (5&times; concurrent sessions); managed 10+ direct reports.", True),
        ("2022 — 2023", "Senior Software Engineer", "Elocity · Bangalore", "DISTRIBUTED SYSTEMS", "coral",
         "Founding engineer on the platform team: built CPMS, identity, payments, billing and tariffs from scratch, and scaled the platform to 500K+ daily transactions at 99.9% availability."),
        CAREER_SAP,
        CAREER_EDU,
    ],
    "builds_desc": "Products I scoped, built and shipped on my own for real users.",
    "builds": BUILDS_PM,
    "about": ("AI &amp; platform product leader · Engineer by training",
              ["I started in enterprise systems at <strong>SAP Labs</strong>, building for banks and insurers.",
               "At <strong>Elocity</strong> I helped build a multi-tenant EV charging platform as a founding engineer, then moved into product: roadmaps, PRDs and AI products, with enough engineering depth to make the trade-offs myself."],
              "website", "Engineering view of this work",
              [("Now", "AI product strategy and LLM assistants on a live platform"),
               ("Scale", "500K+ daily transactions at 99.9% uptime"),
               ("Speed", "Greenfield product to production in about three months"),
               ("Team", "10+ direct reports")]),
}


# ─────────────────────────── page assembly ───────────────────────────

NAV = """        <ul class="nav-links" id="nav-menu" role="list">
          <li><a href="#projects" class="nav-link">Work</a></li>
          <li><a href="#capabilities" class="nav-link">Expertise</a></li>
          <li><a href="#career" class="nav-link">Career</a></li>
          <li><a href="#builds" class="nav-link">Builds</a></li>
          <li><a href="#about" class="nav-link">About</a></li>
        </ul>"""

FOOTER_LINKS = """        <div class="footer-quick-links">
          <a href="#projects">Work</a>
          <a href="#capabilities">Expertise</a>
          <a href="#career">Career</a>
          <a href="#builds">Side Projects</a>
          <a href="#about">About</a>
          <a href="#contact">Contact</a>
        </div>"""

EXTRA_CSS = """    .outcome-stat-row + .case-stack-label { margin-top: 1.25rem; }
    .case-box--metric .cap-pill-list li { font-size: 0.78rem; }
    .cross-view-link { font-weight: 700; text-decoration: none; border-bottom: 1.5px solid currentColor; }
    .footer-credit a { color: inherit; }
"""


def sub1(s, pattern, repl, flags=re.S):
    new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=flags)
    assert n == 1, pattern[:70]
    return new


def stat_strip(stats):
    boxes = "\n".join(f"""          <div class="stat-box">
            <span class="stat-box__val">{v}</span>
            <span class="stat-box__lbl">{l}</span>
            <span class="stat-box__sub">{s}</span>
          </div>""" for v, l, s in stats)
    return f"""<div class="hero-metric-strip" aria-label="Key outcomes">
{boxes}
        </div>"""


def assemble(path, page, meta, hero, credit):
    s = path.read_text()
    start = s.index("</section>", s.index('id="hero"')) + len("</section>\n\n")
    end = s.rindex("<!-- ═══════════════", 0, s.index('id="contact"'))
    s = s[:start] + middle(page) + "    " + s[end:]

    s = sub1(s, r'        <ul class="nav-links" id="nav-menu" role="list">.*?</ul>', NAV)
    s = sub1(s, r'        <div class="footer-quick-links">.*?</div>', FOOTER_LINKS)
    s = sub1(s, r'<span class="footer-credit">.*?</span>', f'<span class="footer-credit">{credit}</span>')
    s = re.sub(r'(id="contact">.*?<span class="section-index-badge">)\d+(</span>)', r'\g<1>06\2', s, count=1, flags=re.S)
    if ".case-stack-label" not in s:
        s = s.replace("</style>\n</head>", EXTRA_CSS + "  </style>\n</head>", 1)
        assert ".case-stack-label" in s

    for pat, repl in meta + hero:
        s = sub1(s, pat, repl)
    path.write_text(s)
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)[\s\S]*?</\1>", "", s[s.index("<body"):]))
    print(f"{path.name}: {len(text.split())} words")



def pill_edits(s_edits):
    out = []
    for cls_pat, full, mob, tip in s_edits:
        pat = (r'<div class="geo-pill ' + cls_pat + r'[^"]*">\s*<span class="geo-pill__(?:dot|pulse)"></span>\s*'
               r'<span class="geo-pill__label">\s*<span class="geo-text-full">.*?</span>\s*<span class="geo-text-mob">.*?</span>\s*</span>\s*'
               r'<span class="geo-pill__tooltip">.*?</span>')
        dot = "pulse" if "bengaluru" in cls_pat else "dot"
        repl = (f'<div class="geo-pill {cls_pat}">\n              <span class="geo-pill__{dot}"></span>\n'
                f'              <span class="geo-pill__label"><span class="geo-text-full">{full}</span><span class="geo-text-mob">{mob}</span></span>\n'
                f'              <span class="geo-pill__tooltip">{tip}</span>')
        out.append((pat, repl))
    return out


if __name__ == "__main__":
    assemble(
        ROOT / "website.html", WEBSITE,
        meta=[
            (r"<title>.*?</title>", "<title>Deepak Bharadwaj — Staff Software Engineer · AI Systems, Distributed Platforms &amp; EV Charging</title>"),
            (r'<meta name="description" content="[^"]*">', '<meta name="description" content="Deepak Bharadwaj: staff software engineer and technical product manager. Production LLM assistants (MCP, RAG, evals), event-driven platforms at 500K+ daily transactions and 99.9% availability, EV charging and enterprise banking systems.">'),
            (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Deepak Bharadwaj — Staff Software Engineer · AI Systems &amp; Distributed Platforms">'),
            (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="Production LLM assistants on MCP and RAG, event-driven platforms at 500K+ daily transactions, multi-tenant identity and payments.">'),
            (r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="Deepak Bharadwaj — Systems × AI">'),
            (r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="Staff software engineer building production AI and high-throughput distributed systems.">'),
            (r'<span class="nav-brand__sub">SYSTEMS &times; PLATFORM</span>', '<span class="nav-brand__sub">SYSTEMS &times; AI</span>'),
        ],
        hero=[
            (r'<div class="hero-profile-role-line">.*?</div>', '<div class="hero-profile-role-line">\n              Staff Software Engineer &middot; Technical Product Manager\n            </div>'),
            (r'<span class="hero-title-main">.*?</span>', '<span class="hero-title-main">AI and distributed systems that</span>'),
            (r'<p class="hero-subtitle">.*?</p>', '<p class="hero-subtitle">\n          Nine years shipping <strong class="text-accent">production LLM assistants</strong> (MCP, RAG, evals), <strong class="text-accent">event-driven platforms</strong> at 500K+ daily transactions, and <strong class="text-accent">EV charging &amp; banking</strong> systems as founding engineer, architect and product owner.\n        </p>'),
            (r'<div class="hero-metric-strip".*?</div>\s*</div>\s*</div>\s*(?=</section>)',
             stat_strip([("500K+", "Daily Transactions", "Event-driven EV charging platform"),
                         ("99.9%", "Availability", "Multi-tenant services on AWS EKS"),
                         ("5&times;", "Concurrent Sessions", "Payments &amp; identity redesign"),
                         ("10+", "Direct Reports", "Hiring, reviews &amp; delivery")]) + "\n\n      </div>\n    "),
        ] + pill_edits([
            ("geo-pill--aiml geo-pill--teal", "LLM · MCP · RAG", "AI", "Ops Copilot: tenant-isolated tool calls, eval-gated releases"),
        ]),
        credit='Engineering view · <a href="portfolio">Product view ↗</a>',
    )
    assemble(
        ROOT / "portfolio.html", PORTFOLIO,
        meta=[
            (r"<title>.*?</title>", "<title>Deepak Bharadwaj — Technical Product Manager · AI Products, Platforms &amp; EV Charging</title>"),
            (r'<meta name="description" content="[^"]*">', '<meta name="description" content="Deepak Bharadwaj: technical product manager and staff engineer. AI products on LLMs, MCP and RAG; a multi-tenant EV charging SaaS at 500K+ daily transactions and 99.9% uptime; a utility product taken from concept to production in three months.">'),
            (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Deepak Bharadwaj — Technical Product Manager · AI &amp; Platform Products">'),
            (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="AI products on LLMs, MCP and RAG; multi-tenant EV charging SaaS at 500K+ daily transactions; enterprise banking software at SAP Labs.">'),
            (r'<meta name="twitter:title" content="[^"]*">', '<meta name="twitter:title" content="Deepak Bharadwaj — Product × AI × Systems">'),
            (r'<meta name="twitter:description" content="[^"]*">', '<meta name="twitter:description" content="Technical product manager building AI and platform products with hands-on engineering depth.">'),
        ],
        hero=[
            (r'<div class="hero-profile-role-line">.*?</div>', '<div class="hero-profile-role-line">\n              Technical Product Manager &middot; Staff Software Engineer\n            </div>'),
            (r'<p class="hero-subtitle">.*?</p>', '<p class="hero-subtitle">\n          Nine years from engineer to product leader: <strong class="text-accent">AI products</strong> on LLMs, MCP and RAG, a <strong class="text-accent">multi-tenant EV charging SaaS</strong> at 500K+ daily transactions, and <strong class="text-accent">enterprise banking</strong> software at SAP Labs.\n        </p>'),
            (r'<div class="hero-metric-strip".*?</div>\s*</div>\s*</div>\s*(?=</section>)',
             stat_strip([("500K+", "Daily Transactions", "Multi-tenant B2B SaaS"),
                         ("99.9%", "Uptime", "Mission-critical EV charging"),
                         ("~3 Mo", "Concept to Production", "EVLM greenfield utility product"),
                         ("5&times;", "Concurrent Sessions", "Payments &amp; identity redesign")]) + "\n\n      </div>\n    "),
            (r'<span class="geo-text-full">SLA UPTIME</span>\s*<span class="geo-text-mob">SLA</span>',
             '<span class="geo-text-full">UPTIME</span>\n                <span class="geo-text-mob">UPTIME</span>'),
        ] + pill_edits([
            ("geo-pill--aiml geo-pill--teal", "LLM · MCP · RAG", "AI", "Ops Copilot: natural-language analytics &amp; diagnostics"),
            ("geo-pill--tariffs geo-pill--blue", "TARIFFS &amp; BILLING", "BILLING", "Multi-dimensional pricing &amp; revenue-share"),
            ("geo-pill--redis geo-pill--yellow", "REDIS SENTINEL", "REDIS", "HA caching for hot read paths"),
            ("geo-pill--postgres geo-pill--blue", "POSTGRESQL TUNING", "POSTGRES", "Indexing &amp; query-plan tuning"),
            ("geo-pill--k8s geo-pill--teal", "KUBERNETES EKS", "K8s", "Horizontal autoscaling on AWS EKS"),
            ("geo-pill--bengaluru geo-pill--coral geo-pill--primary", "BANGALORE", "BANGALORE", "IST (UTC +5:30) · Remote-friendly"),
            ("geo-pill--sap geo-pill--navy", "SAP MULTI-BANK", "SAP MBC", "Connector support across 115+ banks · Catalyst Award"),
            ("geo-pill--prds geo-pill--coral", "PRDs &amp; OKRs", "PRDs", "Specs that bridge business goals and engineering"),
        ]),
        credit='Product view · <a href="website">Engineering view ↗</a>',
    )
