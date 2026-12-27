"""Overlay for the interactive router. Never run a suggestion on lookup."""
import os,re,json,sqlite3
import engine82 as base
import grow9
from parse9 import product,norm,strip
from spec9 import command,title,HERE
from actions9 import action
with open(os.path.join(HERE,'recipes9.json'),encoding='utf8') as f:RECIPES,ALIASES=json.load(f)
def decide(db,scope,q,personal=False):
    if not db.execute("select 1 from rsi_pack where id='gpt78' and enabled=1").fetchone():return ''
    if not 2<=len(q)<=100 or re.search(r'[\x00-\x1f\x7f;&|¦`$<>\\{}()\[\]]',q):return ''
    if '并且' in q and re.search('小于|大于|超过|不足',q) and re.search('天|小时|周',q) and not re.search('删除|安装(?!包)|清理|修改为|上传|下载|移除|改名|执行|写入|移动|保存',q):
        return ''
    if re.search('先别|取消|先不|不用|不想|不准|不要|不需要|不希望|不执行|禁止|别查|别给|不查|别看|别帮|无需|不必|不许|然后|同时|顺便|再把|接着|并且|另外|之后再',q):return 'HOLD'
    custom=grow9.choose(db,scope,q)
    if custom:return custom
    prior=base.choose(db,q,scope,True)
    if prior or personal:return prior
    if db.execute('select 1 from rejected where scope=? and phrase=?',(scope,base.phrase(q))).fetchone():return 'HOLD'
    if re.search(r'密码|账号口令|凭据|令牌|密钥|私钥|token|secret|cookie|password|passwd|api.?key|验证码|手机号|\.env|\.ssh|\.aws|\.pem',q,re.I):return ''
    if re.search(r'安装|装个|装一下|转[换成为]|提取|导出|格式化输出|文件名|[a-zA-Z0-9]+\.[a-zA-Z]|pip|npm|brew|conda|cargo',q,re.I):
        plan=action(q)
        if plan:return plan
    if re.search('删除|卸载|清理|清空|覆盖|发给|重命名|写入|打包|上传|恢复|更新到|重新安装|重装|装一下|移动|替换|转成|转为|下载(?!目录|文件夹|缓存)|复制|强制|压缩成|解压|改为|改成|重置|打开|创建|新建|运行程序',q):return ''
    s=strip(norm(q))
    for form in (s,base.canon(q)):
        i=ALIASES.get(form)
        if i is not None:
            category,t,c=RECIPES[i]
            return 'TOPIC '+category+' · '+t+'\t'+c
    if re.fullmatch('(?:git|仓库|分支|代码库|这个|当前|本地|在|里|下|一共|有|总共|多少|几个|的|本机|个|数量|总数|统计|数)+',s) and '本地分支' in s and re.search('数量|多少|总数|几个|分支数',s):
        return 'TOPIC 本地分支计数\tgit branch --list | wc -l'
    if re.search('安装(?!文件|过|位置|路径|包|前缀|的|目录|统计|了)|用法|帮助|指令示例',q):return ''
    from roles9 import parse
    parts=product(q) or parse(q)
    if not parts and '进程' in s and re.search('合计|总和|加起来|按用户|内存总|分别|常驻内存.*多少|占了多少',s):return 'HOLD'
    if parts:
        d,o,c,v,r,n=parts
        if d=='files' and c=='any' and r=='here' and v in ('list','count') and db.execute('select 1 from e8 where phrase=?',(base.key8(q),)).fetchone():return ''
        if d=='ps' and o=='all' and c=='any' and v in ('memtop','cputop') and re.fullmatch(r'(?:cpu|内存)(?:占用率?|使用率?)?前[1-9][0-9]{0,2}个进程',s):return ''
        # Existing, short range-free local plans take priority over equivalent wrappers.
        if d=='files' and v in ('count','list') and r=='here' and c=='any' and re.fullmatch('(?:统计|查找|找出|列出)?(?:当前目录|当前文件夹|这里)?(?:下|里)?的?(?:word|excel|step|ppt|pdf|txt|[a-z0-9]{1,5})文件(?:数量|有几个|有多少个)?',s):return ''
        if d=='git' and o=='head' and c in ('recent','month') and v=='count' and re.fullmatch('统计(?:最近|近|过去).+?(?:git)?提交',s):return ''
        return 'TOPIC '+title(d,o,c,v).split(' · ')[0]+' · '+title(d,o,c,v).split(' · ')[1].replace('10',str(n)).replace('十名',str(n)+'名')+'\t'+command(*parts)
    # Never silently drop an aggregate or a requested restriction.
    if re.search('分组|中位数|总字节|平均大小|平均体积|按.+计数|按.+汇总|同名文件|合计大小|总大小|每个目录|每个文件夹|每个作者|按作者|占用总和|各有多少|按月份|每个月|按年份|按星期几|加起来多大|过期的镜像',s):return 'HOLD'
    return ''
def local(path,q,personal=False):
    scope=base.hashlib.sha256((os.getcwd()+'\0'+os.environ.get('PATH','')+'\0'+os.environ.get('CONDA_PREFIX','')).encode()).hexdigest()[:24]
    try:
        db=base.dbread(path);db.execute('begin')
        hit=decide(db,scope,q,personal)
        if hit:return hit
        return base.choose(db,q,scope,personal)
    except (ValueError,OSError,sqlite3.Error):return ''
