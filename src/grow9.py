"""Induce local query programs from observed success, with typed operands and strictly parsed operators."""
import os,re,shlex
from personal82 import FILE,phrase,number,N,permitted
PATH=re.compile(r'(?<![a-zA-Z0-9._+/-])'+FILE+r'(?![a-zA-Z0-9._+/-])')
COUNT=re.compile(r'(?<![a-zA-Z0-9._-])('+N+r')(?= *(?:个|条|行|名|列|项|次|份|位))')
PRIVATE=re.compile(r'(?i)(?:^|[.])(?:env|pem|key|p12|pfx|kdbx|credentials|passwd|ssh|aws|netrc)(?:[.]|$)')
def slots(q):
    if not permitted(q) or re.search('别|禁止|不用|先不|不必|不许|执行|重新|复原|提权|移除|改写|覆盖|写入|清空|启动|发给|再把|之后|并且|顺便|上传|安装|隐私|口令|登录|凭证|验证码|密钥',q):return
    files=list(PATH.finditer(q))
    if len(files)!=1:return
    file=files[0][0]
    if PRIVATE.search(file) or os.path.islink(file) or not os.path.isfile(file):return
    t=PATH.sub('{file}',q)
    ns=list(COUNT.finditer(t))
    if len(ns)>1:return
    n=''
    if ns:
        x=number(ns[0][0])
        if not 1<=x<=9999:return
        n=str(x)
        t=COUNT.sub('{n}',t)
    s=phrase(t)
    s=re.sub(r'(?:这个)?(?:文件)?\{file\}(?:文件)?(?:中|里边|里面|里)?','',s)
    for pat,w in [('从大到小排列|倒序排序|反向排序|逆序排列|从大到小排序|降序排列|降序排序|按降序排|由大到小|从大到小|倒序|逆序','降序'),('按数字大小|按数值大小|按数字|按数值|按照数字|按照数值','数值'),('从小到大排序|正序排列|升序排列|从小到大','升序'),('剔除重复行|去掉重复行|去除重复行|排除重复行|删除重复行|去重后|去重一下','去重'),('排一下序|排个序|排下序|排好序','排序'),('取出前|取前|排在前|开头|最前|前面','前'),('最末|结尾|末尾|后面','后'),('对比|比对','比较')]:
        s=re.sub(pat,w,s)
    s=re.sub(r'^(?:把|对|将|给|从|帮忙)+|(?:一下|并显示|给我|出来|看看)$','',s)
    s=re.sub(r'(\{n\})(?:个|条|行|名|项)',r'\1项',s)
    if len(re.findall('[一-鿿]',s))<2 or len(s)>64 or re.search(r'[0-9]',s):return
    return '{file}'+s,file,n
# A model can propose a new sequence of these read-only stages. No generated code is evaluated.
def valid(body):
    if not body or len(body)>220 or not re.fullmatch(r'[a-zA-Z0-9_. /{}|,+:%-]+',body):return False
    if body.count('{file}')!=1 or body.count('{n}')>1:return False
    stages=body.split(' | ')
    if len(stages)>4:return False
    for i,stage in enumerate(stages):
        if not i:
            m=re.fullmatch(r'(.+?) (?:-- )?(?:\./)?\{file\}',stage)
            if not m:return False
            stage=m[1]
        if not re.fullmatch(r'(?:cat|nl(?: -ba)?|sort(?: -[bdfinruV]{1,7}){0,4}|uniq(?: -[cdu]{1,3})?|wc -[clmw]{1,4}|(?:head|tail) -n \{n\}|cut -d[,:] -f ?\{n\}|rev|file(?: -b)?|strings(?: -n \{n\})?|du -[kh]|stat -f %[zmp]|(?:zipinfo -1|unzip -l|tar -tf)|python3 -m json.tool|jq (?:-[cSr] )?\.|sips -g (?:pixelWidth|pixelHeight|format)(?: -g (?:pixelWidth|pixelHeight|format))?|afinfo|ffprobe -v error -show_format -show_streams)',stage):return False
        if i and stage.split()[0] not in ('sort','uniq','wc','head','tail','rev','cut','nl'):return False
    return True
def render(body,f,n):
    if not valid(body) or not re.fullmatch(FILE,f) or bool(n)!=('{n}' in body):return
    if n and not re.fullmatch('[1-9][0-9]{0,3}',n):return
    if not os.path.isfile(f) or os.path.islink(f) or PRIVATE.search(f):return
    return body.replace('{file}',f).replace('{n}',n)
def compile_plan(cmd,f,n):
    if re.search(r'[\x00-\x1f\x7f;&$`<>\\(){}*?~!]',cmd) or len(cmd)>220:return
    # No quote removal except around an exact, simple file name.
    cmd=re.sub(r'''(?<!\S)(["'])(\./)?('''+re.escape(f)+r''')\1(?= |$)''',r'\2\3',cmd)
    if not re.fullmatch(r'[a-zA-Z0-9_. /|,+:%-]+',cmd):return
    body=re.sub(' +',' ',cmd.strip())
    body=re.sub(r'(?<![A-Za-z0-9._-])'+re.escape(f)+r'(?![A-Za-z0-9._-])','{file}',body)
    if n:
        body,times=re.subn(r'(?<![0-9])'+n+r'(?![0-9])','{n}',body)
        if times!=1:return
    if not valid(body) or not render(body,f,n):return
    # Do not let a simpler 8.2 plan be counted twice.
    if re.fullmatch(r'(?:head|tail) -n \{n\} (?:\./)?\{file\}|(?:wc -[clwm]|file|stat -f %z|afinfo|du -[hk]) (?:\./)?\{file\}',body):return
    return body
def choose(db,scope,q):
    slot=slots(q)
    if not slot:return ''
    p,f,n=slot
    rows=db.execute("select id,body,good,enabled from skill where scope=? and kind='topic9' and phrase=?",(scope,p)).fetchall()
    if not rows:return ''
    plans={}
    for sid,b,g,on in rows:
        cmd=render(b,f,n)
        if on and g and cmd:plans[cmd]=(sid,g)
    if len(plans)!=1:return 'HOLD'
    c,(sid,g)=next(iter(plans.items()))
    return 'MEM '+str(sid)+'\t'+c+'\t自学主题 #'+str(sid)+' · 成功 '+str(g)+' 次'
def learn(db,scope,q,cmd,rc,edited,sid,prev,origin,now):
    if origin not in ('cloud','fix','learned','atlas','rsi','trained','topic'):return False
    old=db.execute("select phrase,body from skill where scope=? and id=? and kind='topic9'",(scope,sid)).fetchone()
    if not old and sid:return False
    if not old and not edited and origin not in ('cloud','fix'):return False
    args=slots(q)
    with db:
        db.execute('begin immediate')
        if old and (rc or edited):
            db.execute("update skill set enabled=0,bad=bad+1,updated=? where scope=? and id=? and kind='topic9'",(now,scope,sid))
        if rc or not args:return bool(old)
        p,f,n=args
        if old and not edited:
            if cmd==prev and old[0]==p and render(old[1],f,n)==cmd:
                db.execute('update skill set good=good+1,updated=? where scope=? and id=? and enabled=1',(now,scope,sid))
            return True
        b=compile_plan(cmd,f,n)
        if not b:return bool(old)
        db.execute("update skill set enabled=0 where scope=? and kind='topic9' and phrase=? and body<>?",(scope,p,b))
        db.execute("""insert into skill(scope,kind,phrase,body,good,updated) values(?,'topic9',?,?,1,?)
            on conflict(scope,kind,phrase,body) do update set good=good+1,updated=excluded.updated""",(scope,p,b,now))
        return True
