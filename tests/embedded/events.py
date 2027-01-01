#!/usr/bin/env python3
"""Dispatch real Forge server events against the built jar in two isolated copies of the save."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT/'build'
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--libraries', type=Path, default=os.environ.get('HW_MC_LIBRARIES'))
p.add_argument('--jar', type=Path, default=BUILD/'Hongwan-0.1.0.jar')
p.add_argument('--template', type=Path, default=BUILD/'template')
a = p.parse_args()
if not a.libraries or not a.libraries.is_dir():
    p.error('Provide --libraries or set HW_MC_LIBRARIES.')
if not a.jar.is_file() or not (a.template/'hongwan.story').is_file():
    p.error('Run build.py first or specify --jar and --template')
jars = sorted(a.libraries.resolve().rglob('*.jar'))
first = [x for x in jars if x.name in ('client-1.20.1-20230612.114412-srg.jar',
                                      'client-1.20.1-20230612.114412-extra.jar')]
rest = [x for x in jars if not x.name.startswith(('client-1.20.1', 'forge-1.20.1-47.4.29-client',
        'guava-25.', 'commons-io-2.4.', 'jopt-simple-6.', 'gson-2.10.jar', 'mixin-', 'log4j-slf4j-impl-'))]
if len(first) != 2:
    p.error('Expected the 1.20.1 SRG and extra jars')
binary = Path(os.environ['JAVA_HOME'])/'bin' if 'JAVA_HOME' in os.environ else Path()
(BUILD/'embedded').mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=BUILD/'embedded', prefix='events-') as temp:
    sandbox = Path(temp)
    src = sandbox/'hongwan.jar'
    shutil.copyfile(a.jar, src)
    print('Testing', a.jar.name, hashlib.sha256(src.read_bytes()).hexdigest(), flush=True)
    args = sandbox/'classpath.txt'
    cp = os.pathsep.join(x.as_posix() for x in [sandbox, src, *first, *rest])
    args.write_text('-classpath\n"'+cp+'"\n', encoding='utf-8')
    subprocess.run([binary/'javac', '@'+str(args), '--release', '17', '-encoding', 'UTF-8',
                    '-proc:none', '-d', sandbox, HERE/'Embedded.java', HERE/'EventCheck.java'],
                   check=True, cwd=sandbox)
    for case in ['plain', 'story', 'reopen']:
        wd = sandbox/('story' if case == 'reopen' else case)
        if case != 'reopen':
            ignore = ['session.lock'] + (['hongwan.story'] if case == 'plain' else [])
            shutil.copytree(a.template, wd/'saves/hw', ignore=shutil.ignore_patterns(*ignore))
            (wd/'.event-check-fixture').touch()
        subprocess.run([binary/'java','@'+str(args),'-Xmx2g','-ea','-Djava.awt.headless=true',
                        '-Dhw.template=true','-Dfile.encoding=UTF-8', 'cn.hongwan.EventCheck',case],
                       check=True, cwd=wd, timeout=180)
