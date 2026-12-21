"""Static bilingual GitHub Pages builder + browser playground for DjongLang."""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist-site"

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
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" type="image/svg+xml" href="./assets/favicon.svg" />
  <title>DjongLang Playground (.djong)</title>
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
        body = render_md(src.read_text(encoding="utf-8"))
        title = "Memulai DjongLang" if lang == "id" else "Getting Started — DjongLang"
        eco_label = "Ekosistem Djong" if lang == "id" else "Djong Ecosystem"
        page = f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg" />
  <title>{esc(title)}</title>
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
    print(f"[DjongLang] Static GitHub Pages site built in {OUT}")


if __name__ == "__main__":
    build()
