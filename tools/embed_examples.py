"""Regenerate the Markdown copies of the example code that ship inside the plugin.

The plugin folder holds Markdown only, so the working code lives in examples/ and is
embedded into reference files as fenced code blocks. Run this after editing anything
in examples/:

    python tools/embed_examples.py

The CDN import map is left out of the embedded pages; the skill text tells Claude to add one.
"""
import io, re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, 'plugins', 'sea-tree', 'skills')
IMPORTMAP = re.compile(r'<script type="importmap">.*?</script>', re.S)
PLACEHOLDER = ('<!-- Import map goes here: "three" and "three/addons/" must resolve to '
               'Three.js release 0.160 (build/three.module.js and examples/jsm/). -->')

JOBS = [
    ('sea-starter.html', 'threejs-realistic-sea/references/starter-page.md', 'html',
     '# Starter page: flat-plane sea',
     'The complete starter page as one HTML file. Save the code block below as `sea-starter.html`, '
     'unchanged, then grow it. Copy the block out with a tool rather than retyping it: it is long, and '
     'one dropped line breaks the shader.\n\n'
     'The page imports `three` and `three/addons/` as bare module names. Before it runs, put an import '
     'map where the comment in `<head>` marks the place (or let the project\'s bundler resolve them). '
     'Open the page through a local web server, not from the file system.\n\n'
     'Keys 1, 2 and 3 switch between the full image, the underwater layer alone and the surface layer '
     'alone. `window.__demo.tick(dt)` renders a frame when the tab is hidden.'),
    ('plants.js', 'threejs-procedural-trees/references/plants-module.md', 'js',
     '# Plant module',
     'The complete plant module (Three.js r160, ES module). Save the code block below as `plants.js`, '
     'unchanged, and import `createPlantKit` from it. Copy the block out with a tool rather than '
     'retyping it: it is long, and the species tables are easy to damage.\n\n'
     'It imports `three` as a bare module name, so the page that loads it needs an import map or a '
     'bundler that resolves `three`.'),
    ('plant-gallery.html', 'threejs-procedural-trees/references/gallery-page.md', 'html',
     '# Gallery page',
     'A page that shows every species side by side. Save the code block below as `plant-gallery.html` '
     'next to `plants.js`. The buttons at the top fly the camera to a species, and '
     '`window.__demo.tick(dt)` renders a frame when the tab is hidden.\n\n'
     'The page imports `three` and `three/addons/` as bare module names. Before it runs, put an import '
     'map where the comment in `<head>` marks the place. Open it through a local web server.'),
]

def long_path(p):
    # Windows refuses paths over 260 characters unless they carry this prefix.
    return '\\\\?\\' + p if os.name == 'nt' and not p.startswith('\\\\') else p

def main():
    for src, dst, lang, title, intro in JOBS:
        code = io.open(os.path.join(ROOT, 'examples', src), encoding='utf-8').read().rstrip('\n')
        code = IMPORTMAP.sub(PLACEHOLDER, code)
        assert '```' not in code, src + ' contains a code fence'
        body = f'{title}\n\n{intro}\n\n```{lang}\n{code}\n```\n'
        path = os.path.join(SKILLS, *dst.split('/'))
        io.open(long_path(path), 'w', encoding='utf-8', newline='\n').write(body)
        print(f'{dst}: {len(body.encode("utf-8"))} bytes, {body.count(chr(10))} lines')

if __name__ == '__main__':
    main()
