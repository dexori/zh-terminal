import os,tempfile,sqlite3,subprocess,sys,shutil,time,json,contextlib,io
from pathlib import Path
from spec9 import *
import grow9
os.umask(0o077)
script=Path(sys.argv[1]).resolve()
base=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    shutil.copyfile('state/skills.sqlite3',d/'skills.sqlite3')
    env=dict(os.environ,ZH_STATE_DIR=td,ZH_CLOUD='0',ZH_REFLECT='0',ZH_REPAIR='0',ZH_DISTILL='0',HISTFILE='/dev/null',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_AUTHOR_NAME='Test A',GIT_AUTHOR_EMAIL='qa@example.invalid',GIT_COMMITTER_NAME='Test A',GIT_COMMITTER_EMAIL='qa@example.invalid')
    db=sqlite3.connect(d/'skills.sqlite3')
    def run(cmd,*args,fail=False,**kw):
        x=subprocess.run(['/bin/zsh','-f','-c','source "$1";shift;'+cmd,'check',script,*map(str,args)],cwd=td,env=dict(env,**kw),text=True,capture_output=True,timeout=15)
        assert bool(x.returncode)==fail,(cmd,x.stderr[:200])
        return x.stdout.strip()
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=td,env=env,text=True,stderr=subprocess.PIPE)
    git('init','-q','-b','main')
    (d/'sub').mkdir()
    for name,size in [('alpha.pdf',10),('beta.PDF',0),('sub/alpha.pdf',20),('sub/中 文.pdf',30)]:
        (d/name).write_bytes(b'9'*size)
    (d/'link.pdf').symlink_to(d/'alpha.pdf')
    os.utime(d/'alpha.pdf',(time.time()-86400*31,)*2)
    assert run('zh-report files pdf count')=='4'
    assert run('zh-report files pdf count --root top')=='2'
    assert run('zh-report files pdf count --filter week')=='3'
    assert run('zh-report files pdf count --filter empty')=='1'
    assert run('zh-report files pdf size')=='60\tbytes'
    assert run('zh-report files pdf median').split()[0]=='15.0'
    assert run('zh-report files pdf avg').split()[0]=='15'
    assert run('zh-report files pdf largest --limit 1').endswith('中 文.pdf')
    assert len(run('zh-report files pdf names').splitlines())==2
    assert run('zh-report files pdf usage').splitlines()==['50\t./sub','10\t.']
    git('add','--','alpha.pdf');git('commit','-qm','one')
    env['GIT_AUTHOR_NAME']='Test B'
    git('add','--','beta.PDF');git('commit','-qm','two')
    assert run('zh-report git head people')=='2'
    assert run('zh-report git head authors').splitlines()==['1\tTest A','1\tTest B']
    assert run('zh-report git head count --filter plain')=='2'
    assert run('zh-report git head count --filter merge')=='0'
    assert run('zh-report git all days').startswith('2\t')
    assert int(run('zh-report ps mine count'))>=1
    assert len(run('zh-report ps all cputop --limit 2').splitlines())==3
    run('zh-report files pdf count --root ../../../',fail=True)
    run('zh-report ps all memtop --limit 0',fail=True)
    print('real report checks passed')
    def feedback(q,c,rc=0,edited=0,sid=0,prev=None,o='cloud'):
        run('_zh_store record "$@"',q,c,rc,edited,'unknown',sid,prev or c,o)
    def records():return db.execute("select id,phrase,body,good,bad,enabled from skill where kind='topic9' order by id").fetchall()
    def predict(q,**kw):return run('_zh_worker "$1" inline',q,**kw)
    for f in ('a.txt','B.csv','x.pem'):(d/f).write_text('1\n3\n2\n')
    (d/'b.txt').symlink_to(d/'a.txt')
    q='把a.txt按数字降序排列取前3行';c='sort -nr a.txt | head -n 3'
    q2='麻烦看看B.csv按数值从大到小取前两条';c2='sort -nr B.csv | head -n 2'
    assert not records()
    feedback(q,c,1)
    assert not records()
    feedback(q,c)
    r=records()[0];sid=r[0]
    assert r[3:]==(1,0,1) and 'a.txt' not in str(r)
    assert predict(q2).split('\t')[1]==c2,predict(q2)
    assert records()[0][3]==1
    for name in ['ZH_FAST','ZH_LEARN','ZH_SEMANTIC']:assert not predict(q2,**{name:'0'}).startswith('MEM')
    assert not run('cd /;_zh_worker "$1" inline',q2).startswith('MEM')
    for f in ('x.pem','../a.txt','b.txt','missing.txt','$(id)','foo;bar.txt'):
        assert not predict(q2.replace('B.csv',f)).startswith('MEM')
    feedback(q2,c2,sid=sid,o='learned')
    assert records()[0][3]==2
    feedback(q2,c2,1,sid=sid,o='learned')
    assert records()[0][4:]==(1,0) and predict(q2)=='MISS'
    feedback(q,c.replace('-nr','-rn'),o='fix')
    assert predict(q2).split('\t')[1]==c2.replace('-nr','-rn')
    db.execute("update skill set body='echo BAD' where kind='topic9' and enabled=1");db.commit()
    assert predict(q2)=='MISS'
    for r in records():run('zh-skills forget "$1"',r[0])
    assert not records()
    for cmd in ['rm a.txt','sort a.txt | sh','cat a.txt; echo 1','sort a.txt > result','head -n 3 a.txt | xargs sh','cat a.txt | cat','sort -o a.txt','sort a.txt | grep x','sudo file a.txt']:
        feedback(q,cmd)
    assert not records()
    print('learning, editing and injection checks passed')
    from base64 import b64decode
    (d/'img.png').write_bytes(b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='))
    assert 'zh-media img.png jpg auto' in predict('把img.png转成jpg')
    run('zh-media img.png jpg auto')
    assert (d/'img.jpg').read_bytes().startswith(b'\xff\xd8')
    run('zh-media img.png jpg auto',fail=True)
    assert 'ASK' in predict('把img.png转成jpg')
    assert not predict('不要把img.png转成jpg').startswith('OPS')
    print('image conversion and no overwrite passed')

