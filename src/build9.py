from pathlib import Path
from hashlib import sha256
def sha(p):return sha256(Path(p).read_bytes()).hexdigest()
s=Path('v82.zsh').read_text().replace('8.2','9.0',3)
def sub(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a))
    s=s.replace(a,b)
sub("    local v81=","    local v82="+sha('v82.zsh')+"\n    local v81=")
sub('if [[ ${checksum%% *} == $v81 ]]; then','''if [[ ${checksum%% *} == $v82 ]]; then
          expected=$v82
          backup="$dest.before-zh-terminal-v9"
        elif [[ ${checksum%% *} == $v81 ]]; then''')
sub('if [[ -f $dest.before-zh-terminal-v8.2 ]]; then','''if [[ -f $dest.before-zh-terminal-v9 ]]; then
          expected=$v82
          backup="$dest.before-zh-terminal-v9"
        elif [[ -f $dest.before-zh-terminal-v8.2 ]]; then''')
sub('zh-new() {','''zh-report() {
  emulate -L zsh
  /usr/bin/python3 -ISB "$HOME/.config/zsh/zh-auto/report9.py" "$@"
}
zh-media() {
  emulate -L zsh
  /usr/bin/python3 -ISB "$HOME/.config/zsh/zh-auto/media9.py" "$@"
}
_zh_agent_native() {
  emulate -L zsh
  local query="$*" pid rc ttyfd='' pidfile="${ZH_STATE_DIR:-$HOME/.local/state/zh-terminal}/agent.pid"
  local -a agent_cmd
  [[ -n $query ]] || { print -u2 '请提供 Agent 目标。'; return 2; }
  if [[ -s $pidfile ]] && kill -0 "$(<"$pidfile")" 2>/dev/null; then
    print -u2 '已有 Codex Agent 正在运行。按 Ctrl-C，或在另一个终端执行 zh-agent-stop。'
    return 1
  fi
  command mkdir -p "${pidfile:h}"
  agent_cmd=(codex exec \
    --sandbox workspace-write \
    --approvals-reviewer user \
    --skip-git-repo-check \
    --cd "$PWD" \
    --web-search disabled \
    --effort medium \
    --verbosity medium \
    --reasoning-summary concise \
    --no-read-memories
    "你是中文终端任务 Agent。请先检查当前环境和已有工具，再围绕目标自主规划、执行、验证和修复。目标是：$query。安装、删除、覆盖、下载、网络请求和配置变更前说明影响并等待用户确认。发现目标工具已经存在时先核验版本和来源，避免重复安装。缺少关键信息时在同一会话中提问。给出简短进度摘要，不输出隐藏思维链。")
  if [[ -o interactive && -r /dev/tty ]] && exec {ttyfd}</dev/tty 2>/dev/null; then
    command "${agent_cmd[@]}" <&$ttyfd &
  else
    command "${agent_cmd[@]}" &
  fi
  pid=$!
  print -r -- "$pid" >| "$pidfile"
  trap "kill -TERM $pid 2>/dev/null" INT TERM
  wait $pid
  rc=$?
  trap - INT TERM
  [[ -z $ttyfd ]] || exec {ttyfd}<&-
  [[ -e $pidfile && $(<"$pidfile") == $pid ]] && command rm -f -- "$pidfile"
  return $rc
}
zh-agent-stop() {
  emulate -L zsh
  local pidfile="${ZH_STATE_DIR:-$HOME/.local/state/zh-terminal}/agent.pid" pid
  [[ -s $pidfile ]] || { print '没有正在运行的 Codex Agent。'; return 0; }
  pid=$(<"$pidfile")
  if kill -0 "$pid" 2>/dev/null; then
    kill -INT "$pid" 2>/dev/null || :
    sleep .5
    kill -TERM "$pid" 2>/dev/null || :
    print '已请求停止 Codex Agent。'
  else
    print 'Agent 进程已经结束。'
  fi
  command rm -f -- "$pidfile"
}
zh-agent-native() {
  emulate -L zsh
  _zh_agent_native "$@"
}
zh-agent-loop() {
  emulate -L zsh
  /usr/bin/python3 -ISB "$HOME/.config/zsh/zh-auto/agent9.py" "$@"
}
zh-agent() {
  emulate -L zsh
  if [[ ${ZH_AGENT_BACKEND:-native} == loop ]]; then
    zh-agent-loop "$@"
  else
    _zh_agent_native "$@"
  fi
}
_zh_agent_request() {
  emulate -L zsh
  local text=$1
  [[ ${#text} -gt 90 || $text =~ '(然后|并且|同时|接着|先.+再|直到|逐步|多步|流程|安装|配置|部署|搭建|排查|修复|迁移|编译|运行测试|批量|一键)' ]]
}
_zh_agent_foreground() {
  emulate -L zsh
  local query=$1 saved rc
  saved=$(stty -g 2>/dev/null) || saved=''
  zle -I
  print -r -- '进入 Codex Agent 模式 · 只读检查自动执行，变更操作逐步确认'
  [[ -z $saved ]] || stty sane
  _zh_agent_native "$query"
  rc=$?
  [[ -z $saved ]] || stty "$saved"
  BUFFER='' CURSOR=0
  zle -R
  return $rc
}
zh-new() {''')
sub('  if [[ $kind == help ]]; then _zh_help_text "$q"; return; fi\n', '''  if [[ $kind == help ]]; then _zh_help_text "$q"; return; fi
  if (( ! idle )) && [[ ${ZH_AGENT_AUTO:-1} != 0 ]] && [[ $kind == ask && -z $fallback ]] && ! _zh_private "$q" && _zh_agent_request "$q"; then
    print -r -- "AGENT $q"
    return
  fi
''')
sub("    'ASK '?*)\n", """    'AGENT '?*)
      (( _zh_silent )) && return 0
      _zh_agent_foreground "${line#AGENT }"
      zle -R; return ;;
    'ASK '?*)
""")
sub('  if (( idle )); then print -r -- MISS; return; fi\n', '''  if (( idle )); then print -r -- MISS; return; fi
  if [[ ${ZH_AGENT_AUTO:-1} != 0 && ${ZH_CLOUD:-1} != 0 && $kind == ask && -z $fallback ]] && ! _zh_private "$q"; then
    print -r -- "AGENT $q"
    return
  fi
''')
sub('        from personal82 import learn as transfer','''        from grow9 import learn as grow
        from personal82 import learn as transfer''')
sub('        transferred=transfer(db,scope,q,cmd,int(rc),int(edited),int(sid),previous,origin,now,STATIC)',"""        transferred=grow(db,scope,q,cmd,int(rc),int(edited),int(sid),previous,origin,now)
        if not transferred:
            transferred=transfer(db,scope,q,cmd,int(rc),int(edited),int(sid),previous,'atlas' if origin=='topic' else origin,now,STATIC)
        if origin=='topic':
            if int(rc) or int(edited):
                from personal82 import phrase as key9
                with db:db.execute('insert or ignore into rejected(scope,phrase) values(?,?)',(scope,key9(q)))
            transferred=True""")
sub("if r['kind']=='transfer82': continue","if r['kind'] in ('transfer82','topic9'): continue")
sub('else "可迁移 · 成功 "', 'else "自学主题 · 成功 "+str(r["good"])+" 次" if r["kind"]=="topic9" else "可迁移 · 成功 "')
sub("'fix','trained','rsi','atlas')","'fix','trained','rsi','atlas','topic')")
sub('    count=getrow("SELECT count(*),sum(source LIKE',"""    print('V9 · 12,024 种组合查询 · 601,200 条组合表达 · 179 条工具配方 · 当前环境启用的自学主题',getrow("select count(distinct body) from skill where scope=? and enabled=1 and kind='topic9'",(scope,))[0])
    count=getrow("SELECT count(*),sum(source LIKE""")
sub("    topics)\n      if [[ -s $HOME/.config/zsh/zh-auto/topics82.txt ]]; then\n        /usr/bin/grep -iF -- \"$2\" \"$HOME/.config/zsh/zh-auto/topics82.txt\" || print '没有匹配的主题。'",'''    topics)
      if [[ -s $HOME/.config/zsh/zh-auto/topics82.txt ]]; then
        if [[ -z $2 ]]; then
          print 'V9 · zh-skills topics 关键词 查看匹配主题，zh-skills predict 中文问题 可预览。'
          print '组合查询包括文件、Git 和进程统计。可检索模型、分支、进程、媒体、依赖等。'
          /usr/bin/cut -d' ' -f1 "$HOME/.config/zsh/zh-auto/tools9.txt" | /usr/bin/sort | /usr/bin/uniq -c
        else
          /usr/bin/grep -hiF -- "$2" "$HOME/.config/zsh/zh-auto/tools9.txt" "$HOME/.config/zsh/zh-auto/topics82.txt" "$HOME/.config/zsh/zh-auto/topics9.txt" || print '没有匹配的主题。'
        fi''')
sub('            import engine82\n            result=engine82.local','            import engine9\n            result=engine9.local')
sub("    'ATLAS '?*) cmd=",r"""    'TOPIC '?*) cmd=${line#*$'\t'}; title="本机主题 · ${${line#TOPIC }%%$'\t'*}"; origin=topic ;;
    'ATLAS '?*) cmd=""")
sub("          'ATLAS '*) print", """          'TOPIC '*) print -r -- "本机主题 · ${prediction#TOPIC }" ;;
          'ATLAS '*) print""")
sub("    atlas) _zh_why","    topic) _zh_why+=' · 已检查命令语法，尚未执行' ;;\n    atlas) _zh_why")
sub("      'ATLAS '*|'MEM '*)","      'TOPIC '*|'ATLAS '*|'MEM '*)")
sub('elif [[ $origin == (guarded|probe) ]]','elif [[ $origin == (guarded|probe|topic) ]]')
sub('  local last_rc=$? first_rc=${pipestatus[1]}','''  local last_rc=$? first_rc=${pipestatus[1]} bad_stage=${(j:,:)pipestatus}
  if [[ $_zh_origin == (cloud|fix|learned|topic) && $_zh_ran == *' | '* && $last_rc == 0 && $bad_stage =~ '(^|,)[1-9]' ]]; then
    last_rc=1
  fi''')
sub("          ! $q =~ '^(安装|装个|重装|下载(一个|这个|那个)|升级|更新)|创建|新建|打开|启动应用|缓存|快取|备份|上传|重命名|打包|解压'", "          ! $q =~ '^(安装|装个|重装|下载(一个|这个|那个)|升级|更新)|创建|新建|打开|启动应用|缓存|快取|备份到|上传|重命名|打包|解压'")
sub("      HOLD) kind=force;fallback='';depth_sensitive=1 ;;", """      HOLD) kind=force;fallback='';depth_sensitive=1 ;;""")
sub("  [[ $s =~ '^(git|docker", """  [[ $s =~ '^(uv|pipx|pnpm|yarn|cargo|rustup|go|jupyter|podman|ros2|ollama|cmake|ffprobe|helm|kubectl|conda|brew|git|npm|python3?|docker|pip3?) +[一-鿿][^[:cntrl:]]*$' ]] && return 0
  [[ $s =~ '^(git|docker""")
sub("naplace" if False else "        if result:print(result);sys.exit(0)","""        if result=='HOLD' and sys.argv[2]!='only' and re.search('分组|按扩展名|按后缀|统计',q) and not re.search(r'[a-z0-9]+[.][a-z0-9]+',q,re.I):
            scoped=resolve(q)
            if scoped and scoped!='BYPASS':result=scoped
        if result:print(result);sys.exit(0)""")
sub('  if [[ $kind == ask && $install_request == 0 ]] && _zh_create_hint', '''  if [[ $kind == ask && $install_request == 0 ]] && _zh_create_hint''')
s=s.replace("^(安装|装个|重装|下载(一个|这个|那个)|升级|更新)|创建|新建|打开|启动应用|缓存|快取|备份到|上传|重命名|打包|解压","^(装个|重装|下载(一个|这个|那个)|升级|更新)|创建|新建|打开|启动应用|缓存|快取|备份到|上传|重命名|打包|解压")
s=s.replace("  if [[ $_zh_origin == (cloud|fix|learned|topic) && $_zh_ran == *' | '*", "  if [[ $_zh_origin == (cloud|fix|learned|topic) && $_zh_ran != 'find '* && $_zh_ran == *' | '*")
s=s.replace("  if [[ $kind == ask && ( -z $fallback", "  if [[ $kind == ask && ( -z $fallback")
s=s.replace("    elif [[ $q =~ '^[一-鿿A-Za-z0-9 ？?。]+$'","    elif [[ $q =~ '^[一-鿿A-Za-z0-9 ？?。]+$'")
Path('v9.zsh').write_text(s)
stage=s.replace("str(Path.home()/'.config/zsh/zh-auto')",repr(str(Path.cwd()))).replace("os.path.expanduser('~/.config/zsh/zh-auto')",repr(str(Path.cwd())))
for n in ['report9.py','media9.py','topics9.txt','tools9.txt']:stage=stage.replace('$HOME/.config/zsh/zh-auto/'+n,str(Path.cwd()/n))
Path('test9.zsh').write_text(stage)
w=Path('worker82.py').read_text().replace(sha('v82.zsh'),sha('v9.zsh')).replace('本地表达合计','V8 本地表达').replace("    print('真实执行样本'","""    print('V9 · 12,024 种组合查询 · 601,200 条组合表达 · 179 条工具配方 · 启用的自学主题',num("select count(distinct body) from skill where kind='topic9' and enabled=1"))
    print('真实执行样本'""")
Path('worker9.py').write_text(w)
Path('replay.zsh').write_text(Path('replay82.zsh').read_text().replace("'ATLAS '*|","'TOPIC '*|'ATLAS '*|"))
Path('verify9.py').write_text(Path('verify82.py').read_text().replace("('ATLAS '*|","('TOPIC '*|'ATLAS '*|"))

