"""Update the local Mihomo file provider. Requires PyYAML and an authenticated GitHub CLI."""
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

import json,io,http.client
def controller(cfg, payload=None):
    pipe = cfg['external-controller-pipe']
    if not re.fullmatch(r'\\\\\.\\pipe\\verge-mihomo-[a-z-]+[a-f0-9]{64}',pipe):
        raise ValueError('Unexpected pipe')
    active = pipe.replace('sidecar-release-', 'production-')
    try:
        stream = open(active, 'r+b', buffering=0)
    except FileNotFoundError:
        stream = open(pipe, 'r+b', buffering=0)
    with stream:
        body = json.dumps({'payload':payload}).encode() if payload else b''
        url = 'PUT /configs?force=true' if payload else 'GET /providers/rules'
        header = (url+' HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\nAuthorization: Bearer '+cfg['secret']+
                  '\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body))+'\r\n\r\n')
        stream.write(header.encode()+body)
        class Pipe:
            def makefile(self, mode):
                return io.BufferedReader(stream)
        response=http.client.HTTPResponse(Pipe())
        response.begin()
        response_data = response.read()
        if response.status not in (200,204):
            raise RuntimeError('Controller error')
        if not payload:
            return json.loads(response_data)['providers']['personal-direct']

import sys, site
sys.path.append(site.getusersitepackages())
import yaml

def sync_inline(root, rules):
    merge = root/'profiles/Merge.yaml'
    runtime = root/'clash-verge.yaml'
    target = {'type':'inline','behavior':'classical','payload':rules}
    def replace_provider(path):
        raw = path.read_bytes()
        src = raw.decode('utf-8-sig')
        cfg = yaml.safe_load(src)
        providers = cfg['rule-providers']
        if providers['personal-direct'] == target:
            return src,cfg,False
        providers['personal-direct'] = target
        block = yaml.safe_dump({'personal-direct':target},sort_keys=False,indent=2)
        block = ''.join('  '+line+'\n' for line in block.splitlines())
        changed, count = re.subn(r'^  personal-direct:[ \t]*\r?\n(?:    [^\n]*\n?)*',lambda _:block,src,flags=re.M)
        if count != 1 or yaml.safe_load(changed) != cfg:
            raise ValueError('Unexpected provider layout')
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as temp:
            temp.write(changed.encode())
        tmp = pathlib.Path(temp.name)
        try:
            if path.read_bytes()!=raw:
                raise RuntimeError('Configuration changed')
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
        return changed,cfg,True
    replace_provider(merge)
    text,cfg,changed = replace_provider(runtime)
    if cfg['rules'][0]!='RULE-SET,personal-direct,DIRECT,no-resolve':
        raise ValueError('Unexpected rule order')
    try:
        current = controller(cfg)
    except FileNotFoundError:
        return
    if current.get('payload') != rules or current['vehicleType']!='Inline':
        if runtime.read_text(encoding='utf-8-sig').splitlines()!=text.splitlines():
            raise RuntimeError('Configuration changed')
        controller(cfg,text)
        current = controller(cfg)
    if current['ruleCount'] != len(rules) or current.get('payload') != rules:
        raise RuntimeError('Rules did not load')

if __name__ == '__main__':
    gh = pathlib.Path(os.environ['ProgramFiles']) / 'GitHub CLI/gh.exe'
    cmd = [str(gh) if gh.exists() else shutil.which('gh'), 'api', '--hostname', 'github.com',
           'repos/ifzc/clash-rules/contents/personal-direct.yaml?ref=main',
           '-H', 'Accept: application/vnd.github.raw+json']
    data = subprocess.check_output(cmd, timeout=45, creationflags=subprocess.CREATE_NO_WINDOW,
                                   env=dict(os.environ, GH_PROMPT_DISABLED='1'))
    update(pathlib.Path(os.environ['APPDATA']) / 'io.github.clash-verge-rev.clash-verge-rev/ruleset/personal-direct.yaml', data)
    sync_inline(pathlib.Path(os.environ['APPDATA']) / 'io.github.clash-verge-rev.clash-verge-rev', validate(data))
