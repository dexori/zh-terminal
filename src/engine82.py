import os,re,sys,sqlite3,hashlib,json,stat,unicodedata
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from personal82 import phrase,permitted,number,N,IDENT,render,shapes
from learn import key8,norm8
DIR=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(DIR,'catalog82.json'),encoding='utf8') as fp:CAT=json.load(fp)
STATIC={c for title,c in CAT.values()}
from learn import START8,END8
def key(q):
    # Preserve path qualifiers, punctuation in package names and range constraints.
    s=norm8(q)
    if not permitted(q) or len(s)>74:return ''
    if re.search('[a-zA-Z0-9_+.\-] +[a-zA-Z0-9_+.\-]',q) and not re.search(r'(?i)brew +[a-z]',q):return ''
    return key8(q) or END8.sub('',START8.sub('',s))
def canon(q):
    s=phrase(q)
    s=re.sub('^(?:判断|怎么判断|能查一下|想统计一下|想查一下|有没有办法查|想问问|我想查查|我这边|我电脑上|这台电脑上|这台mac上|这电脑上|我这台电脑|这台mac|这台电脑|这台机器|本机上|系统里面|系统里|电脑上|给我列出|我这儿|麻烦查查|告诉我一下|能不能看到|我想看下|能看下|看一下|看看|目前|现在|把)+','',s)
    s=re.sub('(?:咋看|是什么情况|怎么样了|怎么样|如何了|如何|怎么回事|啥情况|情况如何|是啥|是什么|具体情况|什么情况|怎么看到|能告诉我|能列出来|列给我|显示出来|查出来|看下|看看|说一下|给我|列个表|报一下|现在|目前|详情吧)+$','',s)
    for a,b in [('主机名称','主机名'),('处理器','cpu'),('node.js','node'),('nodejs','node'),('homebrew','brew'),('互联网协议','ip'),('电池剩余电量','剩余电量'),('目录底下','目录下'),('硬盘','磁盘'),('正在运行中','正在运行'),('有哪几个','有哪些'),('有哪一些','有哪些'),('都有什么','有哪些'),('都有啥','有哪些'),('都有哪些','有哪些'),('有些什么','有哪些'),('有哪些','列表'),('一览表','列表'),('明细表','列表'),('清单','列表'),('列表列表','列表'),('代号','标识'),('统计一下','统计'),('目前','当前'),('这会儿','当前'),('此刻','当前'),('现在','当前'),('多少个','数量'),('有几条','数量'),('数量量','数量'),('用了多少空间','占用空间'),('占了多大空间','占用空间')]:
        s=s.replace(a,b)
    return s
def keys(q):
    a=canon(q)
    yield a
    if a.startswith('列表'):yield a[2:]+'列表'
    if a.endswith('列表'):yield '列表'+a[:-2]
    if a.startswith('当前') and len(a)>4:yield a[2:]
    if a.startswith('本机') and len(a)>4:yield a[2:]
    if a.startswith('统计') and a.endswith('数量'):yield a[2:]
    if a.startswith('列表') and len(a)>4:yield a[2:]
    if a.endswith('列表') and len(a)>4:yield a[:-2]
    if a.startswith('仓库') and len(a)>4:yield 'git'+a[2:]
    if a.startswith('git') and len(a)>5:yield '仓库'+a[3:]
def approved(k,arg):
    if k in CAT and not arg:return CAT[k]
    if k in PKG and re.fullmatch('[a-zA-Z][a-zA-Z0-9_+.-]{0,48}',arg):return '工具与包查询',PKG[k]+arg
    if k.endswith('_count') and k[:-6] in FILES:
        pair=approved(k[:-6],arg)
        return (pair[0],pair[1]+ENDS['count']) if pair else None
    if k in FILES and re.fullmatch('[a-z][a-z0-9_]{0,12}',arg):
        scope,op=FILES[k]
        root=ROOTS[scope]
        group={'word':['doc','docx','docm'],'excel':['xls','xlsx','xlsm'],'powerpoint':['ppt','pptx','pptm'],'step':['step','stp'],'ppt':['ppt','pptx','pptm']}.get(arg)
        test="-iname '*."+arg+"'"
        if group:test=r"\( "+" -o ".join("-iname '*."+a+"'" for a in group)+r" \)"
        base='find '+root+' -type f '+test
        return '按类型查询',base+ENDS[op]
    if k in HISTORY and re.fullmatch('[1-9][0-9]{0,3}',arg):
        return '提交历史','git --no-pager log -'+arg+' '+HISTORY[k]
    return None
PKG={'tool':'whence -p -- ','toolall':'whence -pa -- ','deps':'brew deps ','tree':'brew deps --tree ','dependents':'brew uses --installed ','package':'brew info ','prefix':'brew --prefix ','pkgver':'brew list --versions ','pkgfiles':'brew list --verbose ','pipdetail':'python3 -m pip show ','pipfiles':'python3 -m pip show -f ','npmdetail':'npm list --offline --ignore-scripts --depth=0 '}
ROOTS={'当前目录':'.','本层':'. -maxdepth 1','桌面':'~/Desktop','文稿目录':'~/Documents','下载目录':'~/Downloads'}
ENDS={'list':'','count':r" -print0 | tr -cd '\000' | wc -c",'empty':' -size 0c','nonempty':' ! -size 0c','today':' -mtime -1d','week':' -mtime -7d','month':' -mtime +30d','big':' -size +100M','small':' -size -1048576c'}
FILES={'f'+str(i)+'_'+op:(scope,op) for i,scope in enumerate(ROOTS) for op in ENDS}
HISTORY={'hlog':'--oneline','title':'--format=%s','author':'--format=%an','time':'--format=%ci','hash':'--format=%H','summary':'--stat','merge':'--merges --oneline','nomerge':'--no-merges --oneline','graph':'--graph --oneline','changed':'--name-only --oneline'}
def dynamic(q):
    s=re.sub(r'\s+','',q).rstrip('？?。！呢呀吗吧')
    s=re.sub('^(?:(?:帮我|请问|请你|请|告诉我|麻烦你|麻烦|能不能|我想知道|我想|替我|怎么|能查一下|查一下|看一下|查询|查看|列出|看下|查下|查查|看看|瞅瞅|显示|查|看))+','',s)
    low=s.lower().replace('homebrew','brew')
    # Parse complete location, predicate and count in either order.
    m=re.fullmatch(r'(?:只|仅)?(统计一下|统计|数一下|数一数|查找|找一下|列一下|搜一下|找出|找|搜)?(?:在)?(当前目录|当前文件夹|本层|这一层|桌面|文稿目录|文稿文件夹|下载目录|下载文件夹)(?:下面|里|下|中|上)?的?(?:一共|总共|都)?(有哪些|有什么|有啥|有几个|有多少个?|所有|全部)?(非空|空|大小为零|最近一天修改过|最近七天修改过|最近7天修改过|七天内更新|大于100mb?|小于1mb?)?的?(?:扩展名为|后缀为)?[.]?([a-z][a-z0-9_]{0,12})文件(?:的)?(有哪些|都有啥|有几个|有多少个?|数量|总数|个数)?',low)
    if m:
        verb,scope,before,filt,ext,after=m.groups()
        count=bool(re.search('统计|数一|几个|多少|数量|总数|个数',(verb or '')+(before or '')+(after or '')))
        i={'当前目录':0,'当前文件夹':0,'本层':1,'这一层':1,'桌面':2,'文稿目录':3,'文稿文件夹':3,'下载目录':4,'下载文件夹':4}[scope]
        if ext in ('python','shell','office','cad','mac','windows','linux','node','git','javascript'):return
        if count and (before in ('有哪些','有什么','有啥') or after in ('有哪些','都有啥')):return
        op={'非空':'nonempty','空':'empty','大小为零':'empty','最近一天修改过':'today','最近七天修改过':'week','最近7天修改过':'week','七天内更新':'week','大于100m':'big','大于100mb':'big','小于1m':'small','小于1mb':'small'}.get(filt,'list')
        return 'f%d_'%i+op+('_count' if count else ''),ext

    m=re.fullmatch('(?:我装的|本机的?|系统的?|当前的?)?([a-zA-Z][a-zA-Z0-9_+.-]{0,47})(?:这个工具|这个程序|这个命令|命令|程序|可执行文件)?(?:的)?(?:装在|安装在|放在|在|路径在|安装路径在)(?:哪儿|哪里|哪|什么位置|什么地方|哪个目录|哪个路径)',s)
    if m:
        tool=m[1];tool={'node.js':'node','nodejs':'node','homebrew':'brew'}.get(tool.lower(),tool)
        return 'tool',tool
    m=re.fullmatch(r'(?:git|仓库|当前分支|这个仓库|代码仓库|项目)?的?(?:最近|最新|最后|前)'+N.join(['(',')'])+r'(?:个|条|次|笔)?(?:git)?(非合并|合并)?提交(?:记录|历史|日志)?(?:的)?(都有啥|有哪些|是什么|简要信息|标题|说明标题|提交人|作者|时间|日期和时间|哈希|改动统计|关系图|改动文件)?',low)
    if m and number(m[1]) and not (m[2] and m[3]):
        return {'合并':'merge','非合并':'nomerge','标题':'title','说明标题':'title','提交人':'author','作者':'author','时间':'time','日期和时间':'time','哈希':'hash','改动统计':'summary','关系图':'graph','改动文件':'changed'}.get(m[2] or m[3],'hlog'),str(number(m[1]))
    m=re.fullmatch(r'(?:用)?(?:brew|homebrew)(?:里的|中|里|包)?('+IDENT+')(?:的)?(版本号|装了哪个版本|已安装版本|有哪些文件|文件列表|装在哪里|安装前缀|安装目录|安装路径|依赖树|依赖项|依赖了什么|依赖|详情|详细信息|信息)',s,re.I)
    if m:return {'版本号':'pkgver','装了哪个版本':'pkgver','已安装版本':'pkgver','有哪些文件':'pkgfiles','文件列表':'pkgfiles','装在哪里':'prefix','安装路径':'prefix','安装目录':'prefix','安装前缀':'prefix','依赖树':'tree','依赖项':'deps','依赖了什么':'deps','依赖':'deps'}.get(m[2],'package'),m[1]
    m=re.fullmatch(r'(?:只想看|只看|只要|仅列出|只列出)?(?:当前目录下?|这层|这个目录|这里|这一层|本层)(?:里|下面|中|下)?的?(?:直属|直接|第一层|本层|这层|这一层)?(?:子目录|子文件夹)(?:有哪些)?(?:，?怎么查)?',low)
    if m and re.search('只|仅|一层|本层|直属|直接|这层',low):return 'currentdirs',''
    if re.fullmatch(r'(?:系统|机器|电脑|mac)?(?:有没有报|有无|有|的)?内存压力(?:如何|大吗|多少|多大|怎么样|情况|高不高)?',low):return 'pressure',''
    if re.fullmatch(r'(?:想)?(?:统计一下|统计|数一数|算一下)?(?:系统|当前|现在|电脑上|一共|总共)*(?:正在运行的|运行着|跑着|跑了|有)?(?:多少个?|几个|几条)进程',low):return 'procnum',''
def dbread(path):
    for p in [path,os.path.dirname(path)]:
        info=os.lstat(p)
        if info.st_uid!=os.getuid() or info.st_mode&0o077 or (not stat.S_ISREG(info.st_mode) if p==path else not stat.S_ISDIR(info.st_mode)):raise ValueError('permissions')
    db=sqlite3.connect('file:'+path.replace('%','%25').replace('?','%3f').replace('#','%23')+'?mode=ro',uri=True,timeout=.08)
    db.execute('pragma trusted_schema=OFF')
    return db
def choose(db,q,scope,personal_only=False):
    if not permitted(q) or re.search(r'(?i)(?:并把|还要|只需|不要|不含|除外|除了|暂时别|别再|先别|不必|不许|但不|不用|还得)',q):return ''
    if not db.execute("select 1 from rsi_pack where id='gpt78' and enabled=1").fetchone():return ''
    plans={}
    denied=False
    for p,f,n in shapes(q):
        for sid,body,good,on in db.execute("select id,body,good,enabled from skill where scope=? and kind='transfer82' and phrase=?",(scope,p)):
            denied=True
            if on and good>0:
                cmd=render(p,body,f,n,STATIC)
                if cmd:plans[cmd]=(sid,good)
    if len(plans)==1:
        cmd,(sid,good)=next(iter(plans.items()))
        return 'MEM '+str(sid)+'\t'+cmd+'\t本机迁移 #'+str(sid)+' · 成功 '+str(good)+' 次'
    if denied:return 'HOLD'
    if personal_only:return ''
    if db.execute('select 1 from rejected where scope=? and phrase=?',(scope,phrase(q))).fetchone():return 'HOLD'
    if db.execute("select 1 from skill where scope=? and kind in ('exact','slot','alias') limit 1",(scope,)).fetchone():
        for p, in db.execute("select phrase from skill where scope=? and kind in ('exact','slot','alias')",(scope,)):
            if phrase(q)==phrase(p):return ''
            if '{x}' in p:
                a,_,b=phrase(p).partition('{x}')
                if phrase(q).startswith(a) and phrase(q).endswith(b):return ''
    # Resolve the operands directly. A corpus match must identify one approved action.
    item=db.execute('select k,arg from atlas82 where phrase=?',(key(q),)).fetchone()
    if not item and key(q):item=dynamic(q)
    if not item and key(q):
        raw=key(q)
        hits=set()
        for m in re.finditer(r'[a-z][a-z0-9_.+-]{0,47}',raw):
            stub=raw[:m.start()]+'{arg}'+raw[m.end():]
            row=db.execute('select k from forms82 where form=?',(stub,)).fetchone()
            if row and row[0] and approved(row[0],m[0]):
                if row[0] in FILES and m[0] in ('word','excel','powerpoint','python','javascript','java源','cad','office','video','image'):continue
                hits.add((row[0],m[0]))
        if len(hits)==1:item=next(iter(hits))
    if not item and key(q):
        for form in keys(q):
            if len(form)<3:continue
            row=db.execute('select k from anchor82 where form=?',(form,)).fetchone()
            if row:
                if not row[0]:return ''
                item=(row[0],'');break
    if not item and key8(q) and not re.search('^(?:开|启动|运行|帮我开|能不能开|安装|装|切到|打开|进入|转到|去到|创建|生成|下载)',key8(q)) and not db.execute("select 1 from e8 where phrase=?",(key8(q),)).fetchone():
        from rank82 import rank
        k=rank(db,q,canon)
        if k:item=(k,'')
    if not item:return ''
    k,arg=item
    if db.execute('select count(*) from e8_fail where k=?',(k,)).fetchone()[0]>=2:return ''
    pair=approved(k,arg)
    if not pair:return ''
    title,cmd=pair
    return 'ATLAS '+title+'\t'+cmd
def local(path,q,personal_only=False):
    scope=hashlib.sha256((os.getcwd()+'\0'+os.environ.get('PATH','')+'\0'+os.environ.get('CONDA_PREFIX','')).encode()).hexdigest()[:24]
    try:
        db=dbread(path)
        db.execute('begin')
        return choose(db,q,scope,personal_only)
    except (ValueError,OSError,sqlite3.Error):return ''
