# Saint Seiya Typing Ryuuseiken - Tradução PT-BR

Tradução não oficial, feita por fãs, do jogo **聖闘士星矢タイピング流星拳 (Saint Seiya Typing Ryuuseiken)**, PC, Bandai, 2002.

> Este repositório **não contém o jogo**. Você precisa ter a sua própria cópia. O patch altera apenas a sua cópia local e guarda um backup dos originais.

*English: unofficial fan translation (Brazilian Portuguese, no diacritics) for Saint Seiya Typing Ryuuseiken (PC, 2002). This repo contains a patch only, not the game.*

## Baixar

Vá em **[Releases](../../releases/latest)** e baixe `Traducao_PTBR_Typing_Ryuuseiken_v1.1.zip`. Confira o checksum SHA-256 em `SHA256SUMS.txt` (veja a seção *Segurança*).

## Como aplicar (Windows 10/11, não precisa instalar nada)

1. Extraia o `.zip` numa pasta (não rode de dentro do `.zip`).
2. **Arraste a pasta do jogo** (a que tem `seiya.exe`, `data`, `grap`, `sound`) para cima do `APLICAR.bat`.
3. Espere o "Pronto!". Os originais ficam em `<pasta do jogo>\backup_original`.

Para desfazer, arraste a pasta do jogo para o `DESFAZER.bat`. Quem tiver Python 3 pode usar `python aplicar.py "C:\pasta\do\jogo"`.

O patch confere (SHA-256) se a sua cópia é a versão original esperada; se algum arquivo for diferente, avisa e não altera nada. Pode ser aplicado mais de uma vez.

Se o jogo não abrir no Windows 10/11: clique direito em `seiya.exe` > Propriedades > Compatibilidade: *Windows XP (SP3)*, *modo de cores reduzido: 16 bits* e *desabilitar otimizações de tela cheia*.

## O que está traduzido

- História completa: introdução, Doze Casas, torneio, treinos e tutorial de digitação.
- Quiz (112 perguntas e alternativas), falas, galeria, nomes de golpes e termos.
- Imagens de interface: menu, opções, seleção de personagens, telas de resultado, modos, placas das casas, títulos do quiz/recordes/score attack e legendas de local.
- Mensagens do programa (sair, aviso de 16 bits, erros) e o utilitário de papel de parede `wpchg.exe` (opcional).

Os textos estão **sem acentos** de propósito: o jogo usa Shift-JIS e vogais acentuadas do português quebram a leitura dos textos.

## Limitações conhecidas

- Logo e subtítulo da tela de título continuam em japonês.
- Algumas imagens de tutorial dentro de fundos (`bg.bin`) e a barra "Atual / de / certas" do quiz ainda estão em japonês.
- Os textos que se **digita** continuam em romaji japonês (a leitura original em kana).
- As imagens dos papéis de parede (`grap\wpchg.bin`) não foram alteradas.
- O `aplicar.ps1` (usado pelo `APLICAR.bat`) foi escrito com a mesma lógica do `aplicar.py` testado, mas precisa de mais testes em máquinas variadas. Se der erro, abra uma *Issue* com a mensagem em vermelho ou use o `aplicar.py`.

## Segurança

- Todo o código do aplicador é aberto e curto: `patch/aplicar.ps1`, `patch/aplicar.py`, `patch/APLICAR.bat`. Leia antes de rodar.
- Baixe **somente** pela aba *Releases* deste repositório e confira o hash:
  `certutil -hashfile Traducao_PTBR_Typing_Ryuuseiken_v1.1.zip SHA256` (Windows) e compare com `SHA256SUMS.txt`.
- O aplicador funciona 100% offline, não baixa nada e só escreve na pasta do jogo que você indicar.
- Alguns antivírus desconfiam de arquivos `.bat`/`.ps1` baixados. É falso positivo comum; o código-fonte está acima para você conferir.

## Estrutura do repositório

| Pasta | Conteúdo |
|---|---|
| `patch/` | O que é distribuído (aplicadores + dados do patch) |
| `traducao/` | Textos em português para leitura/revisão (sem o original em japonês) |
| `ferramentas/` | Código usado para decodificar/recompilar os arquivos do jogo (referência) |
| `docs/` | Como publicar e notas de versão |

## Contribuir

Achou erro de tradução, texto cortado ou travamento? Abra uma **Issue** com um print e o ponto do jogo. Correções de texto são bem-vindas via Pull Request (veja `traducao/`).

## Aviso legal e créditos

Saint Seiya © Masami Kurumada / Shueisha / Toei Animation. Jogo © Bandai. Este é um projeto de fãs, sem fins lucrativos e sem vínculo com os detentores dos direitos. **Não distribua os arquivos do jogo**; distribua apenas este patch. O patch contém trechos modificados de arquivos gráficos do jogo (como é comum em patches de tradução); se um detentor de direitos solicitar a remoção, ela será atendida.

Licenças: o código está sob **MIT** (`LICENSE`); o texto da tradução está sob **CC BY-NC-SA 4.0** (`LICENSE-TRADUCAO.md`). Nenhuma das licenças se aplica ao jogo original.
