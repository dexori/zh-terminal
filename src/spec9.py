"""Semantic units and operator names. Forms are shared by the compiler and parser."""
import os,json
HERE=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE,'families9.json'),encoding='utf-8') as f:F=json.load(f)
def choices(s):
    return {x.split(':')[0]:x.split(':')[1].split('/') for x in s.split()}
FT=choices('''any:全部/所有/所有的/每个
day:最近一天修改过的/24小时内改过的/过去24小时变动的/一天内更新的
week:最近7天修改过的/近七天改过的/过去一周更新的/一周内有改动的
old:超过30天没改的/30天前最后修改的/一个月没动过的/三十天没更新的
empty:空的/零字节的/大小为0的/没有内容的
nonempty:非空的/有内容的/不为空的/不是空的
hidden:文件名隐藏的/隐藏的/名字以点开头的/点开头的
visible:非隐藏的/名字不以点开头的/文件名可见的/不含隐藏文件名的
big:大于100MB的/超过100兆的/100M以上的/比100M大的
small:小于1MB的/不足1兆的/不到1M的/比1M小的''')
FV=choices('''list:文件列表/清单/有哪些/都在哪/都有什么
count:数量/一共有几个/有多少个/总数/有多少份/一共有多少
size:总大小/总共占多少空间/一共多大/加起来多大/合计大小/总字节数
avg:平均大小/平均多大/平均字节数/每个平均多大
median:大小中位数/文件体积中位数/文件大小的中位数/中位大小
largest:最大的10个/体积前十名/按大小排前10/最大的十个/最占空间的十个
smallest:最小的10个/体积最小的十个/从小到大取前十/最小的十个
newest:最近修改的10个/最新的十个/最后更新的十个/最近改过的十个
oldest:最久没改的10个/最早修改的十个/按修改时间正序前十/最老的十个
dirs:按目录统计数量/按所在目录计数/每个文件夹各有几个/按文件夹统计个数
usage:按目录汇总大小/按文件夹统计大小/每个目录占多少空间/按目录算总大小
ext:按扩展名统计数量/后缀分布/按后缀分组计数/各扩展名分别有多少
extsize:按扩展名汇总大小/各后缀总大小/按后缀统计大小/按扩展名算总大小
months:按修改月份统计数量/按最后修改月份计数/修改月份分布/按修改月分组统计
names:有哪些同名文件/重复文件名/同名文件列表/名字重复的有哪些''')
ROOTS=choices('''here:当前目录/当前文件夹/这里/这个目录/本目录/这个文件夹/项目目录/整个目录/整个文件夹/当前路径
top:当前目录第一层/本层/当前层/这一层/仅当前目录/本级目录/当前目录不递归
desktop:桌面/桌面目录/桌面文件夹
downloads:下载目录/下载文件夹/下载文件夹里/downloads目录
documents:文稿目录/文稿文件夹/文档目录/documents目录''')
GIT=choices('''head:Git当前分支/本分支/当前分支/当前Git分支
all:Git所有分支/整个仓库所有分支/全部Git分支/所有分支
local:Git本地分支/所有本地分支/全部本地分支
remote:Git远程分支/本地跟踪的远程分支/所有远程跟踪分支
tags:Git标签可达的/所有标签可达的/从标签能追溯到的''')
GT=choices('''any:所有提交/提交/全部提交/提交记录
merge:合并提交/merge提交/合并记录
plain:非合并提交/普通提交/不含合并的提交
recent:最近7天的提交/近七天的提交/过去一周的提交
month:最近30天的提交/近三十天的提交/过去30天的提交
year:今年的提交/本年度提交/今年以来的提交
today:今天的提交/今日提交/今天提交的记录
roots:根提交/无父提交的记录/初始提交
firstparent:第一父链提交/沿第一父节点的提交/主线提交''')
GV=choices('''count:总数/有多少次/一共多少条/次数
authors:按作者计数/按作者统计次数/每个人提交了几次/作者排行
people:作者人数/有几个不同作者/一共多少位作者/不同作者数量
committers:按提交者计数/按提交者统计次数/提交者排行
months:按月份统计次数/按月计数/每月数量/月度分布
years:按年份统计次数/按年计数/每年数量/年度分布
days:按天统计次数/按日期计数/每日数量/每天有几次
weekdays:按星期几统计/星期分布/周几最活跃/按星期计数
hours:按小时统计/时段分布/哪个小时最活跃/按钟点计数
first:最早一次/第一条/最早的一笔/最早的是哪次
last:最近一次/最后一条/最新一条/最近的一笔
subjects:标题清单/所有标题/标题列表/每条的标题
ids:完整哈希列表/哈希清单/所有提交ID
active:活跃天数/有提交的天数/有多少天提交过
pairs:按作者和月份计数/每人每月数量/按月份和作者统计次数''')
PS=choices('''all:系统进程/所有进程/全部进程/系统所有进程/当前进程列表
mine:当前用户进程/我的进程/当前账号的进程/我启动的进程
other:其他用户进程/别的用户的进程/非当前用户的进程
root:root进程/root用户的进程/超级用户进程
tty:有终端的进程/关联终端的进程/带终端的进程
daemon:没有终端的进程/无终端进程/不带终端的进程
run:运行状态的进程/正在运行状态的进程/R状态进程/可运行进程
sleep:休眠进程/休眠中的进程/睡眠进程/睡眠状态的进程
zombie:僵尸进程/僵死进程/zombie进程
stopped:已暂停的进程/暂停状态的进程/停止状态的进程''')
PT=choices('''any:全部/所有/所有的
python:Python相关的/程序名含python的/Python程序的
node:Node相关的/程序名含node的/Node程序的
heavy:常驻内存超过100M的/占用内存大于100MB的/内存超过100兆的
busy:CPU超过10%的/CPU占用大于10%的/CPU使用率超过百分之十的
idle:CPU为零的/CPU使用率为0的/CPU为0的''')
PV=choices('''count:总数/有多少个/数量/一共几个
list:明细/详细清单/详细列表
rss:常驻内存合计/总共占了多少内存/内存占用总和/总内存占用
cpu:CPU使用率合计/加起来占多少CPU/CPU总占用
memtop:内存前十名/常驻内存最高的10个/最吃内存的十个/占用内存最多的10个
cputop:CPU前十名/CPU最高的10个/最吃CPU的十个/占用CPU最多的10个
users:按用户统计数量/每个用户各有几个/按账号计数
parents:按父进程分组计数/按父进程统计数量/各父进程有几个子进程
programs:按程序名计数/按可执行文件名统计/按程序分组统计
states:按状态分组统计/状态分布/每种状态有几个
userusage:按用户汇总内存/每个用户的内存占用/按用户统计常驻内存
progusage:按程序汇总内存/每种程序的内存占用/按进程名统计常驻内存''')
DOM={'files':({k:a for k,(a,x) in F.items()},FT,FV),'git':(GIT,GT,GV),'ps':(PS,PT,PV)}
def valid(domain,obj,cond,view,distinct=False):
    if domain not in DOM:return False
    a,b,c=DOM[domain]
    if obj not in a or cond not in b or view not in c:return False
    if not distinct:return True
    if domain=='files' and cond=='empty' and view in ('size','median','avg','largest','smallest','usage','extsize'):return False
    if domain=='files' and len(F[obj][1])<2 and view in ('ext','extsize'):return False
    if domain=='ps' and (obj in ('root','mine') and view in ('users','userusage') or obj in ('run','sleep','zombie','stopped') and view=='states' or cond=='idle' and view in ('cpu','cputop')):return False
    return True
def command(d,o,c,v,r='here',n=10):
    if not valid(d,o,c,v) or r not in ROOTS or d!='files' and r!='here' or not 1<=n<=9999:raise ValueError('不支持的参数')
    return 'zh-report '+d+' '+o+' '+v+(' --filter '+c if c!='any' else '')+(' --root '+r if r!='here' else '')+(' --limit '+str(n) if n!=10 else '')
def title(d,o,c,v):
    a,b,z=DOM[d]
    return (a[o][0]+b[c][0] if d=='git' else (b[c][0] if c!='any' else '')+a[o][0])+' · '+z[v][0]

