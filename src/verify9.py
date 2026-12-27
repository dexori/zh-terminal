# coding: utf-8
from pathlib import Path
import subprocess,os,tempfile,sys,collections
script=str(Path(sys.argv[1]).resolve())
env=dict(os.environ,ZH_STATE_DIR=str(Path('state').resolve()),ZH_CLOUD='0',ZH_REFLECT='0',ZH_DISTILL='0',HISTFILE='/dev/null')
def run(code,qs,**kw):
    with tempfile.TemporaryDirectory() as d:
        p=subprocess.run(['/bin/zsh','-f','-c','source "$1"; '+code,'check',script],input='\n'.join(qs)+'\n',text=True,capture_output=True,cwd=d,env=dict(env,**kw),timeout=90)
        assert not p.returncode and not p.stderr,(p.returncode,p.stderr[:480])
        return p.stdout.splitlines()
checks=[]
for tool,root in [('brew','brew --cache'),
('Homebrew','brew --cache'),
('npm','npm config get cache'),
('pip','python3 -m pip cache dir'),
('用户','')]:
    root='"$('+root+')"' if root else '~/Library/Caches'
    for n in (1,3,7,14,30,60,120):
        for q,sign in [('清理超过%d天的%s缓存','+'),
('查看最近%d天的%s缓存','-'),
('请帮我查一下%d天以前的%s缓存','+'),
('把%d天前的%s缓存清理掉','+')]:
            checks.append((q%(n,tool),'find '+root+' -type f -mtime '+sign+str(n)+'d -print'))
for n in (1,3,7,14,30,60,120):
    for unit,word in [('天','days'),
('小时','hours'),
('周','weeks'),
('个月','months')]:
        checks.append((f'统计最近{n}{unit}的git提交',f'git rev-list --count --since="{n} {word} ago" HEAD'))
        checks.append((f'看看过去{n}{unit}的合并提交',f'git --no-pager log --oneline --merges --since="{n} {word} ago"'))
for q,c in [('清理30天的云端缓存','?云服务名'),
('清理三十天的云端缓存','?云服务名'),
('清理缓存','?哪个应用'),
('清理三十天的pip缓存','?时间范围'),
('清理日志','?目录'),
('备份这个项目','?目标文件名'),
('更新软件','?工具名'),
('下载一个文件','?HTTPS'),
('帮我找找重复文件','?重复'),
('不要清空缓存','?否定'),
('不要清理一个月前的目录','?否定'),
('清理缓存然后关闭电脑','?多个操作'),
('清理30天前的pip缓存;echo x','?多个操作'),
('查询pip缓存下面超过七天的文件','find "$(python3 -m pip cache dir)" -type f -mtime +7d -print'),
('清理Git未跟踪文件','git ls-files --others --exclude-standard'),
('清理当前目录下30天之前的日志文件',"find . -type f -mtime +30d -iname '*.log' -print"),
('查一下最近七次合并提交','git --no-pager log -7 --merges --oneline'),
('看看pip缓存有多大','du -sh "$(python3 -m pip cache dir)"'),
('把当前目录下所有普通文件按扩展名分组计数','~perl'),
('清理pip缓存','du -sh "$(python3 -m pip cache dir)"'),
('统计当前目录下的全部视频时长','-'),
('列出过期的docker镜像','-'),
('看一下系统垃圾','-'),
('清理token缓存','-')]:checks.append((q,c))
actual=run(r'''while IFS= read -r q;do
    a=$(_zh_worker "$q" inline)
    if [[ $a == ('TOPIC '*|'ATLAS '*|'PROBE '*) ]];then
        c=${a#*$'\t'}
        if _zh_gate_command "$c" && _zh_check "$c";then print -r -- "$reply"
        else print -r -- "invalid $notice";fi
    elif [[ $a == MISS ]];then print -r -- '-'
    else print -r -- "$a";fi
done''',[q for q,c in checks])
assert len(actual)==len(checks)
failed=0
with open('checks.tsv','w') as f:
    for (q,c),a in zip(checks,actual):
        ok=a==c if c[:1] not in '?~' else (c[1:] in a and (a.startswith('ASK ') if c[0]=='?' else True))
        f.write('\t'.join([q,c,a,'ok' if ok else 'bad'])+'\n')
        if not ok:
            print('mismatch',q,a);failed+=1
print('local',len(checks)-failed,'/',len(checks))
assert not failed
with tempfile.TemporaryDirectory() as temp:
    c=Path(temp)/'codex'
    c.write_text(r'''#!/bin/zsh
while [[ $# -gt 1 && $1 != -o ]]; do shift;done
[[ $1 == -o ]] || exit 22
read -r req
case $TEST in
    empty) : > "$2" ;;
    none) [[ $req == *'上次未生成'* ]] && print 'ASK 请提供具体的项目名称？' > "$2" || print NONE > "$2" ;;
    multiple) [[ $req == *'上次格式无效'* ]] && print 'CMD pwd' > "$2" || print 'ls\nwhoami' > "$2" ;;
    bad) print 'CMD rm -rf some_file' > "$2" ;;
    quota) print -u2 'usage_limit_reached';exit 1 ;;
    invalid) print 'CMD ls\nwhoami' > "$2" ;;
    question) print 'ASK 哪个目录？' > "$2" ;;
    good) print 'CMD df -h' > "$2" ;;
    fenced) print '```zsh\nls -lh\n```' > "$2" ;;
    hidden) print $'CMD ls \u202e' > "$2" ;;
    malicious) print 'CMD du -sh .; echo 1' > "$2" ;;
    inspect) print 'CMD docker system df -v' > "$2" ;;
    plain) print 'pwd' > "$2" ;;
    *) exit 2 ;;
esac
''')
    c.chmod(0o700)
    cases={'empty':'ERR 模型回复为空','none':'ASK 请提供','multiple':'OK pwd','bad':'ASK 没有得到','quota':'ERR Codex 使用额度已用完','invalid':'ERR 模型返回多行','question':'ASK 哪个目录','good':'OK df -h','fenced':'OK ls -lh','hidden':'ERR 模型回复超长','malicious':'ASK 没有得到','inspect':'PROBE 先检查影响范围','plain':'OK pwd'}
    answers=run(r'''export TEST
while IFS= read -r TEST;do
    if [[ $TEST == (bad|malicious|inspect) ]]; then _zh_worker '清理开发工具的旧资源' force
    else _zh_worker '检查工作区的概况' force;fi
done''',list(cases),PATH=temp+':'+env['PATH'],ZH_CLOUD='1')
    assert len(answers)==len(cases),answers
    for (test,target),a in zip(cases.items(),answers):
        assert a.startswith(target), (test,a,target)
    print('cloud protocol simulation',len(answers),'passed')
    with open('cloud-simulation.tsv','w') as f:
        for test,a in zip(cases,answers):f.write(test+'\t'+a+'\n')
