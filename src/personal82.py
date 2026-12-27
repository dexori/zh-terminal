"""A first successful run can teach a new expression. Only a validated query plan is portable."""
import re,os
# These values are produced by a local compiler, never by decoding arbitrary model responses.
N=r'(?:[1-9][0-9]{0,3}|[一二两三四五六七八九十]{1,3})'
IDENT=r'[a-zA-Z][a-zA-Z0-9_+.-]{0,47}'
FILE=r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,65}\.[A-Za-z0-9]{1,10}'
DENY=r'删除|清除|清理|清空|清掉|重装|安装(?!在|了|前缀|位置|路径|目录|过|的)|卸载|关掉|停止|重启|杀掉|终止|重置|覆盖|备份到|下载(?!目录|文件夹)|上传|写入|保存|复制|导出|移动|更换|设置成|修改为|改成|改掉|忽略|执行|运行一下|运行程序|取消|不要|禁止|不用|别给|不看|不查|不想|不显示|别查|别看|不需要|无需|不允许|别帮|排除|除了|另外|然后|并且|同时|接着|顺便|账号密码|凭据|密钥|令牌|私钥|密码|token|secret|password|cookie|bearer|auth|api.?key|[0-9]{9,}|[A-Za-z0-9_=-]{28,}'
def number(value):
    if value.isascii():return int(value) if value.isdigit() else 0
    d=dict(zip('一二三四五六七八九两',[1,2,3,4,5,6,7,8,9,2]))
    if value in d:return d[value]
    a,sep,b=value.partition('十')
    if sep and (not a or a in d) and (not b or b in d):return d.get(a,1)*10+d.get(b,0)
    return 0
def permitted(q):
    return (2<=len(q)<=96 and re.fullmatch('[一-鿿A-Za-z0-9_. +?？！，。,-]+',q) and re.search('[一-鿿]',q)
            and not re.search(DENY,q,re.I) and not re.search('[0-9] +[0-9]',q))
def phrase(q):
    t=re.sub('[ ，,。！？?]','',q).lower()
    t=re.sub('^(?:(?:能不能|可不可以|我想知道|我想看看|我想|我需要|我得|能否|帮忙|帮我|给我|请问|请你|请|替我|劳驾|麻烦你|麻烦|你帮我|我想问下|能帮我|想了解|想知道|告诉我|查一查|看一看|瞅一眼|看一下|查一下|查询一下|查看一下|看看|查查|瞅瞅|查下|看下|查找|查看|查询|检查|显示|列出来|列一下|列出|找一下|找出|怎么查|如何查|怎么查看|怎么|查|看))+','',t)
    t=re.sub('(?:给我看看|列出来|列一下|显示一下|查一下|看一下|怎么查|怎么看|能查吗|可以吗|行吗|好不好|吗|呀|啊|吧|呢|呗)+$','',t)
    for pat,rep in [('最近|最新|最后','最近'),('有多少个|有多少条|多少个|几个|多少条|总共有多少|有多少|总数|个数','数量'),('文件夹','目录'),('工作路径','工作目录'),('哪个位置|装在什么地方|装在哪里|放在哪儿|在哪里|放在哪|在哪儿|在哪|位置','路径'),('版本号','版本'),('代码仓库|代码库','仓库'),('进程号','pid'),('提交记录|提交历史|commit记录','提交'),('逻辑核心|逻辑内核','逻辑核心'),('上次启动|最近开机','上次开机')]:
        t=re.sub(pat,rep,t)
    t=re.sub(r'(?<=\d)(?:条|笔|次|个)(?=(?:git)?提交)','次',t)
    t=t.replace('的','')
    if '{file}' in t:
        t=re.sub(r'(?:文件)?\{file\}(?:文件)?(?:里面|中|里)?','{file}',t)
        t=re.sub(r'(?:末尾|尾部|末|后|最末)(?=\{n\}行)','最近',t)
        t=re.sub(r'(?:开头|头部|最前|起始)(?=\{n\}行)','前',t)
        t=re.sub(r'^((?:最近|前)\{n\}行)\{file\}$',r'{file}\1',t)
        t=re.sub('(?:字节数量|有多少字节|多少字节)','字节数',t)
    if '{n}次' in t:
        t=re.sub('(?:git)?提交(?:都有啥|有哪些|都有什么|记录|列表)?$','提交',t)
    return t
def shapes(q):
    if not permitted(q):return []
    results=[(phrase(q),'','')]
    # Every slot must be present in the new request. Never carry a previous operand forward.
    files=list(re.finditer(r'(?<![A-Za-z0-9_.-])'+FILE+r'(?![A-Za-z0-9_.-])',q))
    nums=list(re.finditer(r'(?<![0-9a-zA-Z_.-])('+N+r')(?= *(?:个|名|条|笔|次|行|天|分钟|小时|份|项|提交|号|端口))',q))
    if len(files)==1:
        f=files[0]
        results.append((phrase(q[:f.start()]+'{file}'+q[f.end():]),f[0],''))
    if len(nums)==1 and number(nums[0][0]):
        n=nums[0]
        t=q[:n.start()]+'{n}'+q[n.end():]
        t=re.sub(r'(\{n\}) *(?:条|笔|次|个)? *(?=(?:git)?提交)',r'\1次',t,flags=re.I)
        results.append((phrase(t),'',str(number(n[0]))))
        if len(files)==1 and files[0][0] in t:results.append((phrase(t.replace(files[0][0],'{file}')),files[0][0],str(number(n[0]))))
    # A bare program name can only be rebound as data after whence/which.
    tokens=list(re.finditer(r'(?<![a-zA-Z0-9_+.-])'+IDENT+r'(?![a-zA-Z0-9_+.-])',q))
    if len(tokens)>1 and tokens[0][0].lower() in ('brew','homebrew','pip','npm'):
        tokens=tokens[1:]
    if len(tokens)==1 and not files:
        f=tokens[0]; results.append((phrase(q[:f.start()]+'{tool}'+q[f.end():]),f[0],''))
    return [(p,f,n) for p,f,n in results if len(p)>=2 and re.search('[一-鿿a-z]{2}',re.sub(r'\{.*?\}','',p))]
def approved(body,cat):
    if body in cat:return True
    return any(re.fullmatch(pattern,body) for pattern in (
        r'(?:brew (?:deps |deps --tree |info |--prefix |list --versions |list --verbose |uses --installed )|python3 -m pip show (?:-f )?|pip3? show (?:-f )?)\{tool\}',
        r'(?:which |whence -p -- |command -v )\{tool\}',
        r'(?:head|tail) -n \{n\} (?:\./)?\{file\}',
        r'(?:wc -[clwm]|stat(?: -f %z)?|file|du -[hk]|ls -l[h]?|mdls(?: -name kMDItem[A-Za-z]+)?|sips -g pixelWidth -g pixelHeight|afinfo) (?:\./)?\{file\}',
        r'git (?:--no-pager )?log (?:-\{n\}|-n \{n\}|--max-count=\{n\})(?: (?:--stat|--oneline|--decorate|--graph|--merges|--no-merges|--name-only|--format=%[hsHai]|--pretty=oneline)){0,4}',
        r'git (?:--no-pager )?(?:shortlog -sn HEAD|status(?: --short)?(?: --branch)?|branch (?:-a|-r|--merged|--no-merged)|diff (?:--name-status|--name-only|--stat|--shortstat)|rev-parse (?:--short )?HEAD|log -1 --format=%[hsHai])',
        r'(?:ps (?:-A|-e) -o pid=|git ls-files|git branch --list) \| wc -l',
        r'(?:python[23]?|pip[3]?|git|node|npm|ruby|cargo|rustc|swift|clang|zsh|go|cmake|brew|conda|uv|yarn|pnpm|docker|podman|code|codex|ffmpeg) (?:--version|-version|version)',
        r'(?:uptime|sw_vers|uname -[amrs]|df -[hkH]|ls -[laAFGhdinrRStTuU1]{1,10}|xcode-select -p|memory_pressure -Q|id -[ugG]n?|locale|whoami|pwd|date|vm_stat|ps -A|pmset -g batt|brew list --versions|brew leaves|python3? -m pip list|conda env list|conda info --envs|printenv (?:LANG|SHELL|TERM|PATH|HOME))',
        r'find \. (?:-mindepth 1 )?-maxdepth 1 -type [df](?: -print)?(?: \| wc -l)?',
        r'find \. -type f -mtime [+-]\{n\}d?(?: -print)?',
        r'ps -axo (?:%cpu|rss),pid,comm \| sort -nr \| head -n \{n\}',
        r'ping -c [1-5] (?:localhost|127\.0\.0\.1)',
        r"/?usr/bin/log show --last \{n\}[mhd](?: --style compact)?"
    ))
def plan(q,c,cat):
    if not permitted(q) or not c or len(c)>400 or re.search(r'[\x00-\x1f\x7f]',c):return
    for p,f,n in reversed(shapes(q)):
        b=c
        if f:
            if not b.endswith(' '+f) and not b.endswith(' ./'+f):continue
            b=b[:-len(f)]+('{tool}' if '{tool}' in p else '{file}')
        if n:
            b,times=re.subn(r'(?<![a-zA-Z0-9_])'+n+r'(?![0-9])','{n}',b)
            if times!=1:continue
        if not approved(b,cat) or '{file}' in b and re.search(r'(?i)(?:^|[.])(?:env|pem|key|p12|pfx|kdbx|credentials|passwd)(?:[.]|$)',f):continue
        if set(re.findall(r'\{(?:file|n|tool)\}',p))!=set(re.findall(r'\{(?:file|n|tool)\}',b)):continue
        if not f and re.search(FILE,q) and 'node.js' not in q.lower():continue
        if not n and re.search('[0-9]',q) and re.search(r'[0-9] *(?:次|条|行|天|名|笔|小时|分钟|个|端口)',q):continue
        return p,b
def render(p,b,f,n,cat):
    if not approved(b,cat):return
    if any((t in p)!=(t in b) for t in ('{file}','{tool}','{n}')):return
    if '{file}' in p:
        if not re.fullmatch(FILE,f) or re.search(r'(?i)(?:^|[.])(?:env|pem|key|p12|pfx|kdbx|credentials|passwd)(?:[.]|$)',f) or not os.path.isfile(f) or os.path.islink(f):return
        b=b.replace('{file}',f)
    if '{tool}' in p:
        if not re.fullmatch(IDENT,f):return
        b=b.replace('{tool}',f)
    if '{n}' in p:
        if not re.fullmatch('[1-9][0-9]{0,3}',n):return
        b=b.replace('{n}',n)
    return b
def learn(db,scope,q,cmd,rc,edited,sid,previous,origin,now,cat):
    if origin not in ('cloud','fix','learned','rsi','trained','atlas'):return False
    sid=int(sid)
    with db:
        db.execute('BEGIN IMMEDIATE')
        prior=db.execute("select id,phrase,body from skill where id=? and scope=? and kind='transfer82'",(sid,scope)).fetchone()
        if prior and (rc or edited):
            db.execute('update skill set enabled=0,bad=bad+1 where id=?',(sid,))
        if not permitted(q):return bool(prior)
        if (rc or edited) and origin=='atlas':
            db.execute('insert or ignore into rejected(scope,phrase) values(?,?)',(scope,phrase(q)))
        if rc:return bool(prior)
        if prior and not edited:
            if cmd!=previous or not any(p==prior[1] and render(p,prior[2],f,n,cat)==cmd for p,f,n in shapes(q)):return True
            db.execute('update skill set good=good+1,updated=? where id=?',(now,sid))
            return True
        if edited and sid and not prior:return False
        if not edited and origin not in ('cloud','fix'):return False
        pair=plan(q,cmd,cat)
        if not pair:return bool(prior)
        # The marker skips the second lookup on ordinary built-in shortcuts.
        # No private fields are written here.
        root=os.path.dirname(db.execute("pragma database_list").fetchone()[2])
        if root:
            try:os.close(os.open(os.path.join(root,'has-transfer82'),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600))
            except OSError:pass
        p,b=pair
        db.execute("update skill set enabled=0 where kind='transfer82' and scope=? and phrase=? and body!=?",(scope,p,b))
        db.execute("""insert into skill(scope,kind,phrase,body,good,updated) values(?,'transfer82',?,?,1,?)
              on conflict(scope,kind,phrase,body) do update set good=good+1,updated=excluded.updated""",(scope,p,b,now))
        db.execute("delete from skill where kind='transfer82' and scope=? and id in (select id from skill where kind='transfer82' and scope=? order by updated desc,id desc limit -1 offset 512)",(scope,scope))
        return True
