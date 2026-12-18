import json, os, urllib.request, pathlib
TOKEN=os.environ['GH_STATS_TOKEN']
USER='higorsdds-bot'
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
    req=urllib.request.Request('https://api.github.com/graphql',data=body,headers={'Authorization':f'Bearer {TOKEN}','Content-Type':'application/json','User-Agent':'profile-stats'})
    with urllib.request.urlopen(req) as r:
        data=json.load(r)
    count=data['data']['search']['issueCount']
    badge={'schemaVersion':1,'label':labels[key],'message':str(count),'color':colors[key],'style':'for-the-badge'}
    (out/f'{key}.json').write_text(json.dumps(badge,ensure_ascii=False,indent=2)+'\n')
    print(key,count)
