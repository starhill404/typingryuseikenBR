# Como publicar no GitHub (passo a passo)

## 0. Antes de tudo
1. Crie uma conta em https://github.com e ative a **autenticação em dois fatores** (Settings > Password and authentication).
2. Abra `LICENSE` e `LICENSE-TRADUCAO.md` e troque `[SEU NOME OU APELIDO]` pelo seu nome/apelido público.
3. **Nunca** coloque arquivos do jogo no repositório (o `.gitignore` já bloqueia os principais).

## 1. Criar o repositório
- GitHub > **New repository** > nome sugerido: `saint-seiya-typing-ptbr` > **Public** > não marque "Add README" (já temos um).

## 2. Enviar os arquivos
Esta pasta tem mais de 100 arquivos (os blocos do patch), então o envio pelo navegador (limite de 100 por vez) exige duas levas.
O mais simples é o **GitHub Desktop** (https://desktop.github.com): *File > Add local repository* > escolha esta pasta > *Publish repository*.

Ou pela linha de comando, dentro desta pasta:

```
git init
git add .
git commit -m "Tradução PT-BR v1.1"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/saint-seiya-typing-ptbr.git
git push -u origin main
```

## 3. Publicar a versão (é aqui que as pessoas baixam)
1. No repositório: **Releases > Draft a new release**.
2. *Tag*: `v1.1` (crie nova) | *Title*: `Tradução PT-BR v1.1`.
3. Cole o texto de `docs/NOTAS_DA_RELEASE_v1.1.md` na descrição.
4. Em *Attach binaries*, anexe **`Traducao_PTBR_Typing_Ryuuseiken_v1.1.zip`** e **`SHA256SUMS.txt`** (ficam na pasta acima desta).
5. **Publish release**.

> Dica de segurança extra: depois de publicar, envie o `.zip` em https://www.virustotal.com e cole o link do resultado na descrição da release.

## 4. Atualizações futuras
Refaça o `.zip`, recalcule o hash (`certutil -hashfile arquivo.zip SHA256`), atualize `SHA256SUMS.txt` e `CHANGELOG.md` e crie uma nova release (`v1.2`...).

## 5. Sobre direitos autorais
O patch contém trechos modificados de arquivos gráficos do jogo, como é comum em patches de tradução, e a Bandai/Toei/Shueisha podem pedir a remoção.
Boas práticas: manter o repositório sem arquivos do jogo, deixar claro que é projeto de fãs sem fins lucrativos e atender qualquer pedido de remoção.
