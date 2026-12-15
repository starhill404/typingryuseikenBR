#!/usr/bin/env python3
"""Aplica a traducao PT-BR (sem acentos) de Saint Seiya Typing Ryuuseiken na SUA copia do jogo.
Uso:  python aplicar.py "C:\\pasta\\do\\jogo"            (aplica)
      python aplicar.py "C:\\pasta\\do\\jogo" --desfazer  (restaura os originais)"""
import sys, os, struct, hashlib, shutil
AQUI = os.path.dirname(os.path.abspath(__file__)); DADOS = os.path.join(AQUI, 'dados')

def sha(b): return hashlib.sha256(b).hexdigest()
def container(d):
    n = struct.unpack('<I', d[:4])[0]
    return [struct.unpack('<II', d[4+8*i:12+8*i]) for i in range(n)]
def rebuild(orig, repl):
    ents = container(orig)
    blocks = [repl[i] if i in repl else orig[o:o+s] for i, (o, s) in enumerate(ents)]
    pos = 4 + 8*len(blocks); table = b''; body = b''
    for b in blocks:
        pad = (-pos) % 4; body += b'\0'*pad; pos += pad
        table += struct.pack('<II', pos, len(b)); body += b; pos += len(b)
    out = struct.pack('<I', len(blocks)) + table + body
    return out + b'\0'*((-len(out)) % 4)

def ler_manifesto():
    arq = {}; ordem = []
    for ln in open(os.path.join(DADOS, 'manifesto.txt'), encoding='ascii'):
        p = ln.rstrip('\n').split('|')
        if not p or not p[0]: continue
        if p[0] == 'ARQUIVO':
            arq[p[1]] = dict(osz=int(p[2]), osha=p[3], fsz=int(p[4]), fsha=p[5], opc=(len(p) > 6 and p[6] == '1'), exe=[], blocos={}); ordem.append(p[1])
        elif p[0] == 'EXE': arq[ordem[-1]]['exe'].append((int(p[1]), bytes.fromhex(p[2])))
        elif p[0] == 'BLOCO': arq[p[1]]['blocos'][int(p[2])] = p[3]
    return arq, ordem

def main():
    if len(sys.argv) < 2: print(__doc__); return 1
    jogo = os.path.abspath(sys.argv[1]); bk = os.path.join(jogo, 'backup_original')
    arq, ordem = ler_manifesto()
    path = lambda base, rel: os.path.join(base, *rel.split('/'))
    for rel in list(ordem):
        if not os.path.exists(path(jogo, rel)):
            if arq[rel]['opc']: print('Aviso:', rel, 'nao encontrado (opcional) - pulando.'); ordem.remove(rel); continue
            print('Nao encontrei', rel, 'em', jogo, '- a pasta correta tem seiya.exe, data e grap.'); return 1
    if '--desfazer' in sys.argv:
        n = 0
        for rel in ordem:
            b = path(bk, rel)
            if os.path.exists(b): shutil.copy2(b, path(jogo, rel)); n += 1
        print('Restaurados', n, 'arquivos originais.'); return 0
    # 1) descobrir de onde partir (arquivo atual, ou o backup) e conferir a versao
    fontes = {}; ja = 0
    for rel in ordem:
        a = arq[rel]; atual = open(path(jogo, rel), 'rb').read(); h = sha(atual)
        if h == a['osha']: fontes[rel] = atual
        elif h == a['fsha']:
            b = path(bk, rel)
            if os.path.exists(b) and sha(open(b, 'rb').read()) == a['osha']: fontes[rel] = open(b, 'rb').read(); ja += 1
            else: fontes[rel] = None; ja += 1
        else:
            b = path(bk, rel)
            if os.path.exists(b) and sha(open(b, 'rb').read()) == a['osha']: fontes[rel] = open(b, 'rb').read()
            elif a['opc']:
                print('Aviso:', rel, 'e de outra versao - pulando (arquivo opcional).'); fontes[rel] = None
            else:
                print('ERRO:', rel, 'nao e o arquivo original esperado (versao diferente ou ja modificado por outro patch).')
                print('Use uma copia limpa do jogo. Nada foi alterado.'); return 1
    # 2) backup (so na primeira vez) e aplicacao
    for rel in ordem:
        a = arq[rel]; src = fontes[rel]
        if src is None: continue                      # ja estava com a traducao e sem backup: mantem
        b = path(bk, rel)
        if not os.path.exists(b):
            os.makedirs(os.path.dirname(b), exist_ok=True); open(b, 'wb').write(src)
        if a['exe']:
            d = bytearray(src)
            for off, bs in a['exe']: d[off:off+len(bs)] = bs
            out = bytes(d)
        else:
            repl = {i: open(os.path.join(DADOS, 'blocos', f), 'rb').read() for i, f in a['blocos'].items()}
            out = rebuild(src, repl)
        if sha(out) != a['fsha']:
            print('ERRO interno de verificacao em', rel, '- nada foi gravado para este arquivo.'); return 1
        open(path(jogo, rel), 'wb').write(out); print('ok  ', rel)
    print('\nPronto! Traducao aplicada. Backup dos originais em:', bk)
    return 0
sys.exit(main())
