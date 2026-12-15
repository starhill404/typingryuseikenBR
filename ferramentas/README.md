# Ferramentas (referência)

Código usado para ler e recompilar os formatos do jogo. Não contém texto nem arquivos do jogo.
Os caminhos nos scripts são exemplos (ex.: `./jogo_original/`): ajuste para a sua pasta.

| Arquivo | Para quê |
|---|---|
| `sjcv.py`, `pack.py` | Decodifica/recompila os blocos de texto (`SJCV`/`QZSJ`) dos `.bin` de `data\` |
| `ls10.py`, `ls10dec.c`, `ls10enc.c` | Compressão LZSS "LS10" (imagens e scripts de história) |
| `script_tool.py`, `build_scripts.py` | Scripts da história: registros de texto alinhados em palavras de 16 bits (XOR 0xFF) |
| `finalize.py`, `repack.py` | Regrava BMPs no formato exato do original (24/8 bpp, paleta e cor-chave) e remonta os pacotes `.bin` |
| `art2.py`, `art3.py`, `italic.py` | Desenho dos rótulos das imagens traduzidas |
| `pe_res.py` | Leitor de recursos (menus/diálogos) de executáveis PE |

Notas técnicas: o jogo lê o script em palavras de 16 bits (cada texto é arredondado para número par de bytes);
mensagens do executável **nunca** podem passar do tamanho original, pois ficam coladas em tabelas de dados.
