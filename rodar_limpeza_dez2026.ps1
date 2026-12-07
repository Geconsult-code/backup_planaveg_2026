# rodar_limpeza_dez2026.ps1 - roda a manutenção de dezembro/2026 do backup do Planaveg, etapa por etapa.
# Cada etapa mostra primeiro a simulação e pede confirmação antes de executar. Se uma etapa falhar
# (ou a conferência encontrar pendências), o script para e nada mais é apagado.
#
# Uso (PowerShell, na pasta do repositório; feche QGIS e ArcGIS antes):
#   cd C:\Users\User\OneDrive\Documentos\GitHub\backup_planaveg_2026
#   powershell -ExecutionPolicy Bypass -File .\rodar_limpeza_dez2026.ps1
# Para retomar de uma etapa:  ... -File .\rodar_limpeza_dez2026.ps1 -Inicio 3

param([int]$Inicio = 1)

$ErrorActionPreference = "Stop"
$Repo   = $PSScriptRoot
$Backup = "F:\BKP_PLANAVEG"
$Temp   = "D:\PLANAVEG_TEMP"
$Log    = Join-Path $Repo ("_limpeza_dez2026_{0}.log" -f (Get-Date -Format "yyyyMMdd_HHmm"))
Set-Location $Repo

function Livre($d) { "{0:N1} GB livres em {1}" -f ((Get-PSDrive $d).Free / 1GB), $d }

function Py([string[]]$a) {
    Write-Host "`n> python $($a -join ' ')" -ForegroundColor Cyan
    $ErrorActionPreference = "Continue"      # avisos em stderr do Python não interrompem o PowerShell
    & python -u @a 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $Log -Append | Out-Host
    return $LASTEXITCODE
}

function Confirma($msg) {
    $r = Read-Host "$msg [s/N]"
    return ($r -match '^(s|sim|y|yes)$')
}

function Etapa($n, $titulo) {
    Write-Host "`n==================== Etapa $n - $titulo ====================" -ForegroundColor Yellow
    "`n=== Etapa $n - $titulo ($(Get-Date)) ===" | Out-File $Log -Append
}

function Para($msg) {
    Write-Host "`nPARADO: $msg" -ForegroundColor Red
    Write-Host "Log: $Log"
    exit 1
}

# checagens iniciais
& python --version
if ($LASTEXITCODE -ne 0) { Para "python não encontrado no PATH" }
if (-not (Test-Path "$Backup\_manifesto_backup.csv")) { Para "backup não encontrado em $Backup" }
if (Get-Process qgis-bin, ArcGISPro -ErrorAction SilentlyContinue) { Para "feche o QGIS/ArcGIS antes (arquivos abertos não podem ser apagados)" }
Write-Host (Livre "D"); Write-Host (Livre "F")

# 1. pastas F:\BKP_PLANAVEG_substituidos_*
if ($Inicio -le 1) {
    Etapa 1 "apagar F:\BKP_PLANAVEG_substituidos_* (zips antigos)"
    if ((Py @("limpar_planaveg_temp.py", "substituidos")) -ne 0) { Para "há zips sem correspondente no backup atual" }
    if (Confirma "Apagar essas pastas?") {
        if ((Py @("limpar_planaveg_temp.py", "substituidos", "--executar")) -ne 0) { Para "erro ao apagar" }
        Write-Host (Livre "F")
    } else { Write-Host "Etapa 1 pulada." }
}

# 2. levar para o backup o que só está em D:
if ($Inicio -le 2) {
    Etapa 2 "incluir no backup o que só está em D:\PLANAVEG_TEMP"
    if ((Py @("limpar_planaveg_temp.py", "incluir")) -ne 0) { Para "erro na simulação" }
    if (-not (Confirma "Gravar esses zips no backup?")) { Para "inclusão cancelada (necessária antes de apagar D:)" }
    if ((Py @("limpar_planaveg_temp.py", "incluir", "--executar")) -ne 0) { Para "erro ao gravar ou conferir os zips" }
}

# 3. manifesto (e cópia do organizar_backup.py atualizado para a raiz do backup)
if ($Inicio -le 3) {
    Etapa 3 "regravar o manifesto"
    Copy-Item "$Repo\organizar_backup.py" "$Backup\organizar_backup.py" -Force
    if ((Py @("organizar_backup.py", "--so-manifesto")) -ne 0) { Para "erro ao gravar o manifesto" }
    Copy-Item "$Backup\_manifesto_backup.csv" "$Repo\manifesto\_manifesto_backup.csv" -Force
    Write-Host "Manifesto copiado para manifesto\_manifesto_backup.csv"
}

# 4. conferência de D: (CRC de tudo; demora) e 5. apagar D:
if ($Inicio -le 5) {
    Etapa 4 "conferir D:\PLANAVEG_TEMP contra o backup (lê ~115 GB)"
    if ((Py @("limpar_planaveg_temp.py", "conferir-d")) -ne 0) {
        Para "há arquivos de D: que não estão no backup (ver $Backup\_conferencia_D_PLANAVEG_TEMP.csv)"
    }
    Etapa 5 "apagar D:\PLANAVEG_TEMP"
    if (Confirma "Conferência sem pendências. Apagar D:\PLANAVEG_TEMP?") {
        # apagar-d refaz a conferência antes de apagar (segurança extra; lê tudo de novo)
        if ((Py @("limpar_planaveg_temp.py", "apagar-d", "--executar")) -ne 0) { Para "D: não foi apagado" }
        Write-Host (Livre "D")
    } else { Write-Host "D:\PLANAVEG_TEMP mantido." }
}

# 6. commit do repositório
Etapa 6 "commit e push do repositório backup_planaveg_2026"
& git status --short
if (Confirma "Fazer commit e push dessas mudanças?") {
    & git add -A
    & git commit -m "Manutenção dez/2026: inclui VS nos projetos, FPND e registros de D: no backup; limpeza de D: e F:"
    & git push
}
Write-Host "`nConcluído. $(Livre 'D'); $(Livre 'F'). Log: $Log" -ForegroundColor Green
