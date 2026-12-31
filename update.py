import os, json, urllib.request, html, datetime
from pathlib import Path
user='neerajsuriya'
token=os.environ.get('GH_TOKEN','')
def api(url, data=None):
    headers={'User-Agent':'pixel-profile','Accept':'application/vnd.github+json'}
    if token: headers['Authorization']='Bearer '+token
    return json.load(urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=headers)))
def esc(s): return html.escape(str(s or ''))
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 570" font-family="monospace">']
def rect(x,y,w,h,c='#171c24'): parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{c}"/>')
def txt(x,y,s,size=14,c='#dce2ea'): parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{esc(s)}</text>')
profile={}; repos=[]; days=[]; commits=prs=None; messages=[]
if token:
    profile=api('https://api.github.com/users/'+user)
    repos=api('https://api.github.com/users/'+user+'/repos?sort=pushed&per_page=100')
    q='query($login:String!){user(login:$login){contributionsCollection{totalCommitContributions totalPullRequestContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    result=api('https://api.github.com/graphql',{'query':q,'variables':{'login':user}})['data']['user']['contributionsCollection']
    commits=result['totalCommitContributions']; prs=result['totalPullRequestContributions']; days=[d for w in result['contributionCalendar']['weeks'] for d in w['contributionDays']]
    events=api('https://api.github.com/users/'+user+'/events/public?per_page=100')
    for event in events:
        if event['type']=='PushEvent':
            for commit in event['payload'].get('commits',[]): messages.append(commit['message'].splitlines()[0])
    if messages:
        p=Path('studio.svg'); import re
        s=p.read_text(); s=re.sub(r'(<text x="311" y="\d+">).*?(</text>)',lambda m:m[1]+esc(messages.pop(0)[:29])+m[2] if messages else m[0],s); p.write_text(s)
rect(0,0,800,125); txt(24,30,'> ABOUT',16,'#68bd72'); txt(24,65,user,25); txt(24,88,(profile.get('bio') or 'Developer. Working on cafetch right now.')[:95],13); txt(24,110,f"{profile.get('followers','—')} followers · {profile.get('public_repos','—')} repositories",11,'#88919e')
rect(0,137,800,65)
best=run=0
for d in days:
    run=run+1 if d['contributionCount'] else 0; best=max(best,run)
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
