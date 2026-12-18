import json, os, urllib.request, pathlib
TOKEN=os.environ['GH_STATS_TOKEN']
USER='higorsdds-bot'
H={'Authorization':f'Bearer {TOKEN}','Accept':'application/vnd.github+json','User-Agent':'profile-stats'}
def get(url):
    req=urllib.request.Request(url,headers=H)
    with urllib.request.urlopen(req) as r:
        return json.load(r)
queries={
 'prs': f'author:{USER} type:pr',
 'merged': f'author:{USER} type:pr is:merged',
 'issues': f'author:{USER} type:issue',
 'reviews': f'reviewed-by:{USER} type:pr',
}
labels={'prs':'PRs criados','merged':'PRs mergeados','issues':'Issues criadas','reviews':'Reviews feitas'}
colors={'prs':'e879f9','merged':'00c853','issues':'ff3860','reviews':'7c4dff'}
out=pathlib.Path('stats'); out.mkdir(exist_ok=True)
for key,q in queries.items():
    body=json.dumps({'query':'query($q:String!){search(query:$q,type:ISSUE,first:1){issueCount}}','variables':{'q':q}}).encode()
    req=urllib.request.Request('https://api.github.com/graphql',data=body,headers={**H,'Content-Type':'application/json'})
    with urllib.request.urlopen(req) as r:
        data=json.load(r)
    count=data['data']['search']['issueCount']
    badge={'schemaVersion':1,'label':labels[key],'message':str(count),'color':colors[key],'style':'for-the-badge'}
    (out/f'{key}.json').write_text(json.dumps(badge,ensure_ascii=False,indent=2)+'\n')
    print(key,count)

# Linguagens: soma bytes de todos os repositorios acessiveis (publicos e privados),
# publicando apenas percentuais agregados, sem nomes de repositorios.
totals={}
page=1
while True:
    repos=get(f'https://api.github.com/user/repos?affiliation=owner,organization_member,collaborator&per_page=100&page={page}')
    if not repos:
        break
    for repo in repos:
        if repo.get('fork'):
            continue
        try:
            langs=get(repo['languages_url'])
        except Exception as e:
            print('skip',repo.get('full_name'),e)
            continue
        for lang,n in langs.items():
            totals[lang]=totals.get(lang,0)+n
    page+=1
total=sum(totals.values()) or 1
ranked=sorted(totals.items(),key=lambda x:-x[1])
pcts={lang:round(100*n/total,2) for lang,n in ranked}
(out/'languages.json').write_text(json.dumps(pcts,ensure_ascii=False,indent=2)+'\n')
print(pcts)

palette={'HTML':'e34c26','CSS':'663399','JavaScript':'f1e05a','TypeScript':'3178c6','Python':'3572a5','C#':'178600','PHP':'4f5d95','Java':'b07219','PowerShell':'012456','Shell':'89e051','C':'555555','C++':'f34b7d','Vue':'41b883','Dockerfile':'384d54'}
fallback=['e879f9','ff3860','00c853','7c4dff','ffb300','00b0ff','ff6d00','69f0ae']
top=ranked[:8]
W=520; bar_x=30; bar_w=W-60; x=bar_x
segs=[]; legend=[]
for i,(lang,n) in enumerate(top):
    pct=100*n/total
    w=bar_w*pct/100
    color=palette.get(lang,fallback[i%len(fallback)])
    segs.append(f'<rect x="{x:.1f}" y="52" width="{max(w,2):.1f}" height="10" fill="#{color}"/>')
    x+=w
    col=i%2; row=i//2
    lx=30+col*250; ly=92+row*26
    legend.append(f'<circle cx="{lx+6}" cy="{ly-4}" r="6" fill="#{color}"/><text x="{lx+20}" y="{ly}" fill="#f5e6ff" font-size="14" font-family="Segoe UI,Arial,sans-serif">{lang} {pct:.2f}%</text>')
rows=(len(top)+1)//2
Hgt=92+rows*26+16
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hgt}" viewBox="0 0 {W} {Hgt}">
<rect width="{W}" height="{Hgt}" rx="10" fill="#0d0221"/>
<text x="30" y="36" fill="#e879f9" font-size="18" font-weight="bold" font-family="Segoe UI,Arial,sans-serif">Linguagens mais usadas</text>
{''.join(segs)}
{''.join(legend)}
</svg>
'''
(out/'languages.svg').write_text(svg)
print('languages.svg ok')
