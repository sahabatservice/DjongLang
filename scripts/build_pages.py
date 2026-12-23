"""Static bilingual GitHub Pages builder + browser playground for DjongLang."""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist-site"
SITE_BASE = "https://sahabatservice.github.io/DjongLang"
REPO_URL = "https://github.com/sahabatservice/DjongLang"

ECOSYSTEM = [
    ("DjongJS", "https://sahabatservice.github.io/DjongJS/", "Node.js 22+ & Signals"),
    ("DjongPY", "https://sahabatservice.github.io/DjongPY/", "Python 3.11+ & ASGI 3.0"),
    ("DjongPHP", "https://sahabatservice.github.io/DjongPHP/", "PHP 8.1+ & 0 Composer"),
    ("DjongNET", "https://sahabatservice.github.io/DjongNET/", ".NET 9 & 0 NuGet"),
    ("DjongGO", "https://sahabatservice.github.io/DjongGO/", "Go & Single Binary"),
    ("DjongRS", "https://sahabatservice.github.io/DjongRS/", "Rust & Pure std"),
    ("DjongLang", "https://sahabatservice.github.io/DjongLang/", ".djong Language & Transpiler"),
]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def extract_description(md: str, fallback: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    in_fence = False
    parts: list[str] = []
    for raw in lines:
        t = raw.strip()
        if t.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not t:
            if parts:
                break
            continue
        if re.match(r"^(#{1,6}\s|>|[-*]\s|\d+\.\s|\||---|\*\*\*|___|\*\*Languages:|\*\*Bahasa:)", t):
            if parts:
                break
            continue
        parts.append(t)
    plain = " ".join(parts)
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
    plain = re.sub(r"`([^`]+)`", r"\1", plain)
    plain = re.sub(r"\*\*([^*]+)\*\*", r"\1", plain)
    plain = re.sub(r"\*([^*]+)\*", r"\1", plain)
    plain = re.sub(r"\s+", " ", plain).strip()
    text = plain or fallback
    return f"{text[:157].rstrip()}..." if len(text) > 160 else text


def build_seo_head(*, title: str, description: str, lang: str, page_path: str, en_path: str, id_path: str) -> str:
    canonical_url = f"{SITE_BASE}/{page_path}"
    en_url = f"{SITE_BASE}/{en_path}"
    id_url = f"{SITE_BASE}/{id_path}"
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": "DjongLang",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Cross-platform",
                "url": f"{SITE_BASE}/",
                "codeRepository": REPO_URL,
                "license": "https://opensource.org/licenses/MIT",
                "programmingLanguage": "DjongLang (.djong)",
                "description": "Zero-dependency .djong programming language and multi-target transpiler with immutable-by-default bindings, Result/Option error handling, and browser playground.",
            },
            {
                "@type": "TechArticle",
                "headline": title,
                "description": description,
                "url": canonical_url,
                "inLanguage": lang,
                "isPartOf": {
                    "@type": "WebSite",
                    "name": "DjongLang Documentation",
                    "url": f"{SITE_BASE}/",
                },
                "about": {
                    "@type": "SoftwareApplication",
                    "name": "DjongLang",
                },
            },
        ],
    }
    json_ld_script = json.dumps(json_ld, ensure_ascii=False).replace("<", "\\u003c")
    return "\n".join([
        f'  <meta name="description" content="{esc(description)}" />',
        f'  <link rel="canonical" href="{esc(canonical_url)}" />',
        f'  <link rel="alternate" hreflang="en" href="{esc(en_url)}" />',
        f'  <link rel="alternate" hreflang="id" href="{esc(id_url)}" />',
        f'  <link rel="alternate" hreflang="x-default" href="{esc(en_url)}" />',
        '  <meta property="og:type" content="article" />',
        f'  <meta property="og:title" content="{esc(title)}" />',
        f'  <meta property="og:description" content="{esc(description)}" />',
        f'  <meta property="og:url" content="{esc(canonical_url)}" />',
        '  <meta property="og:site_name" content="DjongLang" />',
        '  <meta name="twitter:card" content="summary" />',
        f'  <meta name="twitter:title" content="{esc(title)}" />',
        f'  <meta name="twitter:description" content="{esc(description)}" />',
        f'  <script type="application/ld+json">{json_ld_script}</script>',
    ])


def render_inline(s: str) -> str:
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{re.sub(r"\.md$", ".html", m.group(2))}">{m.group(1)}</a>', s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)


def render_md(md: str) -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        t = lines[i].strip()
        if not t:
            i += 1
            continue
        if t.startswith("```"):
            lang = t[3:].strip() or "text"
            buf: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            out.append(f'<pre data-lang="{esc(lang)}"><code>{esc(chr(10).join(buf))}</code></pre>')
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", t):
            out.append("<hr />")
            i += 1
            continue
        hm = re.match(r"^(#{1,4})\s+(.+)$", t)
        if hm:
            lvl = len(hm.group(1))
            out.append(f"<h{lvl}>{render_inline(esc(hm.group(2)))}</h{lvl}>")
            i += 1
            continue
        if "|" in t and i + 1 < len(lines) and "---" in lines[i + 1]:
            headers = [c.strip() for c in t.strip("| ").split("|")]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("| ").split("|")])
                i += 1
            th = "".join(f"<th>{render_inline(esc(h))}</th>" for h in headers)
            tb = "".join("<tr>" + "".join(f"<td>{render_inline(esc(c))}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue
        out.append(f"<p>{render_inline(esc(t))}</p>")
        i += 1
    return "\n".join(out)


def render_eco_pills(lang: str) -> str:
    suffix = "id/" if lang == "id" else ""
    pills = []
    for name, url, _ in ECOSYSTEM:
        if name == "DjongLang":
            pills.append(f'<span class="eco-pill active" aria-current="page">{name}</span>')
        else:
            pills.append(f'<a class="eco-pill" href="{url}{suffix}">{name}</a>')
    return "".join(pills)


def render_eco_grid(lang: str) -> str:
    suffix = "id/" if lang == "id" else ""
    heading = "Ekosistem Djong — Bahasa Lain" if lang == "id" else "Djong Ecosystem — Other Languages"
    cards = "".join(
        f'<a class="eco-card" href="{url}{suffix}"><strong>{name}</strong><span>{sub}</span></a>'
        for name, url, sub in ECOSYSTEM
        if name != "DjongLang"
    )
    return f'<section class="eco-section"><h2>{heading}</h2><div class="eco-grid">{cards}</div></section>'


def render_playground() -> str:
    seo_head = build_seo_head(
        title="DjongLang Playground (.djong)",
        description="Interactive browser playground for running and transpiling .djong code with zero dependencies.",
        lang="en",
        page_path="playground.html",
        en_path="playground.html",
        id_path="id/getting-started.html",
    )
    return (
        """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" type="image/svg+xml" href="./assets/favicon.svg" />
  <title>DjongLang Playground (.djong)</title>
"""
        + seo_head
        + """
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; padding: 24px; max-width: 980px; margin: auto; }
    header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; border-bottom: 1px solid #1e293b; padding-bottom: 14px; }
    header a { color: #34d399; text-decoration: none; font-size: 14px; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    textarea, pre { width: 100%; min-height: 280px; background: #0f172a; color: #e2e8f0; border: 1px solid #1e293b; border-radius: 10px; padding: 14px; font-family: ui-monospace, monospace; font-size: 13.5px; line-height: 1.5; }
    button { background: #059669; color: #fff; border: none; border-radius: 8px; padding: 9px 18px; font-weight: 600; cursor: pointer; margin-top: 12px; }
    button:hover { background: #047857; }
    @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header>
    <strong>DjongLang (.djong) Browser Playground</strong>
    <a href="./index.html">Documentation</a>
  </header>
  <div class="grid">
    <div>
      <textarea id="code">fn greet(name: str) -> str {
  return "Halo, " + name + "!"
}

fn main() {
  let vessel = "Djong Nusantara"
  let mut knots = 12
  knots = knots + 4
  print(greet(vessel))
  print("Speed: " + str(knots) + " knots")
  print("Result:", unwrap_or(Ok(42), 0))
}</textarea>
      <button onclick="runCode()">Run .djong</button>
    </div>
    <pre id="out">Click "Run .djong" to execute...</pre>
  </div>
  <script>
    function runCode() {
      const src = document.getElementById('code').value;
      const logs = [];
      const print = (...a) => logs.push(a.map((v) => typeof v === 'object' ? JSON.stringify(v) : String(v)).join(' '));
      const str = (v) => String(v);
      const len = (v) => v.length;
      const Ok = (value) => ({ ok: true, value });
      const Err = (value) => ({ ok: false, value });
      const Some = (value) => ({ some: true, value });
      const None = { some: false, value: null };
      const is_ok = (r) => Boolean(r && r.ok === true);
      const is_err = (r) => Boolean(r && r.ok === false);
      const unwrap_or = (b, fb) => (b && (b.ok || b.some) ? b.value : fb);
      const range = (a, b) => Array.from({ length: b === undefined ? a : b - a }, (_, i) => (b === undefined ? i : a + i));
      try {
        // Browser-side .djong -> JS transpiler (protect `let mut` before converting immutable `let` to `const`)
        let js = src
          .replace(/\\blet\\s+mut\\s+([a-zA-Z_]\\w*)\\s*:\\s*[a-zA-Z_]\\w*/g, '__DJONG_MUT__ $1')
          .replace(/\\blet\\s+mut\\b/g, '__DJONG_MUT__')
          .replace(/\\blet\\s+([a-zA-Z_]\\w*)\\s*:\\s*[a-zA-Z_]\\w*/g, 'const $1')
          .replace(/\\blet\\b/g, 'const')
          .replace(/__DJONG_MUT__/g, 'let')
          .replace(/\\bfn\\s+([a-zA-Z_]\\w*)\\s*\\(([^)]*)\\)\\s*(?:->\\s*[a-zA-Z_]\\w*)?/g, (_, name, params) => {
            const clean = params.split(',').map((p) => p.split(':')[0].trim()).filter(Boolean).join(', ');
            return 'function ' + name + '(' + clean + ')';
          })
          .replace(/\\bfor\\s+([a-zA-Z_]\\w*)\\s+in\\s+([^\\{]+)\\{/g, 'for (const $1 of $2) {')
          .replace(/\\bif\\s+([^\\(\\{][^\\{]*)\\{/g, 'if ($1) {')
          .replace(/\\bwhile\\s+([^\\(\\{][^\\{]*)\\{/g, 'while ($1) {');
        if (/function\\s+main\\s*\\(/.test(js)) {
          js += '\\nmain();';
        }
        new Function('print', 'str', 'len', 'Ok', 'Err', 'Some', 'None', 'is_ok', 'is_err', 'unwrap_or', 'range', js)(
          print, str, len, Ok, Err, Some, None, is_ok, is_err, unwrap_or, range
        );
        document.getElementById('out').textContent = logs.join('\\n') || '(no output)';
      } catch (err) {
        document.getElementById('out').textContent = 'Error: ' + err.message;
      }
    }
  </script>
</body>
</html>"""
    )


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "id").mkdir(parents=True)
    (OUT / "assets").mkdir(parents=True)
    shutil.copy2(ROOT / "assets" / "djonglang-logo.svg", OUT / "assets" / "djonglang-logo.svg")
    shutil.copy2(ROOT / "assets" / "favicon.svg", OUT / "assets" / "favicon.svg")

    for lang, src, dst, prefix in [
        ("en", ROOT / "docs" / "getting-started.md", OUT / "getting-started.html", "./"),
        ("id", ROOT / "docs" / "id" / "getting-started.md", OUT / "id" / "getting-started.html", "../"),
    ]:
        raw_md = src.read_text(encoding="utf-8")
        body = render_md(raw_md)
        title = "Memulai DjongLang" if lang == "id" else "Getting Started — DjongLang"
        fallback_desc = (
            "Panduan memulai DjongLang (.djong), bahasa pemrograman dan transpiler tanpa dependensi."
            if lang == "id"
            else "Getting started with DjongLang (.djong), a zero-dependency programming language and transpiler."
        )
        description = extract_description(raw_md, fallback_desc)
        seo_head = build_seo_head(
            title=title,
            description=description,
            lang=lang,
            page_path="id/getting-started.html" if lang == "id" else "getting-started.html",
            en_path="getting-started.html",
            id_path="id/getting-started.html",
        )
        eco_label = "Ekosistem Djong" if lang == "id" else "Djong Ecosystem"
        page = f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg" />
  <title>{esc(title)}</title>
{seo_head}
  <style>
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, sans-serif; background: #0b1120; color: #e2e8f0; display: grid; grid-template-columns: 270px minmax(0, 1fr); min-height: 100vh; line-height: 1.65; }}
    aside {{ background: #0f172a; border-right: 1px solid #1e293b; padding: 20px; }}
    aside img {{ width: 220px; max-width: 100%; display: block; margin-bottom: 18px; }}
    .eco-title {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; margin: 16px 0 8px; font-weight: 700; }}
    .eco-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .eco-pill {{ padding: 4px 10px; border-radius: 999px; font-size: 12px; text-decoration: none; color: #94a3b8; border: 1px solid #1e293b; }}
    .eco-pill.active {{ color: #34d399; border-color: rgba(52,211,153,0.5); background: rgba(52,211,153,0.12); font-weight: 600; }}
    main {{ padding: 28px 44px; max-width: 920px; }}
    .topbar {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 14px; margin-bottom: 24px; border-bottom: 1px solid #1e293b; }}
    .topbar a {{ color: #34d399; text-decoration: none; margin-left: 14px; font-size: 14px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 14px; }}
    th, td {{ padding: 10px 12px; border: 1px solid #1e293b; text-align: left; }}
    th {{ background: #131f33; }}
    pre {{ background: #0f172a; border: 1px solid #1e293b; border-radius: 10px; padding: 14px 16px; overflow-x: auto; font-size: 13.5px; line-height: 1.55; margin: 12px 0 18px; }}
    code {{ background: #1e293b; color: #6ee7b7; padding: 2px 6px; border-radius: 4px; font-size: 13px; }}
    pre code {{ background: none; color: #e2e8f0; padding: 0; }}
    hr {{ border: none; border-top: 1px solid #1e293b; margin: 24px 0; }}
    .eco-section {{ margin-top: 40px; padding-top: 24px; border-top: 1px solid #1e293b; }}
    .eco-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }}
    .eco-card {{ display: flex; flex-direction: column; gap: 4px; padding: 12px; border: 1px solid #1e293b; border-radius: 10px; background: #0f172a; text-decoration: none; color: #e2e8f0; }}
    .eco-card span {{ font-size: 12px; color: #94a3b8; }}
    .eco-card:hover {{ border-color: #34d399; }}
    @media (max-width: 820px) {{ body {{ grid-template-columns: 1fr; }} main {{ padding: 20px; }} }}
  </style>
</head>
<body>
  <aside>
    <a href="{prefix}{"id/" if lang == "id" else ""}index.html"><img src="{prefix}assets/djonglang-logo.svg" alt="DjongLang" /></a>
    <div class="eco-title">{eco_label}</div>
    <div class="eco-pills">{render_eco_pills(lang)}</div>
  </aside>
  <main>
    <div class="topbar">
      <strong>DjongLang Documentation</strong>
      <div>
        <a href="{prefix}playground.html">Live Playground</a>
        <a href="{prefix}getting-started.html">English</a>
        <a href="{prefix}id/getting-started.html">Bahasa Indonesia</a>
      </div>
    </div>
    <article>{body}</article>
    {render_eco_grid(lang)}
  </main>
</body>
</html>"""
        dst.write_text(page, encoding="utf-8")

    shutil.copy2(OUT / "getting-started.html", OUT / "index.html")
    shutil.copy2(OUT / "id" / "getting-started.html", OUT / "id" / "index.html")
    (OUT / "playground.html").write_text(render_playground(), encoding="utf-8")

    # Emit GEO / SEO discovery artifacts: robots.txt, sitemap.xml, llms.txt
    robots_txt = "\n".join([
        "User-agent: *",
        "Allow: /",
        "",
        "User-agent: GPTBot",
        "Allow: /",
        "",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "",
        "User-agent: ClaudeBot",
        "Allow: /",
        "",
        "User-agent: PerplexityBot",
        "Allow: /",
        "",
        "User-agent: Google-Extended",
        "Allow: /",
        "",
        f"Sitemap: {SITE_BASE}/sitemap.xml",
        "",
    ])
    (OUT / "robots.txt").write_text(robots_txt, encoding="utf-8")

    sitemap_urls = [
        f"{SITE_BASE}/",
        f"{SITE_BASE}/id/",
        f"{SITE_BASE}/getting-started.html",
        f"{SITE_BASE}/id/getting-started.html",
        f"{SITE_BASE}/playground.html",
    ]
    sitemap_xml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        *(f"  <url><loc>{esc(u)}</loc></url>" for u in sitemap_urls),
        "</urlset>",
        "",
    ])
    (OUT / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    llms_txt = "\n".join([
        "# DjongLang",
        "",
        "> Zero-dependency .djong programming language and multi-target transpiler for the Djong ecosystem.",
        "",
        "- Dependencies: 0 third-party dependencies (pure standard library implementation)",
        f"- Website: {SITE_BASE}/",
        f"- Repository: {REPO_URL}",
        "- Ecosystem Hub: https://sahabatservice.github.io/",
        "",
        "## Core Capabilities",
        "",
        "- Readable `.djong` syntax with immutable-by-default `let` and explicit `let mut` bindings",
        "- Typed functions (`fn`) with explicit return types",
        "- Built-in `Result` (`Ok`/`Err`) and `Option` (`Some`/`None`) error handling",
        "- Zero-dependency transpiler and interactive browser playground",
        "",
        "## Documentation (English)",
        "",
        f"- [Getting Started]({SITE_BASE}/getting-started.html)",
        f"- [Browser Playground]({SITE_BASE}/playground.html)",
        "",
        "## Documentation (Bahasa Indonesia)",
        "",
        f"- [Memulai DjongLang]({SITE_BASE}/id/getting-started.html)",
        "",
        "## Djong Ecosystem",
        "",
        "- [Djong Ecosystem Hub](https://sahabatservice.github.io/)",
        *(f"- [{name}]({url}): {sub}" for name, url, sub in ECOSYSTEM),
        "",
    ])
    (OUT / "llms.txt").write_text(llms_txt, encoding="utf-8")

    print(f"[DjongLang] Static GitHub Pages site built in {OUT}")


if __name__ == "__main__":
    build()
