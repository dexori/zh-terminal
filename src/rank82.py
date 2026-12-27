"""Local sparse classifier. Return a catalog id, never a command."""
import re,math,collections
from learn import key8
tokens=re.compile('[a-z0-9]+|[一-鿿]')
def words(s):
    s=re.sub('(?:这台电脑|我电脑上|本机上|本机|现在|当前|目前|我想|可不可以|能不能|一下|帮我|看看|查下|看下|具体|到底|怎么查|情况|是什么|是啥|是哪个|都有什么|有哪些|有哪些|列表|怎么|如何|有啥|哪些|我的|一下|了|的|呢|吗|呀|啊|一下|能否|可否|什么)','',s)
    t=tokens.findall(s)
    return set(t)|{''.join(t[i:i+w]) for w in (2,3) for i in range(len(t)-w+1)}
def compile_index(db,examples):
    grouped=collections.defaultdict(set)
    for k,p in examples:
        if key8(p):grouped[k].add(p)
    count=len(grouped)
    postings=collections.defaultdict(dict)
    for k,pp in grouped.items():
        freq=collections.Counter(x for p in pp for x in words(p))
        for x,f in freq.items():postings[x][k]=f
    db.execute("create table rank82(term text not null,k text not null,power real not null,primary key(term,k)) without rowid")
    rows=[]
    for x,freq in postings.items():
        if len(freq)>count*.28:continue
        weight=math.log((count+1)/(len(freq)+.5))*(.38 if len(x)==1 else 1)
        for k,n in freq.items():
            v=(n/(n+1.4))**.5
            rows.append((x,k,round(weight*v,3)))
    db.executemany('insert into rank82 values(?,?,?)',sorted(rows))
    db.execute("create table examples82(k text not null,p text not null,primary key(k,p)) without rowid")
    db.executemany('insert into examples82 values(?,?)',[(k,p) for k in sorted(grouped) for p in sorted(grouped[k])])
exclude=re.compile('非空|不为空|不是空|重复|去重|相同文件|过期|已失效|失效的|时长|分组|按后缀|按扩展名|归类|合并请求|文件.*冲突|回收站|系统垃圾|未访问|未打开|从未使用|按.*排序|平均值|中位数|百分位数|最近.+(?:周|个月|小时).*提交|vpn.*ip|ip.*vpn|[一二三四五六七八九十百两几]+(?:行|条|个|分钟|小时|天|周|月|年|秒|次|笔|份|项)|大概多久|几号|多少行|最近.*(?:有哪|都有|有啥)|多大|比.+大|比.+小|早于|晚于|以内|以外|以下|以上|超过|没改|删|清|重置|重装|装个|更新到|升到|换成|替换|调整|改为|改到|修改为|改一下|改成|写|禁止|更改|释放|备份到|打开|创建|保存|导出|取消|关闭|退出|恢复|重新|断开|启动服务|停止|启动一下|运行一下|排除|除了|不要|不想|不查|别|不用|不含|排在|先|最早|最近几|几天|多少天|上周|昨天|本周|本月|上月|指定|之间|后缀|匹配|大于|小于|只|仅|特定|并且|同时|以及|顺便|之后|然后|另外|再给|[0-9]')
flags=re.compile('线程|核心|归档|压缩包|空目录|空文件|文件夹|脚本|详细|非空|使用量|空闲|主机名|逻辑|物理|未合并|已合并|合并|未暂存|已暂存|暂存区|工作区|未跟踪|未推送|全局|远程|上游|本地分支|所有分支|当前分支|默认|文件名|文件类型|隐藏|最近|最后|上次|剩余|使用率|版本|历史|数量|总数|次数|占用|大小|最大|最小|上限|下限|压力|路径|主组|空白|递归|本层|所有用户|用户名|用户编号|配置|正在运行')
def rank(db,q,canon):
    raw=key8(q)
    if not raw or re.search('文件.*(个数|数量|多少|总数)|统计.*文件|(?:小时|分钟|天|日期).*(?:前|后|文件)|(?:内存|cpu).*前',raw) or len(raw)>32 or len(raw)<4 or exclude.search(raw) or re.search(r'[-.+_/]',q):return
    s=canon(q)
    if len(s)<3:return
    g=words(s)
    if len(g)<2:return
    scores=collections.Counter()
    for x,k,v in db.execute("select term,k,power from rank82 where term in ("+','.join('?'*len(g))+")",sorted(g)):
        scores[k]+=v
    if not scores:return
    top=scores.most_common(5)
    if top[0][1]<6:return
    required=set(flags.findall(s))
    latin=set(re.findall('[a-z0-9]+',s))-{'mac','macos'}
    results=[]
    for k,val in top:
        if val<top[0][1]*.4:break
        best=0
        for p, in db.execute("select p from examples82 where k=?",(k,)):
            if any(x not in p for x in required) or set(re.findall('[a-z0-9]+',p))-{'mac','macos'}!=latin:continue
            w=words(p)
            common=w&g
            if len(common)<3 or not any(len(x)>=2 for x in common):continue
            score=2*len(common)/(len(g)+len(w))
            best=max(score,best)
        if best:results.append((best*.62+.38*val/top[0][1],k,best,val))
    if not results:return
    results.sort(reverse=True)
    score,k,similarity,power=results[0]
    if score<.65 or power<.84*top[0][1] or similarity<.42:return
    if len(results)>1 and score-results[1][0]<.105:return
    if len(top)>1 and top[1][1]>.80*top[0][1] and similarity<.76:return
    return k
