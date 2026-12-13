"""Run a supported helper only after the latest-release check/update succeeds."""
import argparse
from pathlib import Path
import subprocess
import sys
from ensure_latest import ensure

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('helper',choices=['check_runtime.py','read_input.py','workbook_portable.py','workbook.mjs'])
parser.add_argument('arguments',nargs=argparse.REMAINDER)
args=parser.parse_args()
try:
    root=Path(__file__).resolve().parents[1]
    result=ensure(root)
    if not result['ready']:raise RuntimeError('无法确认当前正式最新版 / Latest stable version not confirmed')
    print('Version: '+result['local_version']+'; '+result['status'],file=sys.stderr)
    if result['updated']:
        print('请重新读取更新后的 Skill 规则再重试 / Reload the updated skill instructions before retrying.',file=sys.stderr)
        sys.exit(2)
    sys.exit(subprocess.call([sys.executable if args.helper.endswith('.py') else 'node',str(root/'scripts'/args.helper),*args.arguments]))
except Exception as exc:
    print('已暂停 / Stopped: '+str(exc),file=sys.stderr);sys.exit(1)
