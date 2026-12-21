"""Update the local Mihomo file provider. Requires an authenticated GitHub CLI."""
import ipaddress, os, pathlib, re, subprocess, tempfile, shutil

def validate(raw):
    lines = raw.decode('utf-8-sig').splitlines()
    if not 2 <= len(lines) <= 4097 or lines[0] != 'payload:':
        raise ValueError('Expected a nonempty payload')
    rules = []
    for line in lines[1:]:
        if not line.startswith('- '):
            raise ValueError('Expected a list item')
        kind, val = line[2:].split(',')
        if kind == 'DOMAIN-SUFFIX':
            if len(val) > 253 or '.' not in val or not all(
                re.fullmatch('[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?', x)
                for x in val.split('.')
            ):
                raise ValueError('Invalid suffix')
        elif kind == 'IP-CIDR' and re.fullmatch(r'[0-9.]+/[0-9]{1,2}', val):
            ipaddress.IPv4Network(val)
        else:
            raise ValueError('Unknown rule')
        rules.append(line[2:])
    if len(set(x.lower() for x in rules)) != len(rules):
        raise ValueError('Duplicate rule')
    return rules

def update(dest, raw):
    if len(raw) > 262144:
        raise ValueError('File too large')
    validate(raw)
    if dest.exists() and dest.read_bytes() == raw:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        tmp = pathlib.Path(f.name)
        f.write(raw)
    try:
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)

if __name__ == '__main__':
    gh = pathlib.Path(os.environ['ProgramFiles']) / 'GitHub CLI/gh.exe'
    cmd = [str(gh) if gh.exists() else shutil.which('gh'), 'api', '--hostname', 'github.com',
           'repos/ifzc/clash-rules/contents/personal-direct.yaml?ref=main',
           '-H', 'Accept: application/vnd.github.raw+json']
    data = subprocess.check_output(cmd, timeout=45, creationflags=subprocess.CREATE_NO_WINDOW,
                                   env=dict(os.environ, GH_PROMPT_DISABLED='1'))
    update(pathlib.Path(os.environ['APPDATA']) / 'io.github.clash-verge-rev.clash-verge-rev/ruleset/personal-direct.yaml', data)
