from engine82 import *
from personal82 import plan,learn
import tempfile,subprocess,shutil,pathlib,collections
from pathlib import Path
os.umask(0o077)
shell=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
    target=Path(d)/'skills.sqlite3'
    shutil.copyfile('state/skills.sqlite3',target)
    db=sqlite3.connect(target)
    def run(code,*args,**kw):
        env=dict(os.environ,ZH_STATE_DIR=d,ZH_CLOUD='0',ZH_REFLECT='0',ZH_DISTILL='0',ZH_REPAIR='0',HISTFILE='/dev/null')
        env.update(kw)
        p=subprocess.run(['/bin/zsh','-f','-c','source "$1";shift;'+code,'test',str(shell),*map(str,args)],cwd=d,env=env,capture_output=True,text=True,timeout=15)
        assert not p.stderr and not p.returncode,(p.returncode,p.stderr[:320])
        return p.stdout.strip()
    def feedback(q,c,rc=0,edited=0,sid=0,prev=None,o='cloud'):
        run('_zh_store record "$@"',q,c,rc,edited,'ok',sid,prev or c,o)
    def nr():
        return db.execute("select id,good,bad,enabled from skill where kind='transfer82' order by id").fetchall()
    def predict(q,**kw):return run('_zh_worker "$1" inline',q,**kw)
    q='最近五次提交都有啥'
    c='git log -5 --stat'
    other='麻烦看看最新十二条提交有哪些'
    assert not nr()
    predict(q)
    assert not nr()
    feedback(q,c,1)
    assert not nr()
    feedback(q,c)
    sid=nr()[0][0]
    assert nr()==[(sid,1,0,1)]
    new='git log -12 --stat'
    assert predict(other).split('\t')[:2]==['MEM '+str(sid),new],predict(other)
    assert run('_zh_worker "$1" inline "git log -1"',other).split('\t')[1]==new
    for name in ['ZH_FAST','ZH_LEARN','ZH_SEMANTIC']:
        assert not predict(other,**{name:'0'}).startswith('MEM')
    assert not run('cd /; _zh_worker "$1" inline',other).startswith('MEM')
    assert nr()==[(sid,1,0,1)]
    feedback(other,new,sid=sid,o='learned')
    assert nr()==[(sid,2,0,1)]
    run('zh-skills disable "$1"',sid)
    assert predict(q)=='MISS'
    run('zh-skills enable "$1"',sid)
    assert predict(q).startswith('MEM ')
    feedback(q,c,1,0,sid,o='learned')
    assert nr()==[(sid,2,1,0)] and predict(q)=='MISS'
    feedback(q,'git log -5 --graph',o='fix')
    assert predict(other).split('\t')[1]=='git log -12 --graph'
    feedback(other,'git log -12 --name-only',0,1,nr()[-1][0],'git log -12 --graph','learned')
    assert predict(q).split('\t')[1]=='git log -5 --name-only'
    for name in ['app.log','B.txt','beta.txt','x.pem']:
        (Path(d)/name).write_text('hello\n')
    (Path(d)/'link.log').symlink_to(Path(d)/'app.log')
    feedback('app.log最后20行','tail -n 20 app.log')
    for q in ['帮我看下B.txt末尾三行','麻烦显示文件B.txt后3行','最后3行B.txt']:
        assert predict(q).split('\t')[1]=='tail -n 3 B.txt',predict(q)
    for q in ['link.log最后3行','x.pem最后3行','missing.txt最后3行','不要查B.txt最后3行','B.txt最后3行然后删除','B.txt最后3行;pwd','B.txt最后3行$(id)','B.txt最后3行|cat','B.txt最后3行再写入别处','B.txt最后0行','B.txt最后123456行']:
        assert not predict(q).startswith('MEM '),q
    feedback('brew里curl要用哪些库','brew deps curl')
    assert predict('帮我查一下brew里htop要用哪些库').split('\t')[1]=='brew deps htop'
    feedback('看看jq装在什么地方','which jq')
    assert predict('麻烦看看rg在哪里').split('\t')[1]=='which rg'
    old=nr()
    for c in ['rm -rf x','touch app.log','cat ~/.ssh/id_rsa','brew install jq','curl https://example.com','tail -n 20 app.log; id','echo $(whoami)','sudo id']:
        feedback('app.log最后20行',c)
    assert nr()==old
    assert '可迁移' in run('zh-skills')
    print('transfer lifecycle ok',len(old))
    db.execute("update skill set body='echo INJECTED' where kind='transfer82' and body like 'tail%'")
    db.commit()
    assert predict('B.txt末尾三行')=='MISS'
    for sid,*_ in nr():run('zh-skills forget "$1"',sid)
    assert not nr()
    print('injection, forget ok')
    db.execute("update rsi_pack set enabled=0 where id='gpt78'")
    db.commit()
    assert not predict('brew里jq的依赖树').startswith('ATLAS')
    print('pack off ok')
