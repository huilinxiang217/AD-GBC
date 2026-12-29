"""Evidence-driven, deterministic research agent for AD-GBC."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
import json, datetime, re, sys

def search(query):
    url="https://www.ebi.ac.uk/europepmc/webservices/rest/search?"+urlencode(dict(query=query,format="json",pageSize=12))
    with urlopen(url,timeout=18) as response:
        data=json.load(response)
    items=[dict(title=p['title'],year=p.get('pubYear',''),url='https://europepmc.org/article/'+p['source']+'/'+p['id']) for p in data['resultList']['result'] if p.get('title')]
    return dict(query=query,total=data['hitCount'],papers=items)

def investigate(topic):
    if not re.fullmatch('[a-zA-Z0-9 -]{2,65}',topic):
        raise ValueError("请用英文关键词")
    base='TITLE_ABS:"'+topic+'" AND TITLE_ABS:prototype'
    rounds=[search(base)]
    if not rounds[0]['total']:
        base='TITLE_ABS:segmentation AND TITLE_ABS:prototype'
        rounds.append(search(base))
    titles=' '.join(p['title'] for p in rounds[-1]['papers']).lower()
    overlaps=sorted(set(re.findall('confidence|uncertainty|adaptive|edge|cluster',titles)))
    reason='标题出现 '+', '.join(overlaps)+'，进一步检查低支持原型的收缩与加权。' if overlaps else '标题证据不足，扩大到区域聚合和原型更新。'
    terms='shrinkage OR "weighted prototype" OR "prototype refinement"' if overlaps else '"region aggregation" OR "prototype update"'
    rounds.append(search(base+' AND ('+terms+')'))
    if not rounds[-1]['total']:
        rounds.append(search('TITLE_ABS:segmentation AND TITLE_ABS:prototype AND TITLE_ABS:refinement'))
    return dict(date=str(datetime.date.today()),topic=topic,reason=reason,rounds=rounds)

def report(data):
    log=json.loads(Path('evidence/run.json').read_text())
    best=max(log,key=lambda k:log[k]['dice'])
    lines=['# AD-GBC · 查新日志',data['date']+' / Europe PMC / '+data['topic'],
           '源码以可学习中心回传，式 4–5 用图像内聚合值。候选方案按区域支持量向可学习中心收缩。',
           data['reason'], '单例拟合最高为 '+best+'。'+('下一步先消融先验强度，检查尺度偏差。' if best!='shrink' else '下一步用独立病例与多随机种子排除偶然拟合。'),
           '仅检索标题与摘要，按相关度取前 12 条。需逐篇核对公式及专利，不能据此宣称首创。']
    for n,r in enumerate(data['rounds'],1):
        lines+=['## 第 %d 轮 · %s 条命中'%(n,r['total']),r['query']]
        for p in r['papers']:
            lines.append('- %s [%s](%s)'%(p['year'],p['title'],p['url']))
    return '\n\n'.join(lines)

if __name__=='__main__':
    data=investigate(sys.argv[1] if len(sys.argv)>1 else 'medical image segmentation')
    print([(r['total'],len(r['papers'])) for r in data['rounds']])
    Path('evidence/search.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    Path('evidence/search.md').write_text(report(data),encoding='utf8')
