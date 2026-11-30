"""Public GitHub activity radar; search-index counts over the last 365 days."""
import datetime
from urllib.parse import urlencode
from update_profile import api, ROOT

def main():
    today = datetime.datetime.now(datetime.timezone.utc).date()
    since = (today - datetime.timedelta(days=364)).isoformat()
    queries = [
        ('Commits', 'commits', f'author:vonwen is:public committer-date:{since}..{today}'),
        ('Pull requests', 'issues', f'author:vonwen is:public is:pr created:{since}..{today}'),
        ('Issues', 'issues', f'author:vonwen is:public is:issue created:{since}..{today}'),
        ('PRs reviewed', 'issues', f'reviewed-by:vonwen is:public is:pr updated:{since}..{today}'),
    ]
    values = []
    for label, endpoint, query in queries:
        result = api(f'search/{endpoint}?' + urlencode({'q': query, 'per_page': 1}))
        if result.get('incomplete_results'):
            raise RuntimeError('Incomplete search results: ' + label)
        values.append((label, result['total_count']))
    radius, cx, cy = 92, 240, 183
    maxvalue = max(1, max(v for _, v in values))
    directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360" role="img" aria-labelledby="title desc">',
             '<title id="title">Public GitHub activity radar</title>',
             '<desc id="desc">'+ '; '.join(f'{l}: {v}' for l,v in values) + '. Shared linear scale. Public search index, trailing 365 days. Reviewed PR count uses PR update date, not review date.</desc>',
             '<rect x="1" y="1" width="478" height="358" rx="18" fill="#101827" stroke="#29394e"/>',
             '<text x="25" y="36" fill="#ecf4ff" font-family="sans-serif" font-size="17" font-weight="700">Contribution / Activity Radar</text>']
    for scale in (.25, .5, .75, 1):
        r = radius * scale
        points = ' '.join(f'{cx+dx*r},{cy+dy*r}' for dx,dy in directions)
        parts.append(f'<polygon points="{points}" fill="none" stroke="#2a3c53"/>')
    parts += [f'<path d="M{cx-radius} {cy}H{cx+radius}M{cx} {cy-radius}V{cy+radius}" stroke="#69839f" stroke-width="1.2"/>']
    points=[]
    for (label,value),(dx,dy) in zip(values,directions):
        r=radius*value/maxvalue
        points.append((cx+dx*r,cy+dy*r))
    parts.append('<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+'" fill="#45e0c1" fill-opacity=".22" stroke="#45e0c1" stroke-width="2"/>')
    for x,y in points:
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.5" fill="#78b6ff"/>')
    for (label,value),(x,y) in zip(values,[(240,66),(398,179),(240,297),(80,179)]):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" fill="#b8cbe2" font-family="sans-serif" font-size="12">{label}<tspan x="{x}" dy="18" fill="#45e0c1" font-weight="700">{value}</tspan></text>')
    if max(v for _,v in values)==0:
        parts.append('<text x="240" y="213" text-anchor="middle" fill="#91a4bd" font-family="sans-serif" font-size="11">No indexed activity</text>')
    parts += [f'<text x="25" y="340" fill="#71859e" font-family="monospace" font-size="10">PUBLIC / 365 DAYS / {today} UTC / SCALE 0–{maxvalue}</text>','</svg>']
    (ROOT/'profile/activity-radar.svg').write_text('\n'.join(parts))

if __name__=='__main__':
    main()
