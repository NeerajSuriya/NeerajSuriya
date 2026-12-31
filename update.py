import os, json, urllib.request, urllib.error, urllib.parse, html, datetime, re
from pathlib import Path
user='neerajsuriya'
token=os.environ.get('GH_TOKEN','')
def api(url, data=None):
    headers={'User-Agent':'pixel-profile','Accept':'application/vnd.github+json'}
    if token: headers['Authorization']='Bearer '+token
    return json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=headers), timeout=30))
def esc(s): return html.escape(str(s if s is not None else ''))
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 570" font-family="monospace">']
def rect(x,y,w,h,c='#171c24'): parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{c}"/>')
def txt(x,y,s,size=14,c='#dce2ea'): parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{esc(s)}</text>')
profile={}; repos=[]; days=[]; commits=prs=None; messages=[]
if token:
    profile=api('https://api.github.com/users/'+user)
    for page in range(1, 1000):
        batch=api(f'https://api.github.com/users/{user}/repos?sort=pushed&per_page=100&page={page}')
        repos.extend(batch)
        if len(batch)<100: break
    q='query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    result=api('https://api.github.com/graphql',{'query':q,'variables':{'login':user}})['data']['user']['contributionsCollection']
    commits=result['totalCommitContributions']; prs=result['totalPullRequestContributions']; days=[d for w in result['contributionCalendar']['weeks'] for d in w['contributionDays']]
    # Fetch actual commit messages from public repositories, excluding bot updates.
    recent=[]
    for repo in repos:
        if repo.get('fork'): continue
        name=repo['full_name']
        try:
            url=f'https://api.github.com/repos/{name}/commits?author={urllib.parse.quote(user)}&per_page=7'
            for item in api(url):
                commit=item['commit']
                message=commit['message'].splitlines()[0] if commit['message'] else '(no message)'
                recent.append((commit['author']['date'],item['sha'],message))
        except urllib.error.HTTPError as e:
            if e.code not in (403,404,409): raise
            print(f'Commit lookup skipped: {name} (HTTP {e.code})')
    seen=set()
    for date,sha,message in sorted(recent,reverse=True):
        if sha not in seen:
            seen.add(sha); messages.append(message)
    p=Path('studio.svg')
    if not messages:
        raise RuntimeError('No commit messages fetched')
    lines=iter(messages[:7]+['']*7)
    def replace_line(m):
        message=next(lines)
        return m[1]+esc('> '+message[:27] if message else '')+m[2]
    updated,count=re.subn(r'(<text\b(?=[^>]*\bx="311")(?=[^>]*\by="(?:118|134|150|166|182|198|214)")[^>]*>).*?(</text>)',replace_line,p.read_text(),flags=re.S)
    if count != 7:
        raise RuntimeError(f'Expected 7 monitor rows, found {count}')
    p.write_text(updated)
    print(f'Updated {count} SVG monitor rows; first commit: {messages[0]!r}')
    print(f'Commits: {commits}; PRs: {prs}; stars: {sum(r["stargazers_count"] for r in repos)}; monitor messages: {min(len(messages),7)}')

rect(0,0,800,125); txt(24,30,'> ABOUT',16,'#68bd72'); txt(24,65,user,25); txt(24,88,(profile.get('bio') or 'Developer. Working on cafetch right now.')[:95],13); txt(24,110,f"{profile.get('followers','—')} followers · {profile.get('public_repos','—')} repositories",11,'#88919e')
rect(0,137,800,65)
best=run=0
for d in days:
    run=run+1 if d['contributionCount'] else 0; best=max(best,run)
# A zero-contribution day today does not break yesterday's streak yet.
if days and not days[-1]['contributionCount']:
    run=0
    for d in reversed(days[:-1]):
        if not d['contributionCount']: break
        run+=1
for i,(v,l) in enumerate([(commits,'COMMITS'),(prs,'PULL REQS'),(sum(r['stargazers_count'] for r in repos) if token else None,'STARS'),(best if token else None,'BEST STREAK')]):
    txt(24+i*200,165,v if v is not None else '—',25); txt(24+i*200,188,l,12,'#88919e')
txt(0,232,'> PROJECTS',21,'#68bd72')
selected=[r for r in repos if not r['fork']][:4] if repos else [{'name':n} for n in ['cafetch','Role-Based RESTful API','Amazon ML Challenge','Fatality Analysis']]
for i,r in enumerate(selected):
    x=(i%2)*405;y=248+(i//2)*85;rect(x,y,395,77);rect(x+10,y+10,57,57,'#12324b')
    import hashlib
    h=hashlib.sha256(r['name'].encode()).digest()
    for a in range(7):
        for b in range(7):
            if h[(a*7+b)%32]&1: parts.append(f'<rect x="{x+13+a*7}" y="{y+13+b*7}" width="6" height="6" fill="#3984bb"/>')
    txt(x+80,y+25,r['name'][:30],13);txt(x+80,y+44,(r.get('description') or 'A project in progress.')[:40],11,'#88919e');txt(x+80,y+63,'★ '+str(r.get('stargazers_count','—')),11,'#68bd72');txt(x+270,y+63,r.get('language') or '',11,'#88919e')
rect(0,425,800,145);txt(24,452,'> ACTIVITY',17,'#68bd72')
for i,d in enumerate(days[-182:]):
    n=d['contributionCount']; c=['#222a32','#174b2c','#216e39','#30a14e','#56d364'][min(n,4)]; parts.append(f'<rect x="{24+i//7*17}" y="{466+i%7*12}" width="10" height="10" rx="2" fill="{c}"/>')
if not days: txt(24,505,'Activity appears after the first workflow run.',12,'#88919e')
txt(530,480,'CURRENT STREAK',11,'#88919e');txt(530,500,str(run)+' days' if token else '—',18);txt(530,525,'CONTRIBUTIONS THIS YEAR',11,'#88919e');txt(530,547,sum(d['contributionCount'] for d in days) if token else '—',18)
parts.append('</svg>');Path('profile.svg').write_text(''.join(parts))
