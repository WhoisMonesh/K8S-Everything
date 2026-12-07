#!/usr/bin/env python3
"""Check all Mermaid diagrams for GitHub compatibility issues."""
import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def check_mermaid_syntax(content, filename):
    """Check a single Mermaid diagram for GitHub compatibility issues."""
    issues = []

    if '&#40;' in content or '&#41;' in content:
        issues.append("  HTML entities &#40;/&#41; - use quoted labels instead")

    if '\\n' in content:
        issues.append("  \\n newlines - use <br/> instead")

    if '</br>' in content:
        issues.append("  </br> tags - use <br/> instead")

    lines = [l for l in content.split('\n') if l.strip() and not l.strip().startswith('%%')]
    if not lines:
        issues.append("  Empty Mermaid diagram block")
        return issues

    header = lines[0].strip()
    is_flow = header.startswith(('graph ', 'flowchart '))
    is_seq = header.startswith('sequenceDiagram')
    sg_depth = 0
    seq_depth = 0

    for i, raw in enumerate(content.split('\n')):
        s = raw.strip()
        if not s or s.startswith('%%') or i == 0 and s == header:
            continue

        if s.count('"') % 2 != 0:
            issues.append(f"  Line {i+1}: Odd number of double quotes: {s[:80]}")

        if '<' in s and '>' in s:
            tag_match = re.search(r'<([a-z]+)>', s)
            if tag_match and tag_match.group(1) not in ['br']:
                issues.append(f"  Line {i+1}: HTML-like tag <{tag_match.group(1)}> - use quotes or &lt;/&gt;")

        if '&' in s and '&amp;' not in s and '&#' not in s:
            if '-->' in s or '[' in s or '(' in s:
                issues.append(f"  Line {i+1}: Unescaped '&' - use &amp;")

        if is_flow:
            if re.match(r'^subgraph\b', s):
                sg_depth += 1
                if re.match(r'^subgraph\s+"[^"]+"\s+\[', s):
                    issues.append(f"  Line {i+1}: Invalid quoted subgraph ID before [...]: {s[:80]}")
                rest = re.sub(r'^subgraph\s+', '', s).strip()
                if '[' not in rest and not (rest.startswith('"') and rest.endswith('"')) and any(c in rest for c in (' ', '(', ')', '/')):
                    issues.append(f"  Line {i+1}: Unquoted/malformed subgraph title: {s[:80]}")
                if s.count('[') != s.count(']') or s.count('(') != s.count(')'):
                    issues.append(f"  Line {i+1}: Unbalanced delimiter in subgraph: {s[:80]}")
                continue
            if s == 'end':
                sg_depth -= 1
                if sg_depth < 0:
                    issues.append(f"  Line {i+1}: Extra 'end' without matching subgraph")
                continue

            if re.search(r'(?:-->|---|-\.-|==>|\|)\s*end\b(?:\s|$|\[|\()', s) or re.match(r'^end(?:\[|\(|\{|--)', s):
                issues.append(f"  Line {i+1}: Reserved keyword 'end' used as node ID: {s[:80]}")

            no_quotes = re.sub(r'"[^"]*"', '""', s)
            if re.search(r'(?<![-=<>.])->(?![>])', no_quotes):
                issues.append(f"  Line {i+1}: Unquoted '->' in flowchart: {s[:80]}")

            if not s.startswith(('style ', 'classDef ', 'class ', 'linkStyle ')):
                for m in re.finditer(r'\[([^\n\]]*)\]', s):
                    inner = m.group(1).strip()
                    if (inner.startswith('"') and inner.endswith('"')) or (
                        (inner.startswith('[') or inner.startswith('(') or inner.startswith('/') or inner.startswith('\\')) and '"' in inner
                    ):
                        continue
                    inner_norm = inner.replace('<br/>', ' ').replace('&amp;', ' ').replace('&lt;', ' ').replace('&gt;', ' ')
                    if any(tok in inner_norm for tok in ('(', ')', ';', '#', '->', '"')):
                        issues.append(f"  Line {i+1}: Unquoted special char in [...]: [{inner[:60]}]")

                for m in re.finditer(r'\{([^\n}]*)\}', s):
                    inner = m.group(1).strip()
                    if (inner.startswith('"') and inner.endswith('"')) or inner.startswith('{'):
                        continue
                    inner_norm = inner.replace('<br/>', ' ').replace('&amp;', ' ').replace('&lt;', ' ').replace('&gt;', ' ')
                    if any(tok in inner_norm for tok in ('(', ')', ';', '#', '->', ':', '/')):
                        issues.append(f"  Line {i+1}: Unquoted special char in {{...}}: {{{inner[:60]}}}")

                for m in re.finditer(r'\|([^|\n]+)\|', s):
                    lbl = m.group(1).strip()
                    if not (lbl.startswith('"') and lbl.endswith('"')):
                        lbl_norm = lbl.replace('<br/>', ' ').replace('&amp;', ' ').replace('&lt;', ' ').replace('&gt;', ' ')
                        if any(c in lbl_norm for c in ('(', ')', ';', '#', ':', '/', '"', '<', '>')):
                            issues.append(f"  Line {i+1}: Unquoted special char in |...| edge label: |{lbl[:60]}|")

                clean = re.sub(r'\[[^\]]*\]', '', s)
                clean = re.sub(r'\|[^|]*\|', '', clean)
                for m in re.finditer(r'([A-Za-z0-9_-]+)\(([^)\n]+)\)', clean):
                    inner = m.group(2).strip()
                    if not (inner.startswith('"') and inner.endswith('"')):
                        if any(c in inner for c in ('/', ':', '(', ')', ';', '->', '&')):
                            issues.append(f"  Line {i+1}: Unquoted special char in (...): {m.group(0)[:60]}")

        elif is_seq:
            if re.match(r'^(loop|alt|opt|par|critical|break|rect)\b', s):
                seq_depth += 1
            elif s == 'end':
                seq_depth -= 1
            if ';' in s:
                issues.append(f"  Line {i+1}: Semicolon ';' in sequenceDiagram: {s[:80]}")

    if is_flow and sg_depth != 0:
        issues.append(f"  Unbalanced subgraph/end depth ({sg_depth})")
    if is_seq and seq_depth != 0:
        issues.append(f"  Unbalanced sequence block/end depth ({seq_depth})")

    return issues


def extract_mermaid_blocks(content, filename):
    """Extract all mermaid blocks from markdown content."""
    blocks = []
    in_mermaid = False
    current_block = []
    block_start = 0

    for i, line in enumerate(content.split('\n')):
        if line.strip() == '```mermaid':
            in_mermaid = True
            current_block = []
            block_start = i + 1
        elif line.strip() == '```' and in_mermaid:
            in_mermaid = False
            blocks.append({
                'block': '\n'.join(current_block),
                'start_line': block_start,
                'filename': filename
            })
        elif in_mermaid:
            current_block.append(line)

    return blocks


def main():
    total_blocks = 0
    total_issues = 0
    files_with_issues = []

    for root, _, files in os.walk(REPO_ROOT):
        if '.git' in Path(root).parts:
            continue

        for file in files:
            if file.endswith('.md'):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()

                    blocks = extract_mermaid_blocks(content, filepath)

                    for block_info in blocks:
                        total_blocks += 1
                        issues = check_mermaid_syntax(block_info['block'], filepath)

                        if issues:
                            total_issues += len(issues)
                            files_with_issues.append({
                                'file': filepath,
                                'line': block_info['start_line'],
                                'issues': issues
                            })
                except Exception as e:
                    print(f"Error reading {filepath}: {e}")

    print("Mermaid Diagram Check Complete")
    print("=" * 60)
    print(f"Total diagrams checked: {total_blocks}")
    print(f"Total issues found: {total_issues}")
    print(f"Files with issues: {len(files_with_issues)}")
    print()

    if files_with_issues:
        print("Issues Found:")
        print("-" * 60)
        for file_info in files_with_issues:
            print(f"\n{file_info['file']}:{file_info['line']}")
            for issue in file_info['issues']:
                print(issue)
    else:
        print("No issues found! All diagrams should render correctly on GitHub.")

    return len(files_with_issues)


if __name__ == '__main__':
    raise SystemExit(main())