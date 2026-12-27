"""Anchored local transformations, diagnostics, guarded installs, and conversions."""
import re,os,shutil
from personal82 import FILE,IDENT
from grow9 import PRIVATE
def action(q):
    s=re.sub(r'^(?:(?:请|请问|帮忙|你帮我|麻烦你|麻烦|能不能|我想|帮我|给我|我需要|请你|替我|我想要)\s*)+','',q.strip()).rstrip(' ？?。！!吧呀呢')
    pkg=r'[a-zA-Z][a-zA-Z0-9_.+-]{0,48}'
    m=re.fullmatch(r'(?:用|通过|使用)?\s*(brew|homebrew|pip3?|uv|npm|pnpm|yarn|pipx|cargo|conda)\s*(?:来)?(?:安装一下|安装|装上|装一下|装个|装)\s*('+pkg+')',s,re.I)
    if m:
        pm,name=m.groups()
        if '..' in name:return
        pm=pm.lower()
        if pm in ('homebrew','brew'):return
        install={'pip':'python3 -m pip install','pip3':'python3 -m pip install','uv':'uv pip install','npm':'npm install','pnpm':'pnpm add','yarn':'yarn add','pipx':'pipx install','cargo':'cargo install','conda':'conda install'}
        if name.lower() in ('python','pip','pip3','brew','npm','conda','uv','yarn','cargo','pnpm','pipx'):return
        return 'OPS 核对包名与环境\t'+install[pm]+' '+name
    m=re.fullmatch(r'(?:用|通过|使用)?\s*(pip3?|npm|brew|homebrew|conda|cargo)\s*(?:检查|查询|查看|看看|查查|查一下|查)?\s*('+pkg+')\s*的?(安装信息|详情|信息|版本列表|可用版本|依赖树|依赖|文件列表|安装路径|安装前缀)',s,re.I)
    if m:
        pm,n,v=m.groups()
        t={'pip3':'pip','homebrew':'brew'}.get(pm.lower(),pm.lower())
        k={'安装信息':'信息','详情':'信息','可用版本':'版本列表','安装前缀':'安装路径'}.get(v,v)
        base={'pip':{'信息':'python3 -m pip show','文件列表':'python3 -m pip show -f','版本列表':'python3 -m pip index versions'},'brew':{'信息':'brew info','依赖':'brew deps','依赖树':'brew deps --tree','安装路径':'brew --prefix','文件列表':'brew list --verbose'},'npm':{'信息':'npm view','依赖':'npm view','版本列表':'npm view'},'conda':{'信息':'conda search --info','版本列表':'conda search'},'cargo':{'信息':'cargo info'}}[t].get(k)
        if base:return 'TOPIC 软件包查询\t'+base+' '+n+({'依赖':' dependencies','版本列表':' versions'}.get(k,'') if t=='npm' else '')
    if re.search(r'[a-zA-Z0-9._+-]\s+[a-zA-Z0-9._+-]',s):return
    s=re.sub(r'\s+','',s)
    m=re.fullmatch(r'(?:把|将|从)?('+FILE+r')(?:文件)?(?:里|中)?(?:的)?(?:提取(?:出)?(?:音频)?(?:为|成)?|转成|转为|转换为|转换成|导出为)(?:一个)?('+FILE+r'|[a-zA-Z0-9]{2,5})(?:格式|音频|图片)?',s,re.I)
    if m:
        import media9
        f,dst=m.groups();out=dst if '.' in dst else 'auto';dst=dst.split('.')[-1].lower()
        tool=media9.bin_for(f.split('.')[-1].lower(),dst)
        if not tool or PRIVATE.search(f):return
        if not os.path.isfile(f) or os.path.islink(f):return 'ASK 请确认源文件是当前目录的普通文件。'
        if not shutil.which(tool):return 'ASK 当前环境未找到 '+tool+'，请先核对依赖。'
        y=f.rsplit('.',1)[0]+'.'+dst if out=='auto' else out
        if os.path.lexists(y):return 'ASK 同名输出已经存在，请指定新文件名。'
        return 'OPS 保留源文件，不覆盖\tzh-media '+f+' '+dst+' '+out
    m=re.fullmatch(r'(?:把|将|从)?(?:当前目录|这里|当前文件夹|这个目录|这个文件夹)?(?:下|里|中)?的?(?:所有|全部|这些|批量)([a-zA-Z0-9]{2,5})(?:文件|视频|图片)?(?:都|全部|批量)?(?:提取音频为|转成|转为|转换为|转换成|提取为)([a-zA-Z0-9]{2,5})(?:格式|音频|图片)?',s,re.I)
    if m:
        import media9
        src,dst=[x.lower() for x in m.groups()];tool=media9.bin_for(src,dst)
        if not tool:return
        if not shutil.which(tool):return 'ASK 批量转换需要 '+tool+'，本机未找到该工具。'
        return 'OPS 仅本层，执行前另需确认\tzh-media all:'+src+' '+dst+' auto'
    if re.fullmatch(r'(?:把|将|从)?(?:当前目录|这里|当前文件夹|这个目录|这个文件夹)?(?:下|里|中)?的?(?:所有|全部|这些)?视频(?:都|全部|批量)?(?:提取成音频|提取音频|转成音频|提取声音)',s):
        return 'ASK 请补充输入和输出格式，例如“把这里所有MP4转成MP3”。批量转换仅处理当前层。'
    m=re.fullmatch(r'(?:检查|验证|校验|看看|查看|显示|查一下|列出|统计|给|将|把)?(?:文件)?('+FILE+r')(?:文件)?(?:的|是否|里|中)?(是否有效|语法是否正确|是否为有效JSON|JSON格式|JSON是否合法|格式化输出|排序去重|去重排序|按数字排序|按数值排序|非空行数|重复行|重复行数量|详细元数据|图片尺寸|分辨率|文件类型|压缩包内容|内的文件列表|音视频信息|媒体信息|有多少行|有多少字节|前[1-9][0-9]{0,3}行|最后[1-9][0-9]{0,3}行)',s,re.I)
    if m:
        f,k=m.groups()
        if PRIVATE.search(f) or not os.path.isfile(f) or os.path.islink(f):return
        flags={'排序去重':'sort -u','去重排序':'sort -u','按数字排序':'sort -n','按数值排序':'sort -n','详细元数据':'mdls','图片尺寸':'sips -g pixelWidth -g pixelHeight','分辨率':'sips -g pixelWidth -g pixelHeight','文件类型':'file','音视频信息':'ffprobe -v error -show_format -show_streams','媒体信息':'ffprobe -v error -show_format -show_streams','有多少行':'wc -l','有多少字节':'wc -c'}
        if k in flags:cmd=flags[k]+' '+f
        elif k in ('非空行数','重复行','重复行数量'):cmd={'非空行数':"awk 'NF{n++} END{print n+0}' "+f,'重复行':'sort '+f+' | uniq -d','重复行数量':'sort '+f+' | uniq -d | wc -l'}[k]
        elif k in ('压缩包内容','内的文件列表') and f.lower().endswith(('.zip','.tar','.tar.gz','.tgz')):cmd=('unzip -l ' if f.lower().endswith('.zip') else 'tar -tf ')+f
        elif k.endswith('行') and re.search('[0-9]',k):cmd=('head' if '前' in k else 'tail')+' -n '+re.search('[0-9]+',k)[0]+' '+f
        elif f.lower().endswith('.json') and re.fullmatch(r'是否有效|语法是否正确|是否为有效JSON|JSON格式|JSON是否合法|格式化输出',k,re.I):cmd='python3 -m json.tool '+f
        else:return
        return 'TOPIC 文件处理\t'+cmd
