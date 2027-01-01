"""Confere localmente o ativo da release mais recente e sua entrada pública.
Uso: python conferir_canal.py catalogo.json chave-publica.txt
O JSON é a lista de versões publicadas (version, download_url, sha256).
Requer cryptography. Não instala nem extrai o pacote.
"""
import hashlib, io, json, sys, urllib.request, zipfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
URL='https://github.com/MARIVAM/saude65-updates/releases/latest/download/saude65-release.zip'
LIMIT=8388608
FILES=set('index.html sw.js manifest.webmanifest 192.png 512.png versao.json servidor.py updater.py catalogo.py remoto.py supervisor.py'.split())
def check(raw,rows,key):
    digest=hashlib.sha256(raw).hexdigest()
    if len(raw)>LIMIT:raise ValueError('Limite')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.namelist())!=len(FILES)+2 or set(z.namelist())!=FILES|{'release.json','release.sig'} or sum(f.file_size for f in z.infolist())>LIMIT:raise ValueError('Conteúdo')
        data=z.read('release.json')
        Ed25519PublicKey.from_public_bytes(key).verify(z.read('release.sig'),data)
        m=json.loads(data)
        if m['app']!='Saude65' or m['canal']!='desenvolvimento' or m['sha256']!={n:hashlib.sha256(z.read(n)).hexdigest() for n in FILES}:raise ValueError('Manifesto')
        tag=m['versao']+'-r'+str(m['revisao'])
        if not any(r['version']==tag and r['download_url']==URL and r['sha256']==digest for r in rows):raise ValueError('Catálogo')
        return tag,digest
if __name__=='__main__':
    with urllib.request.urlopen(URL,timeout=30) as response:
        raw=response.read(LIMIT+1)
    print(*check(raw,json.loads(Path(sys.argv[1]).read_bytes()),bytes.fromhex(Path(sys.argv[2]).read_text())))
