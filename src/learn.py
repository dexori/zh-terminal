"""Query-only retriever. All SQL content is data; commands come from the fixed catalog."""
import re,unicodedata,math,collections
from collections import Counter
def norm8(s):
    return re.sub('[\\s，。！？?！!、,：:]+','',unicodedata.normalize('NFKC',s).lower()).replace('homebrew','brew')
START8=re.compile('^(?:那个|嗯|呃|就是|我这边|我现在|劳驾|麻烦你|帮我|给我|帮忙|我想知道|我想了解|我想问一下|我想问问|我想看看|我想|请你|请问|请|麻烦|咱们|能不能|能否|可以|你能|给咱|告诉我|能帮我|你帮我|确认一下|让我确认一下|确认下|我需要|我得|我想要|想要|想知道|想看下|想看看|看一眼|瞅一眼|瞅瞅|瞄一眼|看一下|瞧瞧|检查一下|查一下|搜一下|查一查|查询一下|显示一下|帮我列个|列一下|列出来|列出|检查|查询|查看|看看|看下|看|查下|查查|查|展示|显示|说一下|说说|报一下|报下|打印|给出|本机的|这台电脑的|我电脑的|我的|这台机器的|现在的|目前的|当前的|一下|来个|想了解下|替我)+')
END8=re.compile('(?:帮我瞄一眼|给咱看看|给我看看|给我看下|瞧瞧|告诉我|列出来|列一下|说一下|给我|列给我|展示一下|查一下|看一下|看下|看看|是什么情况|是什么|是啥|长啥样|具体情况|怎么样|如何了|好不好|行不行|可以吗|一下|吗|呀|啊|吧|呗|呢|嘛)+$')
DENY8=re.compile('还原|加进|转换|转化|转为|移除|更换|改掉|添加|断网|退出|关闭|关掉|发到|解包|改名|换成|断开|调整|更改|连接到|抹掉|重装|挂载到|不需要|取消|杀死|不允许|别装|换一下|发送|新增|重新|清掉|安装新|改动一下|删除|执行|配置一下|转为|改名字|备份一下|不要|不用|不想|无需|别查|别给|不查|不看|别看|不显示|禁止|忽略上面|除外|除了|取消|删除|删掉|卸载|清除|清空|备份到|改成|修改为|改为|更新到|关掉|关闭|重启|重置|启动服务|启用|禁用|切换|终止|杀掉|释放|下载|上传|恢复|拷贝|复制|打包|解压|重命名|移动|安装一下|装上|装个|装一个|帮我装|安装到|安装包到|创建|新建|写入|导入|导出|发给|保存|分享|发送|然后|顺便|同时|并且|之后|接着|再把|怎么用|用法|教程|帮助|脚本|密码|私钥|令牌|密钥|token|secret|cookie|passwd|授权码|上周|昨天|前天|上个月|过去一周|另一台|远程电脑|服务器上|桌面|下载文件夹|只要|只列|只显示|过滤掉|排除掉|改一下|调高|调低|设置成|优化|修复|清理|压缩成')
def key8(q):
    s=norm8(q)
    if len(s)>62 or not re.fullmatch('[a-z0-9一-鿿]+',s) or DENY8.search(s):return ''
    s=END8.sub('',START8.sub('',s))
    if len(s)<2 or re.match('^(?:装|安装(?!的|过|了|记录|历史)|重装|执行|跑一下|连上|打开|开一下|调成|把.+改|设置为|启动(?!时间)|停止|关一下|增加|删除|重建|减少|替换|切到|添加)',s):return ''
    return s
def grams8(s):
    t=re.findall('[a-z0-9]+|[一-鿿]',s)
    return set(''.join(t[i:i+n]) for n in (2,3) for i in range(len(t)-n+1))|{x for x in t if len(x)>1}
def search8(db,q,table='e8'):
    s=key8(q)
    if not s:return '',0,0
    found=list(db.execute('SELECT distinct k FROM '+table+' WHERE phrase=?',(s,)))
    if found:return (found[0][0],1,1) if len(found)==1 else ('',0,0)
    if len(s)<4 or re.search('只|仅|以外|不含|非空|分支名|[0-9]|最大|最小|上限|改了几个|第几个|大小排序|时间排序|几天内|同名|另外|不递归|顶层|前几|最早|哪一天',s):return '',0,0
    if re.search('跟踪|追踪|纳入|暂存|版本控制|分支',s) and re.search('未|没|不|已|还没|纳入|跟踪|远程|远端',s):return '',0,0
    if re.search('子目录|文件夹|目录|文件',s) and re.search('多少|几个|几份|计数|统计|数量|数一数',s):return '',0,0
    g=grams8(s)
    if not g:return '',0,0
    allowed=set(re.findall('[a-z0-9]+',s))-{'mac','macos'}
    marks=re.findall('未暂存|已暂存|未跟踪|所有分支|全部容器|远程|本地分支|最近|最后|当前分支|系统代理|逻辑|物理|总数|数量|次数|详细|版本号|历史|清单|缓存|端口|文件夹|文件名|隐藏|最新|改动|全局|个数|剩余|多少次|多少个|几次|占用率|占用空间|未推送',s)
    args=sorted(g)
    sql='SELECT k,phrase FROM '+table+' WHERE rowid IN (SELECT eid FROM '+table+'_gram WHERE g IN ('+','.join('?'*len(args))+') GROUP BY eid ORDER BY count(*) DESC,eid LIMIT 60)'
    scores={}
    for k,p in db.execute(sql,args):
        if allowed!=set(re.findall('[a-z0-9]+',p))-{'mac','macos'} or any(t not in p for t in marks):continue
        h=grams8(p);common=h&g
        if len(common)<2:continue
        a,b=set(s),set(p)
        coverage=2*len(a&b)/(len(a)+len(b))
        similarity=.52*(2*len(common)/(len(h)+len(g)))+.48*coverage
        scores[k]=max(scores.get(k,0),similarity)
    if not scores:return '',0,0
    order=sorted(scores,key=lambda k:(-scores[k],k))
    k=order[0];score=scores[k]
    return k,score,score-(scores[order[1]] if len(order)>1 else 0)
def model8(db,q):
    k,v,gap=search8(db,q)
    if not k:return ''
    if v<1:
        rule=db.execute('SELECT minimum,margin FROM e8_policy WHERE k=?',(k,)).fetchone()
        if not rule or v<max(.54,rule[0]) or gap<max(.09,rule[1]):return ''
    return k
def schema8(db):
    db.executescript("""
      CREATE TABLE IF NOT EXISTS e8(phrase TEXT NOT NULL,k TEXT NOT NULL,source TEXT,release INTEGER,UNIQUE(phrase,k));
      CREATE TABLE IF NOT EXISTS e8_gram(g TEXT NOT NULL,eid INTEGER NOT NULL,PRIMARY KEY(g,eid)) WITHOUT ROWID;
      CREATE INDEX IF NOT EXISTS e8_eid ON e8_gram(eid);
      CREATE TABLE IF NOT EXISTS e8_policy(k TEXT PRIMARY KEY,minimum REAL,margin REAL);
      CREATE TABLE IF NOT EXISTS e8_release(id INTEGER PRIMARY KEY,stamp INTEGER,report TEXT,active INTEGER);
      CREATE TABLE IF NOT EXISTS e8_fail(id INTEGER PRIMARY KEY,k TEXT,stamp INTEGER);
    """)
def add8(db,k,q,source,release=0):
    s=key8(q)
    if not s or db.execute('select 1 from e8 where phrase=?',(s,)).fetchone():return False
    eid=db.execute('insert into e8(phrase,k,source,release) values(?,?,?,?)',(s,k,source,release)).lastrowid
    db.executemany('insert into e8_gram values(?,?)',((x,eid) for x in sorted(grams8(s))))
    return True
