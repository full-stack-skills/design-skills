"""同机复核，绑定规范、技术栈与原图。不会启动宿主、上传文件或判定视觉通过。"""
import argparse
import json
from pathlib import Path
import re
import secrets
import shutil
import sys

from verify_shots import compare, digest, handoff, verify


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), 'JSON 字段重复')
    return data


def load(path):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= 4*1024*1024,
            '缺少普通文件或文件过大')
    data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)
    require(isinstance(data, dict), '需要 JSON 对象')
    return data


def write(path, data):
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write('\n')


def excerpt(app, spec):
    # 仅使用操作人显式选取的项目内文本行，禁止根据回复中的路径读取文件。
    match = re.fullmatch(r'([^:\n]+):(\d+)-(\d+)', spec)
    require(match, '设计依据格式为 相对路径:起始行-结束行')
    rel = Path(match[1])
    require(not rel.is_absolute() and '..' not in rel.parts and
            not any(p.startswith('.') for p in rel.parts) and
            rel.suffix.lower() in {'.md','.css','.scss','.less','.vue','.ts','.tsx','.jsx','.js','.astro'},
            '仅接受项目内的设计文档和主题文件')
    path = app
    for part in rel.parts:
        path = path / part
        require(not path.is_symlink(), '不能使用链接')
    require(path.is_file() and path.stat().st_size <= 4*1024*1024, '设计依据不可用')
    lines = path.read_text(encoding='utf-8').splitlines()
    start, end = int(match[2]), int(match[3])
    require(1 <= start <= end <= len(lines) and end-start < 30, '设计依据超出行范围')
    body = '\n'.join(lines[start-1:end]).strip()
    require(0 < len(body) <= 4096, '请选择有内容的短段落')
    return {'location':spec, 'body':body, 'sha256':digest(path)}


def materials(args, batch, shots):
    report = load(args.source/'report.json')
    require('stack_sha256' in report, '需使用本轮关联 stack.json 的报告')
    stack = load(args.source/'stack.json')
    rules = {f'R{i}':excerpt(args.app, spec) for i,spec in enumerate(args.rule, 1)}
    guides = {}
    require(stack.get('routes'), '缺少专项路由')
    for i,(name,status) in enumerate(stack['routes'].items(), 1):
        require(status == 'found' and name not in stack.get('excluded_routes', []),
                '缺少匹配专项或命中排除项，请核对授权的技能目录')
        body = stack['guides'][name]['body'].strip()
        require(body, '缺少专项正文')
        guides[f'G{i}'] = {'name':name,'excerpt':body[:1200]}
    versions = {k:v['resolved'] for k,v in stack['packages'].items() if v.get('resolved')}
    require(versions, '缺少已解析版本')
    records = {}
    for row in report['views'] + report.get('resize', []):
        records[row['screenshot']] = {k:row[k] for k in
            ('viewport','issues','items','anchor','fresh','leftEdges','gutters','overflow','typography','placeholderRisk','rootFont','focusTop','focusOverflow','documentHeight','brokenImages','failedResources','initialIssues','controlCount','unresolvedComponents','undefinedControls') if k in row}
    return dict(batch=batch, sender=args.sender, reviewer=args.reviewer, sender_visual='未目视',
                source_sha256=digest(args.source/'report.json'), stack_sha256=report['stack_sha256'],
                originals=shots['screenshots'], rules=rules, guides=guides, versions=versions,
                excluded=stack.get('excluded_routes',[]), measures=records)


def validate_reply(brief, reply):
    require(set(reply)=={'batch','reviewer','basis','observations'}, '回复字段不符')
    require(reply['batch']==brief['batch'] and reply['reviewer']==brief['reviewer'], '批次或复核者不符')
    for key, expected in [('basis',set(brief['rules']) | set(brief['guides'])),
                          ('observations',set(brief['originals']))]:
        values = reply[key]
        require(isinstance(values,dict) and set(values)==expected, '设计依据或原图未逐项覆盖')
        for text in values.values():
            require(isinstance(text,str) and 3 <= len(text.strip()) <= 1200 and
                    not re.search(r'未目视|未打开|无法看图|看不到图片|未复核|^占位符$|只(?:有|看到|见)占位符|仅见占位符|无法辨认整张图|未能看|无法查看|未能打开|unsupported image|^pending$',
                                  text.strip(), re.I), '请保留待复核状态，不接受空白或未看图的回复')


def prompts(args, brief):
    """输出本机使用的自然语言指令。仅在 check 核对成功后给出回读指令。"""
    folder = args.folder.resolve()
    context = json.dumps(str(folder/'brief.json'),ensure_ascii=False)
    common = ('请核对这批前端页面验收材料。按给定完整路径直接读取，'
              '不要列目录、搜索源码、联网、改文件、执行脚本或重拍。'
              f'先读 {context} ，逐项引用本批设计依据和框架专项。')
    if args.action == 'check':
        receipt = json.dumps(str(folder/'receipt.json'),ensure_ascii=False)
        return {'readback':common+f'然后只读已在采集端核对的 {receipt} 。请简述复核者、'
                '仍存在的问题及未验证项，明确本会话未目视。不要打开图片或重新校验摘要。'}
    first = {}
    for name, row in brief['originals'].items():
        first.setdefault(row['sha256'],name)
    images = '、'.join(first.values())
    scope = '仅代表图的' if getattr(args,'automatic',False) else '包括同图引用在内的所有'
    method = ('各用一次 view_image。仅用两次独立的 cat 分别读主技能和 brief.json，'
              '均用完整绝对路径，不运行其他命令。' if brief['reviewer']=='codex'
              else '用 Read 逐个打开代表图，每张仅一次。')
    return {
        'sender':common+'这是仅测量任务。只读这一个文件，按测量列出偏差、批次和待交接文件名。'
                 f'本轮未目视，不开图，请说明需要由 {brief["reviewer"]} 复核。',
        'reviewer':common+f'请接手原图复核。按清单在 {json.dumps(str(folder/"originals"),ensure_ascii=False)} '
                   f'只看这些代表图，{method}不解码，不复开。代表图为 {images}。'
                   '未看全就说明缺口并停止。'
                   '看全时请仅返回一个 JSON 对象，字段为 batch 和 reviewer（沿用清单值）、'
                   f'basis（各 R 和 G 编号映射到具体约束）、observations（{scope}完整 PNG 文件名'
                   '映射到一句可见事实及问题）。',
    }


def transfer(args):
    folder = args.folder
    require(args.sender != args.reviewer, '交接需不同宿主')
    require(not folder.is_symlink() and not args.source.is_symlink(), '不能使用链接目录')
    shots = verify(args.source, require_batch=True)
    original = folder/'originals'
    if args.action == 'prepare':
        brief = materials(args, secrets.token_hex(8), shots)
        folder.mkdir(mode=0o700)
        try:
            handoff(args.source, original, shots)
            compare(original, shots)
            write(folder/'brief.json',brief)
        except Exception:
            shutil.rmtree(folder)
            raise
    else:
        brief = load(folder/'brief.json')
        require(brief == materials(args,brief['batch'],shots), '规范、材料、宿主或源报告已变更')
        compare(original, shots)
        receipt = folder/'receipt.json'
        if args.action == 'receive':
            reply = load(args.reply)
            validate_reply(brief, reply)
            write(receipt, dict(sender_visual='未目视', sender=args.sender,
                                brief_sha256=digest(folder/'brief.json'), feedback=reply))
        else:
            result = load(receipt)
            require(result['sender_visual']=='未目视' and result['sender']==args.sender and
                    result['brief_sha256']==digest(folder/'brief.json'), '回执与交接材料不一致')
            require(result['feedback']==load(args.reply), '原始复核意见与回执不一致')
            validate_reply(brief, result['feedback'])
    if args.prompts:
        print(json.dumps(prompts(args, brief),ensure_ascii=False))
        return
    print(f"批次 {brief['batch']}，原图 {len(brief['originals'])} 张。仅核对材料，发起方未目视。")


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','receive','check'])
    parser.add_argument('source',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--app',required=True,type=Path)
    parser.add_argument('--rule',required=True,action='append')
    parser.add_argument('--sender',choices=['claude-code','codex'],default='claude-code')
    parser.add_argument('--reviewer',choices=['claude-code','codex'],default='codex')
    parser.add_argument('--reply',type=Path)
    parser.add_argument('--prompts',action='store_true',help='输出仅在本机使用的分工指令，包含绝对路径')
    args=parser.parse_args()
    if args.prompts and args.action=='receive':
        parser.error('请在 prepare 或 check 时生成指令')
    if (args.action!='prepare') != bool(args.reply):
        parser.error('receive 和 check 均需使用独立保存的 --reply 原始反馈')
    try:
        transfer(args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit('未完成。'+(str(exc) if type(exc) is ValueError else '请检查参数、材料和目标目录。'))
