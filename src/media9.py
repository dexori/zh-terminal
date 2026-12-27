"""Explicit user-run local conversions. Never overwrite input or output."""
import os,sys,shutil,subprocess,tempfile,re,stat
from pathlib import Path
AUDIO={'mp3','wav','flac','m4a','aac','ogg'}
IMAGE={'png','jpg','jpeg','tiff','bmp','gif','heic'}
VIDEO={'mp4','mkv','mov','avi','webm','m4v','flv','wmv','mpg','mpeg'}
def bin_for(src,dst):
    if src in VIDEO|AUDIO and dst in AUDIO and src!=dst:return 'ffmpeg'
    if src in IMAGE and dst in IMAGE and src!=dst:return 'sips'
def main(args):
    if len(args)!=3:raise ValueError('用法 zh-media 输入文件或 all:mp4 目标格式 输出文件或 auto')
    target,dst,out=args
    batch=target.startswith('all:')
    src=target[4:] if batch else Path(target).suffix.lower().strip('.')
    tool=bin_for(src,dst)
    if not tool:raise ValueError('格式组合暂不支持')
    if batch and out!='auto':raise ValueError('批量输出仅支持保留原文件名')
    if not batch and not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,80}',target):raise ValueError('仅支持当前目录中的简单文件名')
    if out!='auto' and (not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,80}',out) or Path(out).suffix.lower()!='.'+dst):raise ValueError('请核对输出文件名')
    inputs=sorted(x for x in Path('.').iterdir() if not x.name.startswith('.') and x.suffix.lower()=='.'+src) if batch else [Path(target)]
    if not inputs:raise ValueError('没有匹配文件')
    jobs=[];seen=set()
    for x in inputs:
        y=x.with_suffix('.'+dst) if out=='auto' else Path(out)
        if x.is_symlink() or not x.is_file() or y.is_symlink() or y.exists() or y.name.casefold() in seen:raise ValueError('源文件无效或存在同名输出，未覆盖')
        seen.add(y.name.casefold());jobs.append((x,y))
    if not shutil.which(tool):raise ValueError('当前环境缺少 '+tool)
    if batch:
        print('仅当前目录，共',len(jobs),'项，保留原文件。')
        for x,y in jobs[:10]:print(repr(str(x)),'→',repr(str(y)))
        if not sys.stdin.isatty() or input('输入 yes 开始转换，其他输入取消。')!='yes':return 130
    for x,y in jobs:
        with tempfile.TemporaryDirectory(dir='.') as d:
            tmp=Path(d)/('new.'+dst)
            cmd=['sips','-s','format',{'jpg':'jpeg'}.get(dst,dst),'./'+str(x),'--out',str(tmp)] if tool=='sips' else ['ffmpeg','-nostdin','-n','-v','error','-protocol_whitelist','file,pipe','-i','./'+str(x),'-map','0:a:0','-vn',str(tmp)]
            subprocess.run(cmd,check=True)
            if not tmp.is_file() or not tmp.stat().st_size:raise ValueError('转码未生成有效输出')
            os.link(tmp,y)
            print('生成',repr(str(y)))
    return 0
if __name__=='__main__':
    try:sys.exit(main(sys.argv[1:]))
    except (ValueError,OSError,subprocess.SubprocessError,EOFError) as e:print('转换停止',str(e),file=sys.stderr);sys.exit(1)
