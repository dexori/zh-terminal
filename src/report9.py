"""Read-only reports. No shell evaluation. All parameters have finite types."""
import os,sys,re,stat,subprocess,collections,datetime,time,statistics,argparse
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from spec9 import *
def clean(value):
    return re.sub(r'[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]',lambda m:'\\u%04x'%ord(m[0]),str(value))
def show(*args):print('\t'.join(clean(a) for a in args))
def groups(data,key,weight=lambda x:1):
    result=collections.Counter()
    for x in data:result[key(x)]+=weight(x)
    for k,v in sorted(result.items(),key=lambda kv:(-kv[1],kv[0])):show(v,k)
def files(a):
    root={'here':'.','top':'.','desktop':'~/Desktop','downloads':'~/Downloads','documents':'~/Documents'}[a.root]
    root=os.path.expanduser(root)
    if not os.path.isdir(root) or os.path.islink(root):raise ValueError('目录不存在或为链接')
    errors=[]
    exts=set(F[a.obj][1]);now=time.time()
    c=a.filter;v=a.view
    data=[]
    for path,dirs,names in os.walk(root,followlinks=False,onerror=errors.append):
        if a.root=='top':dirs.clear()
        for name in names:
            ext=os.path.splitext(name)[1][1:].lower()
            if ext not in exts:continue
            full=os.path.join(path,name)
            try:info=os.lstat(full)
            except OSError as e:errors.append(e);continue
            if not stat.S_ISREG(info.st_mode):continue
            n=info.st_size;t=info.st_mtime;age=(now-t)/86400
            if c=='empty' and n or c=='nonempty' and not n:continue
            if c=='old' and age<=30 or c=='day' and not 0<=age<=1 or c=='week' and not 0<=age<=7:continue
            if c=='big' and n<=100*1024*1024 or c=='small' and n>=1024*1024:continue
            if c=='hidden' and not name.startswith('.') or c=='visible' and name.startswith('.'):continue
            data.append((full,n,t,path,ext,name))
    if errors:raise ValueError('有 %d 处无法读取，未给出不完整的统计'%len(errors))
    if v=='count':show(len(data));return
    if v=='size':show(sum(x[1] for x in data),'bytes');return
    if not data:show('没有匹配文件');return
    if v=='list':
        for x in sorted(data):show(x[0])
    elif v in ('avg','median'):
        show(round((statistics.mean if v=='avg' else statistics.median)(x[1] for x in data),2),'bytes')
    elif v in ('dirs','usage','ext','extsize','months'):
        key={'dirs':3,'usage':3,'ext':4,'extsize':4}.get(v)
        groups(data,lambda x:x[key] if key else time.strftime('%Y-%m',time.localtime(x[2])),lambda x:x[1] if v in ('usage','extsize') else 1)
    elif v=='names':
        freq=collections.Counter(x[5] for x in data)
        for x in sorted(data):
            if freq[x[5]]>1:show(x[5],x[0])
        if max(freq.values())<2:show('没有同名文件')
    else:
        field=1 if v in ('largest','smallest') else 2
        sign=1 if v in ('smallest','oldest') else -1
        for x in sorted(data,key=lambda x:(x[field]*sign,x[0]))[:a.limit]:
            show(str(x[1])+' B' if field==1 else time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(x[2])),x[0])
def git(a):
    refs={'head':'HEAD','all':'--branches','local':'--branches','remote':'--remotes','tags':'--tags'}
    ref=[refs[a.obj]]+(['--remotes'] if a.obj=='all' else [])
    fl={'merge':'--merges','plain':'--no-merges','roots':'--max-parents=0','firstparent':'--first-parent'}
    cmd=['git','--no-pager','-c','log.showSignature=false','log','--no-color','--no-notes','--no-decorate','--format=%ct%x00%H%x00%an%x00%cn%x00%s','-z']+ref
    if a.filter in fl:cmd.append(fl[a.filter])
    cmd.append('--')
    raw=subprocess.check_output(cmd,timeout=90,stderr=subprocess.PIPE).decode('utf8','replace').split('\0')
    if raw[-1]=='':raw.pop()
    if len(raw)%5:raise ValueError('Git 返回格式异常')
    v=a.view;rows=[];now=datetime.datetime.now()
    for i in range(0,len(raw),5):
        stamp,oid,author,committer,subject=raw[i:i+5]
        date=datetime.datetime.fromtimestamp(int(stamp))
        days={'recent':7,'month':30}.get(a.filter)
        if days and not now-datetime.timedelta(days=days)<=date<=now:continue
        if a.filter=='year' and date.year!=now.year or a.filter=='today' and date.date()!=now.date():continue
        rows.append((date,oid,author,committer,subject))
    if v=='count':show(len(rows))
    elif v=='people':show(len(set(row[2] for row in rows)))
    elif v=='active':show(len(set(row[0].date() for row in rows)))
    elif not rows:show('没有匹配提交')
    elif v in ('first','last'):
        x=(min if v=='first' else max)(rows)
        show(x[0],x[1],x[2],x[4])
    elif v in ('subjects','ids'):
        for row in rows:show(row[1 if v=='ids' else 4])
    else:
        fmt={'days':'%Y-%m-%d','hours':'%H','months':'%Y-%m','years':'%Y','pairs':'%Y-%m'}
        def key(x):
            if v=='authors':return x[2]
            if v=='committers':return x[3]
            if v=='weekdays':return '星期'+'一二三四五六日'[x[0].weekday()]
            return x[0].strftime(fmt[v])+(' '+x[2] if v=='pairs' else '')
        groups(rows,key)
def processes(a):
    result=subprocess.check_output(['/bin/ps','-Aww','-o','uid=,user=,pid=,ppid=,state=,tty=,%cpu=,rss=,comm='],env=dict(os.environ,LC_ALL='C'),timeout=12,stderr=subprocess.PIPE)
    rows=[];o=a.obj;c=a.filter;v=a.view
    for line in result.decode('utf8','replace').splitlines():
        parts=line.split(None,8)
        if len(parts)!=9:raise ValueError('无法解析进程快照')
        uid,user,pid,parent,state,tty,cpu,rss,name=parts
        uid=int(uid);cpu=float(cpu);rss=int(rss);program=os.path.basename(name);state=state[0]
        if o=='mine' and uid!=os.getuid() or o=='other' and uid==os.getuid() or o=='root' and uid:continue
        if o=='tty' and tty.startswith('?') or o=='daemon' and not tty.startswith('?'):continue
        if o in ('run','sleep','stopped','zombie') and state not in {'run':'R','sleep':'SI','stopped':'T','zombie':'Z'}[o]:continue
        if c in ('python','node') and c not in program.lower():continue
        if c=='busy' and cpu<=10 or c=='idle' and cpu or c=='heavy' and rss<=102400:continue
        rows.append((pid,user,cpu,rss,state,parent,program))
    if v=='count':show(len(rows))
    elif v=='rss':show(sum(r[3] for r in rows),'KiB')
    elif v=='cpu':show(round(sum(r[2] for r in rows),2),'%')
    elif v in ('list','memtop','cputop'):
        if v!='list':rows=sorted(rows,key=lambda r:-r[3 if v=='memtop' else 2])[:a.limit]
        show('PID','USER','CPU%','RSS(KiB)','STAT','PPID','PROGRAM')
        for r in rows:show(*r)
    else:
        field={'users':1,'parents':5,'programs':6,'states':4,'userusage':1,'progusage':6}[v]
        groups(rows,lambda r:r[field],lambda r:r[3] if v.endswith('usage') else 1)
def main():
    p=argparse.ArgumentParser(prog='zh-report',allow_abbrev=False)
    p.add_argument('domain',choices=DOM);p.add_argument('obj');p.add_argument('view')
    p.add_argument('--filter',default='any');p.add_argument('--root',choices=ROOTS,default='here')
    p.add_argument('--limit',type=int,default=10)
    a=p.parse_args()
    command(a.domain,a.obj,a.filter,a.view,a.root,a.limit)
    if a.limit!=10 and a.view not in ('largest','smallest','newest','oldest','cputop','memtop'):raise ValueError('此操作不支持截取')
    {'files':files,'git':git,'ps':processes}[a.domain](a)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        print('未完成统计，请核对范围和权限。',clean(e),file=sys.stderr);sys.exit(1)
