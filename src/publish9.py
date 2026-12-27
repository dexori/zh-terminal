import sys,os,fcntl,hashlib,subprocess,tempfile,sqlite3,datetime
from pathlib import Path
sys.path.insert(0,'../evo8')
from install import check,sha,write,base,home,state,dbfile
script=base/'chinese-command.zsh'
updates=[('v9.zsh',script,'chinese-command.zsh.before-zh-terminal-v9'),('worker9.py',home/'worker.py','worker.v82'),('replay.zsh',home/'replay.zsh','replay.v82'),('agent9.py',home/'agent9.py','agent.v9')]
backup_sources={'chinese-command.zsh.before-zh-terminal-v9':'v82.zsh','worker.v82':'worker82.py','replay.v82':'replay82.zsh'}
modules=['engine9.py','engine82.py','grow9.py','personal82.py','rank82.py','learn.py','catalog82.json','parse9.py','roles9.py','spec9.py','actions9.py','media9.py','report9.py','agent9.py','recipes9.json','topics9.db','topics9.txt','tools9.txt','families9.json']
with (state/'auto.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    for p in (base,home,state):
        check(not p.is_symlink() and p.stat().st_uid==os.getuid() and not p.stat().st_mode&(0o022 if p==base else 0o077),'unsafe path')
    check(not script.is_symlink() and script.stat().st_uid==os.getuid(),'script path')
    check(sha('v9.zsh') in Path('worker9.py').read_text(),'worker digest mismatch')
    check(sha('learn.py')==sha(home/'learn.py'),'learn mismatch')
    check(sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True).execute('pragma quick_check').fetchone()[0]=='ok','database integrity')
    for src,dst,bn in updates:
        b=dst.parent/bn
        if bn in backup_sources:
            expected=backup_sources[bn]
            check(not b.is_symlink() and (not b.exists() or sha(b)==sha(expected)),'backup conflict '+str(b))
        else:
            check(not b.is_symlink(),'backup conflict '+str(b))
        check(dst.stat().st_mode&0o077==0,'permissions '+str(dst))
    for n in modules:
        dst=home/n
        if n=='agent9.py': continue
        check(not dst.exists() or (not dst.is_symlink() and sha(dst)==sha(n)),'module conflict '+n)
    subprocess.run(['/bin/zsh','-n','v9.zsh'],check=True)
    for n in ['worker9.py','engine9.py','engine82.py','grow9.py','personal82.py','rank82.py','parse9.py','roles9.py','spec9.py','actions9.py','media9.py','report9.py','agent9.py']:
        compile(Path(n).read_text(),n,'exec')
    done=[];added=[]
    try:
        for src,dst,bn in updates:
            b=dst.parent/bn
            if not b.exists():write(dst,b)
            write(src,dst);done.append((dst,b))
        for n in modules:
            dst=home/n
            write(n,dst);added.append(dst)
        check(sha(script)==sha('v9.zsh'),'script install')
        check(sha(home/'worker.py')==sha('worker9.py'),'worker install')
        check(sha(home/'replay.zsh')==sha('replay.zsh'),'replay install')
        print('installed',sha(script))
    except BaseException:
        for dst,b in reversed(done):
            if b.exists():write(b,dst)
        for p in added:
            if p.exists():p.unlink()
        raise
