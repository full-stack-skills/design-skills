"""核对已采集的原始图片，输出交接清单。不会打开浏览器或作视觉判断。"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import shutil


ISSUES = {'insufficient-gutter','left-mismatch','alignment-unavailable','items-not-visible','http-error','resource-error','unresolved-component','page-error','document-overflow',
          'broken-image','timeout','browser-error','resize-mismatch'}


def digest(path):
    sha=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(131072),b''):
            sha.update(chunk)
    return sha.hexdigest()


def verify(root, require_batch=False):
    report=root/'report.json'
    if report.is_symlink() or not report.is_file() or report.stat().st_size>4*1024*1024:
        raise ValueError('缺少有效报告')
    data=json.loads(report.read_text(encoding='utf-8'))
    if not isinstance(data,dict) or data.get('error') or not data.get('views'):
        raise ValueError('截图未完成')
    if 'stack_sha256' in data:
        stack=root/'stack.json'
        if stack.is_symlink() or not stack.is_file() or digest(stack)!=data['stack_sha256']:
            raise ValueError('本轮技术栈材料缺失或不一致')
    if require_batch and 'requested' not in data:
        raise ValueError('旧报告无法证明视口齐全，请重新采集')
    if 'requested' in data:
        requested=data['requested']
        if not isinstance(requested,dict) or not requested.get('views'):
            raise ValueError('缺少请求视口')
        for key in ('views','resize'):
            items=data.get(key,[])
            if (not isinstance(items,list) or any(not isinstance(v,dict) for v in items)
                    or [v.get('viewport') for v in items]!=requested.get(key)):
                raise ValueError('报告未包含全部请求视口或缩窗顺序不同')
    shots={}
    for key,prefix in [('views',''),('resize','resize-')]:
        for item in data.get(key,[]):
            if not isinstance(item,dict):
                raise ValueError('无效视口记录')
            w,h=item['viewport']
            if not all(type(v) is int and 0<v<=9999 for v in (w,h)):
                raise ValueError('尺寸异常')
            name=f'{prefix}{w}x{h}.png'
            if name in shots or item['screenshot']!=name:
                raise ValueError('截图重名或路径与视口不匹配')
            path=root/name
            if path.is_symlink() or not path.is_file():
                raise ValueError('原始文件缺失或是链接')
            with path.open('rb') as f:
                if f.read(8)!=b'\x89PNG\r\n\x1a\n':
                    raise ValueError('PNG 文件头不匹配')
            sha=digest(path)
            if sha!=item.get('sha256'):
                raise ValueError('摘要缺失或不一致，使用新版重新采集')
            issues=item['issues']
            if not isinstance(issues,list) or any(code not in ISSUES for code in issues):
                raise ValueError('未知问题代码，不导出自由文本')
            shots[name]={'sha256':sha,'issues':item['issues']}
    return {'review':'pending','screenshots':shots}


def handoff(root, output, result):
    """只复制本次核验的文件，输出目录必须为新目录。"""
    if output.exists() or output.is_symlink():
        raise ValueError('交接目录已存在，保留原内容')
    output.mkdir(mode=0o700)
    try:
        for name, record in result['screenshots'].items():
            dest=output/name
            shutil.copyfile(root/name,dest,follow_symlinks=False)
            if dest.is_symlink() or digest(dest)!=record['sha256']:
                raise ValueError('交接期间原图发生变化，请重新核验')
        (output/'shots.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    except Exception:
        shutil.rmtree(output)
        raise


def compare(output, result):
    """以源报告及原图为准，同时检查交接清单和文件。"""
    shots=result['screenshots']
    if output.is_symlink() or {p.name for p in output.iterdir()} != set(shots) | {'shots.json'}:
        raise ValueError('交接目录文件不一致')
    manifest=output/'shots.json'
    if (manifest.is_symlink() or not manifest.is_file() or manifest.stat().st_size>4*1024*1024
            or json.loads(manifest.read_text(encoding='utf-8')) != result):
        raise ValueError('交接清单不一致')
    for name, record in shots.items():
        path=output/name
        if path.is_symlink() or not path.is_file() or digest(path)!=record['sha256']:
            raise ValueError('交接原图不一致')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--compare',type=Path,help='将交接目录与源报告和原图逐项比对')
    group.add_argument('--handoff',type=Path,help='导出到全新目录，不带源码、技能正文或个人路径')
    args=parser.parse_args()
    try:
        result=verify(args.folder, bool(args.handoff or args.compare))
        if args.compare:
            compare(args.compare,result)
        if args.handoff:
            handoff(args.folder,args.handoff,result)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        sys.exit('未验证。'+(str(exc) if type(exc) is ValueError else '请核对报告格式和原图文件。'))
    print(json.dumps(result,ensure_ascii=False,indent=2))
