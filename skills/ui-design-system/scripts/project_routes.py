"""检查项目内两个宿主的入口。仅显式 --apply 写入，保留用户的其他内容。"""
import argparse
import hashlib
from pathlib import Path
import re
import sys

ASSET = Path(__file__).resolve().parents[1]/'assets/project-routing.md'
START = '<!-- ui-design-system:start '
END = '<!-- ui-design-system:end -->'


def checksum(body):
    return hashlib.sha256(body.replace('\r\n', '\n').encode()).hexdigest()


def imports_agents(text):
    fence = None
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r' {0,3}' + fence[0] + '{' + str(len(fence)) + r',}\s*', line):
                fence = None
        elif match := re.match(r' {0,3}(`{3,}|~{3,})', line):
            fence = match[1]
        elif re.fullmatch(r' {0,3}@(?:\./)?AGENTS\.md[ \t]*', line):
            return True
    return False


def plan(path, body):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f'{path.name} 不是普通文件')
    before = path.read_bytes() if path.exists() else None
    text = (before or b'').decode('utf-8')
    eol = '\r\n' if '\r\n' in text else '\n'
    segment = f'{START}{checksum(body)} -->\n{body}\n{END}'.replace('\n', eol)
    imported = path.name == 'CLAUDE.md' and imports_agents(text)
    if '<!-- ui-design-system:' in text and (START not in text or END not in text):
        raise ValueError(f'{path.name} 存在损坏标记')
    if START in text or END in text:
        if imported or text.count(START) != 1 or text.count(END) != 1:
            raise ValueError(f'{path.name} 标记不完整、重复或与导入重叠')
        prefix, section = text.split(START)
        managed, suffix = section.split(END)
        header, sep, old = managed.partition(eol)
        if not sep or not old.endswith(eol) or header != checksum(old[:-len(eol)])+' -->':
            raise ValueError(f'{path.name} 片段已人工修改，请保留差异后合并')
        after = prefix + segment + suffix
    elif imported:
        after = text
    elif not text and path.name == 'CLAUDE.md':
        after = '@AGENTS.md\n'
    else:
        after = text + (eol * (1 if text.endswith('\n') else 2) if text else '') + segment + eol
    return before, after.encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', type=Path)
    parser.add_argument('--apply', action='store_true', help='写入目标应用的指令文件')
    parser.add_argument('--intake', action=argparse.BooleanOptionalAction, help='为使用本地验收程序的项目启用普通请求入口')
    args = parser.parse_args()
    if not args.app.is_dir():
        parser.error('请选择已存在的应用目录')
    body = ASSET.read_text(encoding='utf-8').strip()
    intake = ASSET.with_name('project-intake.md').read_text(encoding='utf-8').strip()
    changes = {}
    try:
        enabled = args.intake
        if enabled is None:
            enabled = any(
                path.is_file() and not path.is_symlink() and
                '## 受托处理页面请求' in path.read_text(encoding='utf-8').partition(START)[2].partition(END)[0]
                for path in (args.app/'AGENTS.md', args.app/'CLAUDE.md')
            )
        if enabled:
            body = intake + '\n\n' + body
        for name in ['AGENTS.md', 'CLAUDE.md']:
            path = args.app/name
            old, new = plan(path, body)
            if old != new:
                changes[path] = (old, new)
        for path, (old, new) in changes.items():
            print(path.name, '写入' if args.apply else '待更新')
            if args.apply:
                if path.is_symlink() or (old is not None and path.read_bytes() != old):
                    raise ValueError(f'{path.name} 内容已变更，停止写入')
                with path.open('xb' if old is None else 'wb') as file:
                    file.write(new)
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    return int(bool(changes) and not args.apply)


if __name__ == '__main__':
    sys.exit(main())
