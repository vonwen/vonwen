"""Generate profile cards from public GitHub data, using only the standard library."""
import datetime
import html
import json
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'vonwen-profile'}
    if os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    with urllib.request.urlopen('https://api.github.com/' + path, timeout=30) as response:
        return json.load(response)

def svg(title, body, height=250):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="{height}" viewBox="0 0 480 {height}" role="img" aria-label="{html.escape(title, quote=True)}">
<rect x="1" y="1" width="478" height="{height-2}" rx="18" fill="#101827" stroke="#29394e"/>
<rect x="24" y="27" width="4" height="20" rx="2" fill="#45e0c1"/>
<text x="40" y="43" fill="#ecf4ff" font-family="sans-serif" font-size="17" font-weight="700">{title}</text>
{body}</svg>'''

def main():
    user = api('users/vonwen')
    repos = []
    page = 1
    while True:
        batch = api(f'users/vonwen/repos?per_page=100&page={page}')
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r['fork']]
    stars = sum(r['stargazers_count'] for r in own)
    forks = sum(r['forks_count'] for r in own)
    values = [('PUBLIC REPOS', user['public_repos']), ('PROJECT STARS', stars), ('FOLLOWERS', user['followers']), ('PROJECT FORKS', forks)]
    body = ''
    for i, (label, value) in enumerate(values):
        x, y = 28 + (i % 2) * 235, 93 + (i // 2) * 78
        body += f'<text x="{x}" y="{y}" fill="#78b6ff" font-family="monospace" font-size="29" font-weight="700">{value}</text><text x="{x}" y="{y+22}" fill="#91a4bd" font-family="monospace" font-size="11">{label}</text>'
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d')
    body += f'<text x="28" y="231" fill="#71859e" font-family="monospace" font-size="10">PUBLIC DATA / {stamp} UTC / stars exclude forks</text>'
    (ROOT / 'profile/stats.svg').write_text(svg('GitHub / Public Signal', body))
    totals = {}
    for repo in own:
        if repo['archived']:
            continue
        for lang, count in api(f"repos/vonwen/{repo['name']}/languages").items():
            totals[lang] = totals.get(lang, 0) + count
    ranked = sorted(totals.items(), key=lambda x: x[1], reverse=True)
    total = sum(totals.values())
    body = ''
    for i, (lang, count) in enumerate(ranked[:5]):
        y = 78 + i * 29
        share = count / total
        body += f'<text x="28" y="{y}" fill="#cbd8e9" font-family="monospace" font-size="12">{html.escape(lang)}</text><rect x="173" y="{y-9}" width="210" height="7" rx="3" fill="#233249"/><rect x="173" y="{y-9}" width="{210*share:.1f}" height="7" rx="3" fill="#45e0c1"/><text x="397" y="{y}" fill="#91a4bd" font-family="monospace" font-size="11">{share:.1%}</text>'
    if not total:
        body = '<text x="28" y="100" fill="#91a4bd" font-family="sans-serif" font-size="14">No language data available yet.</text>'
    body += '<text x="28" y="231" fill="#71859e" font-family="monospace" font-size="10">CODE BYTES / public original non-archived repos</text>'
    (ROOT / 'profile/top-langs.svg').write_text(svg('Code / Language Mix', body))

if __name__ == '__main__':
    main()
