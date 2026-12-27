"""Personal macOS job. Never execute a recorded or proposed command."""
import sys,os,sqlite3,hashlib,fcntl,time,subprocess,json,tempfile,stat
from pathlib import Path
os.umask(0o077)
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from bench import engine
import cycle
HOME=Path.home()
STATE=HOME/'.local/state/zh-terminal'
SHELL=HOME/'.config/zsh/chinese-command.zsh'
DB=STATE/'skills.sqlite3'
DIGEST='f16140081021e0918daa9162301f43c8bd6dfde4cab37597845b955ae45b31ba'
LABEL='local.zh-terminal.improve'
PLIST=HOME/'Library/LaunchAgents'/(LABEL+'.plist')
DOMAIN='gui/'+str(os.getuid())
SERVICE=DOMAIN+'/'+LABEL
def ctl(*params):
    return subprocess.run(['/bin/launchctl',*params],capture_output=True).returncode
def connect():
    for p in (STATE,DB):
        if p.is_symlink() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise PermissionError
    if not DB.is_file():raise PermissionError
    db=sqlite3.connect(DB.as_uri()+'?mode=rw',uri=True,timeout=3)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA trusted_schema=OFF')
    db.executescript("""
    CREATE TABLE IF NOT EXISTS auto_config(k TEXT PRIMARY KEY,v INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS auto_run(id INTEGER PRIMARY KEY AUTOINCREMENT,stamp INTEGER,kind TEXT,summary TEXT,detail TEXT);
    CREATE TABLE IF NOT EXISTS auto_release(id INTEGER PRIMARY KEY AUTOINCREMENT,stamp INTEGER,terms TEXT,cut INTEGER,active INTEGER);
    """)
    return db
def num(sql,*args):
    r=db.execute(sql,args).fetchone()
    return int(r[0] or 0) if r else 0
def get(k):return num('select v from auto_config where k=?',k)
def put(k,v):db.execute('insert or replace into auto_config values(?,?)',(k,int(v)))
def log(kind,note,info=None):
    db.execute("insert into auto_run(stamp,kind,summary,detail) values(?,?,?,?)",(int(time.time()),kind,note,json.dumps(info,ensure_ascii=False)))
    db.execute('delete from auto_run where id in (select id from auto_run order by id desc limit -1 offset 360)')
    print(kind,note,flush=True)
def profile():
    return dict(db.execute("select * from rsi_pack where id='gpt78'").fetchone())
def terms():
    return [tuple(r) for r in db.execute("select label,term from rsi_entry where pack='gpt78' limit 2000")]
def meta(k):return num("select v from meta where k=?",k)
def zsh(*args):
    p=subprocess.run(['/bin/zsh','-f','-c','source "$1" && shift && zh-skills "$@"','zh-auto',str(SHELL),*map(str,args)],env=dict(HOME=str(HOME),PATH=str(HOME/'.local/bin')+':/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin',ZH_STATE_DIR=str(STATE),ZH_CLOUD='0',LANG='en_US.UTF-8'),capture_output=True,text=True,timeout=25,cwd='/')
    if p.returncode:raise RuntimeError('zsh')
def methods():
    cut=num('select max(id) from outcome')
    if cut<16 or cut<=get('cut'):return
    if cut-meta('last')>=8:zsh('evolve')
    r=db.execute("select * from experiment where state='待批准' and cutoff=? and parent=? order by id desc limit 1",(cut,meta('active'))).fetchone()
    if not r:return
    # Respect manual and automatic rollback decisions.
    if num("select count(*) from experiment where state like '%回滚' and code=?",r['code']):return
    report=json.loads(r['report'])
    if not report.get('approved') or report['holdout'][1][2]<6:return
    zsh('promote',r['id']) # native code replays the candidate and compares the entire report under lock
    if meta('active')==r['id']:
        with db:
            put('cut',cut);put('promoted',r['id'])
            log('方法','复算通过，启用评分策略 '+str(r['id']),report)
def revert(r,reason):
    rows=json.loads(r['terms'])
    with db:
        db.execute('begin immediate')
        if not num('select active from auto_release where id=?',r['id']):return
        db.execute("delete from rsi_entry where pack='gpt78' and source=?",('auto'+str(r['id']),))
        db.execute('update auto_release set active=0 where id=?',(r['id'],))
        log('回滚',reason+'，撤销批次 '+str(r['id']),rows)
def regression():
    last=num('select max(rowid) from rejected')
    if last<=get('checked'):return
    for r in list(db.execute('select * from auto_release where active=1 and cut<? order by id desc',(last,))):
        qs=[row[0] for row in db.execute('select phrase from rejected where rowid>? and rowid<=?',(max(r['cut'],get('checked')),last))]
        active=terms(); old=[pair for pair in active if list(pair) not in json.loads(r['terms'])]
        a,b=engine(profile(),active),engine(profile(),old)
        if any(a(q) and a(q)!=b(q) for q in qs):revert(r,'检测到新增拒绝记录与自动词条相关')
    with db:put('checked',last)
def run():
    if not get('enabled'):return
    if hashlib.sha256(SHELL.read_bytes()).hexdigest()!=DIGEST:raise RuntimeError('version')
    if db.execute('pragma quick_check').fetchone()[0]!='ok':raise RuntimeError('integrity')
    regression()
    methods()
    cycle.check(sys.modules[__name__])
    cycle.improve(sys.modules[__name__])
    with db:
        put('completed',time.time())
        put('error',0)
def date(value):return time.strftime('%m-%d %H:%M:%S',time.localtime(value)) if value else '暂无'
def status(details=False):
    loaded=ctl('print',SERVICE)==0
    print('后台任务',('已加载' if loaded else '未加载'),'· 每小时检查 · 自动应用',('开' if get('enabled') else '关'),'· 每日 GPT',('开' if get('gpt') else '关'))
    print('上次完成',date(get('completed')),'· 上次模型请求',date(get('request')),'· 当前评分策略',meta('active'),'· 自动新增问法',num("select count(*) from rsi_entry where source like 'auto%'"))
    print('语义检索',num('select count(*) from e8'),'条 ·',num('select count(distinct k) from e8'),'类 · 其中新增自动经验',num('select count(*) from e8 where release>0'),'条')
    print('V8 本地表达',num("select count(*) from e8")+num("select count(*) from atlas82"),'· 扩展',num("select count(*) from atlas82"),'· 启用的个人迁移模板',num("select count(*) from skill where kind='transfer82' and enabled=1"))
    print('V9 · 12,024 种组合查询 · 601,200 条组合表达 · 179 条工具配方 · 启用的自学主题',num("select count(distinct body) from skill where kind='topic9' and enabled=1"))
    print('真实执行样本'  ,num("select count(*) from outcome"),'· 首次评分实验至少 16 条，之后每 8 条重评')
    if get('error'):print('上次任务异常，见下方记录')
    for row in db.execute('select * from auto_run order by id desc limit 6'):
        print(date(row['stamp']),row['kind'],row['summary'])
        if details and row['detail']!='null':print(json.dumps(json.loads(row['detail']),indent=2,ensure_ascii=False))
def main(action):
    global db
    db=connect()
    if action in ('status','report'):return status(action=='report')
    if action=='off':
        with db:put('enabled',0)
        if ctl('print',SERVICE)==0:ctl('bootout',SERVICE)
        if PLIST.exists():PLIST.rename(PLIST.with_suffix('.paused'))
        return status()
    if action=='on':
        if not PLIST.exists():PLIST.with_suffix('.paused').rename(PLIST)
        with db:put('enabled',1)
        if ctl('print',SERVICE) and ctl('bootstrap',DOMAIN,str(PLIST)):raise RuntimeError('launchctl')
        return status()
    if action in ('local','gpt'):
        with db:put('gpt',action=='gpt')
        return status()
    if action not in ('tick','rollback','now'):sys.exit('zh-auto [status|report|now|local|gpt|off|on|rollback]')
    with (STATE/'auto.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: print('正在运行，请稍后查看 zh-auto status');return
        if action=='rollback':
            r=db.execute("select * from e8_release where active=1 order by id desc limit 1").fetchone()
            if r:return cycle.rollback(sys.modules[__name__],r,'手动撤销')
            r=db.execute("select * from auto_release where active=1 order by id desc limit 1").fetchone()
            if r:revert(r,'手动撤销')
            else:print('暂无可撤销的自动问法')
            return
        try:run()
        except Exception as e:
            with db:
                put('error',time.time());put('daily',0)
                reason=str(e) if str(e) in ('version','integrity','sandbox','zsh','replay') else type(e).__name__
                log('异常','本轮未正常完成 '+reason)
            raise
        if action=='now':status()
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)==2 else 'status' if len(sys.argv)==1 else 'help')
