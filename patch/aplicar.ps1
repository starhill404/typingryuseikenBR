# Aplica a traducao PT-BR (sem acentos) de Saint Seiya Typing Ryuuseiken na SUA copia do jogo.
# Uso normal: arraste a PASTA DO JOGO para cima de APLICAR.bat
param([string]$Jogo = "", [switch]$Desfazer)
$ErrorActionPreference = 'Stop'
$Aqui  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Dados = Join-Path $Aqui 'dados'

function Get-Sha([byte[]]$b) {
  $s = [System.Security.Cryptography.SHA256]::Create()
  $h = $s.ComputeHash($b)
  return ([System.BitConverter]::ToString($h) -replace '-', '').ToLower()
}
function Caminho([string]$base, [string]$rel) { return (Join-Path $base ($rel -replace '/', '\')) }
function Hex-Bytes([string]$hex) {
  $n = [int]($hex.Length / 2); $b = New-Object byte[] $n
  for ($i = 0; $i -lt $n; $i++) { $b[$i] = [Convert]::ToByte($hex.Substring(2 * $i, 2), 16) }
  return ,$b
}
function Rebuild([byte[]]$orig, [hashtable]$repl) {
  $n = [int][BitConverter]::ToUInt32($orig, 0)
  $blocks = New-Object 'System.Collections.Generic.List[byte[]]'
  for ($i = 0; $i -lt $n; $i++) {
    if ($repl.ContainsKey($i)) { $blocks.Add([byte[]]$repl[$i]) }
    else {
      $off = [int][BitConverter]::ToUInt32($orig, 4 + 8 * $i)
      $sz  = [int][BitConverter]::ToUInt32($orig, 8 + 8 * $i)
      $b = New-Object byte[] $sz
      [Buffer]::BlockCopy($orig, $off, $b, 0, $sz)
      $blocks.Add($b)
    }
  }
  $ms = New-Object System.IO.MemoryStream
  $bw = New-Object System.IO.BinaryWriter($ms)
  $bw.Write([uint32]$n)
  $pos = 4 + 8 * $n
  $offs = New-Object 'System.Collections.Generic.List[int]'
  $p = $pos
  foreach ($b in $blocks) { $pad = (4 - ($p % 4)) % 4; $p += $pad; $offs.Add($p); $p += $b.Length }
  for ($i = 0; $i -lt $n; $i++) { $bw.Write([uint32]$offs[$i]); $bw.Write([uint32]$blocks[$i].Length) }
  $p = $pos
  foreach ($b in $blocks) {
    $pad = (4 - ($p % 4)) % 4
    for ($k = 0; $k -lt $pad; $k++) { $bw.Write([byte]0) }
    $p += $pad
    $bw.Write([byte[]]$b)
    $p += $b.Length
  }
  $pad = (4 - ($p % 4)) % 4
  for ($k = 0; $k -lt $pad; $k++) { $bw.Write([byte]0) }
  $bw.Flush()
  return ,$ms.ToArray()
}

try {
  # --- manifesto
  $arq = [ordered]@{}; $atual = ''
  foreach ($ln in (Get-Content (Join-Path $Dados 'manifesto.txt'))) {
    if (-not $ln) { continue }
    $p = $ln.Split('|')
    if ($p[0] -eq 'ARQUIVO') {
      $opc = ($p.Count -gt 6 -and $p[6] -eq '1')
      $arq[$p[1]] = @{ osha = $p[3]; fsha = $p[5]; opc = $opc; exe = (New-Object 'System.Collections.Generic.List[object]'); blocos = @{} }
      $atual = $p[1]
    }
    elseif ($p[0] -eq 'EXE')   { $arq[$atual].exe.Add(@($p[1], $p[2])) }
    elseif ($p[0] -eq 'BLOCO') { $arq[$p[1]].blocos[[int]$p[2]] = $p[3] }
  }

  if (-not $Jogo) { $Jogo = Read-Host 'Cole aqui o caminho da pasta do jogo (a que tem seiya.exe)' }
  $Jogo = $Jogo.Trim().Trim('"').TrimEnd('\')
  $Bk = Join-Path $Jogo 'backup_original'
  foreach ($rel in @($arq.Keys)) {
    if (-not (Test-Path (Caminho $Jogo $rel))) {
      if ($arq[$rel].opc) { Write-Host "Aviso: $rel nao encontrado (opcional) - pulando."; $arq.Remove($rel) }
      else { throw "Nao encontrei $rel em $Jogo. A pasta correta tem seiya.exe, data e grap." }
    }
  }

  if ($Desfazer) {
    $n = 0
    foreach ($rel in $arq.Keys) {
      $b = Caminho $Bk $rel
      if (Test-Path $b) { Copy-Item -Force $b (Caminho $Jogo $rel); $n++ }
    }
    Write-Host "Restaurados $n arquivos originais."
    exit 0
  }

  # --- 1) de onde partir + conferir a versao
  $fontes = @{}
  foreach ($rel in $arq.Keys) {
    $a = $arq[$rel]
    $cur = [IO.File]::ReadAllBytes((Caminho $Jogo $rel)); $h = Get-Sha $cur
    $bkp = Caminho $Bk $rel
    if ($h -eq $a.osha) { $fontes[$rel] = $cur }
    else {
      $ok = $false
      if (Test-Path $bkp) {
        $bb = [IO.File]::ReadAllBytes($bkp)
        if ((Get-Sha $bb) -eq $a.osha) { $fontes[$rel] = $bb; $ok = $true }
      }
      if (-not $ok) {
        if ($h -eq $a.fsha) { $fontes[$rel] = $null }
        elseif ($a.opc) { Write-Host "Aviso: $rel e de outra versao - pulando (arquivo opcional)."; $fontes[$rel] = $null }
        else { throw "$rel nao e o arquivo original esperado (versao diferente ou ja modificado). Use uma copia limpa do jogo. Nada foi alterado." }
      }
    }
  }

  # --- 2) backup (so na primeira vez) e aplicacao
  foreach ($rel in $arq.Keys) {
    $src = $fontes[$rel]
    if ($null -eq $src) { continue }
    $a = $arq[$rel]; $bkp = Caminho $Bk $rel
    if (-not (Test-Path $bkp)) {
      New-Item -ItemType Directory -Force -Path (Split-Path -Parent $bkp) | Out-Null
      [IO.File]::WriteAllBytes($bkp, $src)
    }
    if ($a.exe.Count -gt 0) {
      $d = [byte[]]$src.Clone()
      foreach ($e in $a.exe) {
        $bs = Hex-Bytes $e[1]
        [Buffer]::BlockCopy($bs, 0, $d, [int]$e[0], $bs.Length)
      }
      $out = $d
    } else {
      $repl = @{}
      foreach ($k in $a.blocos.Keys) {
        $repl[[int]$k] = [IO.File]::ReadAllBytes((Join-Path (Join-Path $Dados 'blocos') $a.blocos[$k]))
      }
      $out = Rebuild $src $repl
    }
    if ((Get-Sha $out) -ne $a.fsha) { throw "Falha de verificacao em $rel. Nada foi gravado para este arquivo." }
    [IO.File]::WriteAllBytes((Caminho $Jogo $rel), $out)
    Write-Host "ok   $rel"
  }
  Write-Host ""
  Write-Host "Pronto! Traducao aplicada. Backup dos originais em: $Bk"
}
catch {
  Write-Host ""
  Write-Host "ERRO: $($_.Exception.Message)" -ForegroundColor Red
  exit 1
}
