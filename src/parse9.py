"""Compose only complete requests. Unknown constraints cannot fall through to a simpler report."""
import os,re,sqlite3
from spec9 import *
from personal82 import number,N
def norm(q):
    return re.sub('[ ，、,？?！。!]','',q).lower()
def strip(q):
    return re.sub(r'^(?:嗯|呃|就是|麻烦|请|帮我|你帮我|劳驾|麻烦你|可以|能否|能不能|给我|我想知道|我想|想看|看看|查看|看一下|查查|查一下|帮忙|我需要|显示|告诉我|怎么|如何|请问|帮我把|把|将|查下|看下|查询|一下)+','',q).rstrip('吗呢啊呀吧呗')
def index(s):
    db=sqlite3.connect('file:'+HERE+'/topics9.db?mode=ro&immutable=1',uri=True)
    try:
        db.execute('pragma trusted_schema=off')
        return db.execute('select domain,obj,cond,view from topic where id=(select id from example where q=?)',(s,)).fetchone()
    finally:db.close()
def take(s,table,default=None):
    best=('',default)
    for k,terms in table.items():
        for t in terms:
            if len(t)>len(best[0]) and t.lower() in s:best=t.lower(),k
    return best[1],s.replace(best[0],'',1) if best[0] else s
def clean(s):
    return re.sub('含子目录|包括子目录|包含子目录|和子目录|及子目录|和子文件夹|连同子目录|包括子文件夹|递归|分别|所有|全部|整个|具体|一共|总共|总计|一下|帮我|显示|列出来|找出来|列出|看看|看下|查一下|算一下|算算|找找|找一下|找出|查找|搜索|统计|汇总|一下|需要|帮忙|给我|列个|文件夹里|里面|下面|有哪几个|[的里中下上在把将从给都有出请找看查了]','',s)
def product(q):
    s=strip(norm(q))
    if not s or len(s)>92:return
    exact=index(s)
    if exact and valid(*exact):return (*exact,'here',10)
    s=re.sub(r'(?:(?:最近|近|过去)(?:一周|7天|七天)|(?:一周|7天|七天)内)内?','最近7天',s)
    s=s.replace('按月分组','按月').replace('按月份','按月').replace('按年分组','按年').replace('按年份','按年').replace('按作者分组','按作者')
    root='here';n=10
    if '提交' in s or 'commit' in s:
        d='git'
        if 'git' not in s and '分支' not in s and '仓库' not in s and '提交' not in s:return
        s=s.replace('commit','提交').replace('这条分支','当前分支').replace('这个仓库','仓库')
        obj,s=take(s,GIT,'head')
        s=s.replace('git','').replace('仓库','').replace('当前分支','')
        cond,s=take(s,{'merge':['合并提交','merge提交','合并记录'],'plain':['非合并提交','普通提交','不含合并的提交','非merge提交','排除合并的提交'],'month':['最近30天','近30天','近三十天'],'recent':['最近7天'],'year':['今年','本年度'],'today':['今日','今天'],'roots':['根提交','无父提交'],'firstparent':['第一父链','主线提交','沿第一父节点']},'any')
        more={'months':['按月','每个月','各月','每月'],'years':['按年','每年','每一年'],'days':['按日','按天','每天','按日期'],'hours':['按小时','各时段','按钟点'],'weekdays':['按星期几','按星期','按周几','按礼拜几'],'authors':['按作者','每位作者','每个作者','各作者','按人','每个人'],'committers':['按提交者','各提交者'],'people':['不同作者','不同的作者','多少位作者','多少个作者','作者人数','多少名作者'],'first':['最早的','最早一次','第一条','最早那次','最早是哪次','最早一条','最早的那条'],'last':['最后一次','最后一条','最新一次','最近一次'],'pairs':['每人每月','按作者和月']}
        v,s=take(s,{k:terms+more.get(k,[]) for k,terms in GV.items() if k!='count'})
        if not v and re.search('多少|数量|计数|次数|总数|几次|几条',s):v='count'
        if v:s=re.sub('有多少位|有多少个|多少[个条笔次人位名]?|几[个次条人位名]|多少|提交记录|提交|总数|次数|数量|计数|分布|各自|各|过|分别|分组|算算|一条|一笔|记录|情况|以来|按时间','',s)
    elif '进程' in s and not re.search('端口|打开|结束|终止|杀|关闭|进程号|pid',s):
        d='ps'
        s=s.replace('当前用户的进程','当前用户进程').replace('系统里的所有进程','所有进程').replace('系统的所有进程','所有进程').replace('正在睡眠的进程','休眠进程')
        obj,s=take(s,PS)
        if not obj:return
        cond,s=take(s,PT,'any')
        v,s=take(s,PV)
        if not v:
            if re.search('按用户|每个用户|各用户',s):
                v='userusage' if '内存' in s else 'users'
                s=re.sub('按用户|每个用户|各用户|进程数|分组|数量|个数|各有几个|多少个|多少|计数|内存|合计|常驻|占用','',s)
            elif re.search('内存',s) and re.search('合计|总计|总和|多少|一共|总共|总量',s):
                v='rss';s=re.sub('常驻|内存|合计|总计|总和|多少|一共|总共|总量|占用|使用|加起来|占','',s)
            else:
                m=re.search(r'(cpu|常驻内存|内存)(?:占用率?|使用率?)?(?:最[多高])?的?(?:前)?('+N+')(?:个|名|条)?',s)
                if m:
                    v='cputop' if m[1]=='cpu' else 'memtop';n=number(m[2]);s=s.replace(m[0],'',1)
    else:
        d='files'
        root,s=take(s,ROOTS,'here')
        obj,s=take(s,DOM['files'][0])
        if not obj:return
        s=s.replace('最近7天内','最近7天').replace('修改时间在最近7天','最近7天修改过的')
        filt={k:list(v) for k,v in FT.items()}
        for k,terms in {'week':['最近7天','近七天'],'day':['最近一天','24小时内'],'empty':['空文件','零字节','大小为零','大小是0','为空'],'nonempty':['非空','不是空文件','不为空'],'big':['大于100mb','超过100m'],'small':['小于1mb','小于1m']}.items():filt[k]+=terms
        cond,s=take(s,{k:t for k,t in filt.items() if k!='any'},'any')
        if cond in ('day','week'):s=re.sub('修改过|修改|改过|改动过|有改动|更新过|更新|变动过|改动|动过','',s)
        if '递归' in s and root=='top':return
        v=None
        m=re.search(r'(最大|最小|最占空间|最占地方|体积最大|按大小降序|按大小从大到小|最近修改过?|最新修改过?|最近更新过?|最后修改|最近改过|最新|最早修改|最久没改)(?:的|取|排|选|前|头)*('+N+')(?:个|份|项|名|条)?',s)
        if m:
            n=number(m[2]);v='oldest' if m[1] in ('最早修改','最久没改') else 'smallest' if '最小' in m[1] else 'newest' if re.search('最近|最新|最后',m[1]) else 'largest'
            s=s.replace(m[0],'',1)
        if not v and re.search('按(?:文件)?(?:扩展名|后缀)|各种后缀|各个扩展名|每种后缀|按(?:所在)?(?:目录|文件夹)',s):
            ext=bool(re.search('扩展名|后缀',s));size=bool(re.search('大小|占用|空间|字节',s))
            v=('extsize' if size else 'ext') if ext else ('usage' if size else 'dirs')
            s=re.sub('按文件|按所在|各个|各种|每种|扩展名|后缀名?|文件夹|目录|按|分组|统计|数目|计算|数量|大小|字节|合计|总数|计数|有多少|多少个|几个|各|分别|总|占用空间','',s)
        if not v:
            v,s=take(s,{k:w for k,w in FV.items() if k not in ('count','list')})
        if not v and re.search('总共多大|总计多大|加起来|一共|总共|总大小|总量|总字节|占了?多少|合计|共占',s) and re.search('空间|大小|多大|字节|体积|占用',s):
            v='size';s=re.sub('占了多少|占多少|多少|合起来|加起来|合计|占用|总计|总共|一共|字节|大小|多大|共占|空间|体积|总','',s)
        if not v and re.search('统计|几[个份]|多少|总数|个数|数一数|数下|计数|数一下|数量',s):
            v='count';s=re.sub('数一数|数一下|数下|多少[个份]?|几个|几份|总数|数量|个数|计数','',s)
        if not v and (cond!='any' or root!='here' or re.search('有哪些|列出|找出|清单|列表|都在哪',s)):
            v='list';s=re.sub('有哪些|有啥|都有什么|清单|列表|都在哪|哪些','',s)
        s=s.replace('文件','') if '文件夹' not in s else s
    if not v or not n or clean(s) or not valid(d,obj,cond,v):return
    return d,obj,cond,v,root,n
