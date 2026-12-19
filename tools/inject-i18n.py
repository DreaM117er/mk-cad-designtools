#!/usr/bin/env python3
"""i18n dictionary extraction / injection for mk-cad-designtools.

The shipped HTML files stay single-file and offline-capable: translations are
maintained as JSON under i18n/ and injected into the marked dictionary region
of the HTML before release. Traditional Chinese (zh) is the source language:
i18n/<tool>.zh.json is the reference string list and is NOT injected; en/ja
(and future languages) are injected as positional arrays [en, ja, ...].

Usage:
    python3 tools/inject-i18n.py extract [tool]   # HTML -> i18n/*.json
    python3 tools/inject-i18n.py inject  [tool]   # i18n/*.json -> HTML
    python3 tools/inject-i18n.py --check [tool]   # verify, write nothing

Tools: ec10e, index, trackball (default: ec10e). Exit code is non-zero on any parity, placeholder,
duplicate-key, </script> or drift problem; nothing is written on failure.
"""
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEGIN = "/* I18N:BEGIN generated from i18n/ — do not edit */"
END = "/* I18N:END */"

# tool name -> (html file, injected languages in positional order, entry indent)
TOOLS = {
    "ec10e": ("ec10e_dfa.html", ["en", "ja"], ""),
    "index": ("index.html", ["en", "ja"], ""),
    "trackball": ("trackball_calculator.html", ["en", "ja"], "      "),
}

PLACEHOLDER = re.compile(r"\{[a-z]\}")


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def atomic_write(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def load_json_pairs(path):
    """Load a flat JSON object, rejecting duplicate keys."""
    if not os.path.exists(path):
        fail(f"missing {os.path.relpath(path, ROOT)}")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    seen = set()

    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in seen:
                fail(f"duplicate key in {os.path.basename(path)}: {k!r}")
            seen.add(k)
            obj[k] = v
        return obj

    try:
        return json.loads(text, object_pairs_hook=hook)
    except json.JSONDecodeError as e:
        fail(f"invalid JSON in {os.path.relpath(path, ROOT)}: {e}")


def parse_html_dict(html, tool):
    """Return (ordered dict, begin_marker_span or None, dict_body_span)."""
    m = re.search(r"const I18N = \{\n", html)
    if not m:
        fail(f"{tool}: 'const I18N = {{' not found")
    body_start = m.end()
    end_m = re.search(r"\n    \};", html[body_start:])
    if not end_m:
        fail(f"{tool}: dictionary closing '}};' not found")
    body_end = body_start + end_m.start()
    body = html[body_start:body_end]

    has_begin = BEGIN in body
    has_end = END in body
    if has_begin != has_end:
        fail(f"{tool}: I18N markers unbalanced (BEGIN={has_begin}, END={has_end})")
    if body.count(BEGIN) > 1 or body.count(END) > 1:
        fail(f"{tool}: duplicate I18N markers")
    if has_begin:
        inner = body.split(BEGIN + "\n", 1)[1].rsplit("\n" + END, 1)[0]
    else:
        inner = body

    seen = set()

    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in seen:
                fail(f"{tool}: duplicate dictionary key: {k!r}")
            seen.add(k)
            obj[k] = v
        return obj

    try:
        data = json.loads("{" + inner + "}", object_pairs_hook=hook)
    except json.JSONDecodeError as e:
        fail(f"{tool}: dictionary is not valid JSON: {e}")
    return data, body_start, body_end, has_begin


def validate(tool, zh, langs):
    """langs: {lang: {key: text}}. Parity + placeholder + safety checks."""
    zh_keys = list(zh.keys())
    for k, v in zh.items():
        if v != k:
            fail(f"{tool}: zh reference value must equal its key: {k!r}")
        if "</script" in k.lower():
            fail(f"{tool}: zh key contains </script>: {k!r}")
    for lang, table in langs.items():
        if list(table.keys()) != zh_keys:
            missing = [k for k in zh_keys if k not in table]
            extra = [k for k in table if k not in zh]
            fail(f"{tool}.{lang}: key parity mismatch "
                 f"(missing={missing[:3]} extra={extra[:3]}; "
                 f"order must match zh reference)")
        for k, v in table.items():
            if not isinstance(v, str) or not v.strip():
                fail(f"{tool}.{lang}: empty translation for {k!r}")
            if "</script" in v.lower():
                fail(f"{tool}.{lang}: translation contains </script>: {k!r}")
            if set(PLACEHOLDER.findall(k)) != set(PLACEHOLDER.findall(v)):
                fail(f"{tool}.{lang}: placeholder mismatch for {k!r}: "
                     f"zh={sorted(set(PLACEHOLDER.findall(k)))} "
                     f"{lang}={sorted(set(PLACEHOLDER.findall(v)))}")


def render_entries(zh, langs, lang_order, indent=""):
    lines = []
    keys = list(zh.keys())
    for i, k in enumerate(keys):
        arr = [langs[lang][k] for lang in lang_order]
        comma = "," if i < len(keys) - 1 else ""
        lines.append(
            f"{indent}{json.dumps(k, ensure_ascii=False)}: "
            f"{json.dumps(arr, ensure_ascii=False)}{comma}")
    return "\n".join(lines)


def cmd_extract(tool):
    html_file, lang_order, indent = TOOLS[tool]
    html_path = os.path.join(ROOT, html_file)
    with open(html_path, encoding="utf-8") as f:
        html = f.read()
    data, _, _, _ = parse_html_dict(html, tool)
    for k, v in data.items():
        if not isinstance(v, list) or len(v) != len(lang_order):
            fail(f"{tool}: entry {k!r} must be a {len(lang_order)}-item array")
    zh = {k: k for k in data}
    langs = {lang: {k: data[k][i] for k in data}
             for i, lang in enumerate(lang_order)}
    validate(tool, zh, langs)
    os.makedirs(os.path.join(ROOT, "i18n"), exist_ok=True)
    for lang, table in [("zh", zh)] + [(l, langs[l]) for l in lang_order]:
        path = os.path.join(ROOT, "i18n", f"{tool}.{lang}.json")
        atomic_write(path, json.dumps(table, ensure_ascii=False, indent=2) + "\n")
        print(f"wrote i18n/{tool}.{lang}.json ({len(table)} entries)")


def build_injected(tool):
    html_file, lang_order, indent = TOOLS[tool]
    html_path = os.path.join(ROOT, html_file)
    with open(html_path, encoding="utf-8") as f:
        html = f.read()
    zh = load_json_pairs(os.path.join(ROOT, "i18n", f"{tool}.zh.json"))
    langs = {lang: load_json_pairs(os.path.join(ROOT, "i18n", f"{tool}.{lang}.json"))
             for lang in lang_order}
    validate(tool, zh, langs)
    entries = render_entries(zh, langs, lang_order, indent)
    _, body_start, body_end, _ = parse_html_dict(html, tool)
    new_body = f"{BEGIN}\n{entries}\n{END}"
    return html_path, html, html[:body_start] + new_body + html[body_end:]


def cmd_inject(tool):
    html_path, html, new_html = build_injected(tool)
    if new_html == html:
        print(f"{tool}: already up to date")
        return
    atomic_write(html_path, new_html)
    print(f"{tool}: injected dictionary into {os.path.basename(html_path)}")


def cmd_check(tool):
    html_path, html, new_html = build_injected(tool)
    if new_html != html:
        fail(f"{tool}: {os.path.basename(html_path)} dictionary drifted from "
             f"i18n/ JSON (run inject, or extract if HTML was edited)")
    print(f"{tool}: OK (parity, placeholders, no drift)")


def main(argv):
    if len(argv) < 2 or argv[1] not in ("extract", "inject", "--check", "check"):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    mode = argv[1].lstrip("-")
    tool = argv[2] if len(argv) > 2 else "ec10e"
    if tool not in TOOLS:
        fail(f"unknown tool {tool!r} (known: {', '.join(TOOLS)})")
    {"extract": cmd_extract, "inject": cmd_inject, "check": cmd_check}[mode](tool)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
