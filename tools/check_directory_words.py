"""Check the plugin folder for text the Claude directory's policy check refuses.

The directory matches words. In practice it has refused this plugin for:

- dotted names whose last part is a real top-level domain (aCrown.xyz, THREE.Group,
  kit.tools): they read as web addresses;
- identifiers that are also command names (sh, mv), the module keyword that starts
  with "exp", an option named "shell", and escape sequences;
- template interpolation and the browser global prefix;
- inside code, the single pipe operator, and long hex constants.

Run from the repository root after any change under plugins/ or examples/:

    python tools/check_directory_words.py

It prints every match and exits with status 1 if there are any. References to this
plugin's own Markdown files (species.md) and the link fields of plugin.json are allowed.
tools/tlds.txt is the IANA list of top-level domains.
"""
import io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, 'plugins', 'sea-tree')
TLDS = set(io.open(os.path.join(ROOT, 'tools', 'tlds.txt'), encoding='utf-8').read().split())
DOTTED = re.compile(r'(?<![\w-])(?=([A-Za-z_][\w-]*)\.([A-Za-z]{2,})\b)')
WORDS = re.compile(r'(?<![\w.-])(sh|bash|zsh|mv|rm|cp|curl|wget|sudo|chmod|npm|npx|pnpm|yarn|pip|uv|brew|export)(?![\w-])')
OTHER = {
    'dollar sign': re.compile(r'\$'),
    'escape sequence': re.compile(r'\\[nrtux0-9]'),
    'browser global prefix': re.compile(r'\bwindow\.'),
    'option named shell': re.compile(r'\bshell\s*[:=]'),
    'web address': re.compile(r'https?:|www\.'),
    'call written like a link': re.compile(r'\]\([^)#]*\s[^)]*\)'),
    'long hex constant': re.compile(r'0x[0-9A-Fa-f]{8,}'),
}
# Inside code blocks only: an operator that reads as a shell pipe.
IN_CODE = {
    'single pipe operator': re.compile(r'(?<!\|)\|(?!\|)'),
}

def long_path(p):
    return '\\\\?\\' + p if os.name == 'nt' and not p.startswith('\\\\') else p

def main():
    found = 0
    for folder, _, names in os.walk(long_path(PLUGIN)):
        for name in sorted(names):
            if not name.endswith(('.md', '.json', '.yaml', '.yml')):
                continue
            path = os.path.join(folder, name)
            rel = os.path.relpath(path, long_path(PLUGIN)).replace(os.sep, '/')
            top_readme = rel == 'README.md'
            manifest = rel.endswith('plugin.json')
            fenced = False
            for number, line in enumerate(io.open(path, encoding='utf-8').read().split('\n'), 1):
                hits = []
                if line.startswith('```'):
                    fenced = not fenced
                    continue
                if fenced and not manifest:
                    hits += [label for label, pattern in IN_CODE.items() if pattern.search(line)]
                if not manifest:
                    for m in DOTTED.finditer(line):
                        if m.group(2).lower() in TLDS and m.group(2).lower() != 'md':
                            hits.append('address-like name ' + m.group(1) + '.' + m.group(2))
                    hits += ['command name ' + m.group(1) for m in WORDS.finditer(line)]
                    for label, pattern in OTHER.items():
                        if label == 'web address' and top_readme:
                            continue
                        if pattern.search(line):
                            hits.append(label)
                for hit in hits:
                    found += 1
                    print(f'{rel}:{number}: {hit}: {line.strip()[:90]}')
    print('matches:', found)
    return 1 if found else 0

if __name__ == '__main__':
    sys.exit(main())
