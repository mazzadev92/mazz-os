param(
    [string]$VmName = "MAZZ-OS-Test",
    [string]$IsoPath = "",
    [int]$MemoryMB = 4096,
    [int]$Cpus = 2,
    [int]$DiskSizeMB = 30720,
    [switch]$Create
)

$ErrorActionPreference = "Stop"
$VBoxManage = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"

if (-not (Test-Path $VBoxManage)) {
    Write-Error "VBoxManage introuvable a l'emplacement attendu : $VBoxManage"
    exit 1
}

if ([string]::IsNullOrWhiteSpace($IsoPath)) {
    $latest = Get-ChildItem -Path (Join-Path $PSScriptRoot "..\releases") -Filter "*.iso" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if ($latest) {
        $IsoPath = $latest.FullName
    }
}

if ([string]::IsNullOrWhiteSpace($IsoPath) -or -not (Test-Path $IsoPath)) {
    Write-Output "Aucune ISO presente dans releases/."
    Write-Output "Profil VirtualBox verrouille (voir docs/VIRTUALBOX_CHECKLIST.md) :"
    Write-Output "  EFI: ON | RAM: ${MemoryMB} Mo | vCPU: ${Cpus} | VMSVGA 128 Mo | 3D: OFF | VDI: $([math]::Round($DiskSizeMB/1024)) Go"
    exit 0
}

$IsoFull = (Resolve-Path $IsoPath).Path
$VdiDir = Join-Path $PSScriptRoot "..\build\vm\$VmName"
$VdiPath = Join-Path $VdiDir "$VmName.vdi"

if (-not $Create) {
    Write-Output "ISO prete : $IsoFull"
    Write-Output "Relance avec -Create pour creer la VM '$VmName' (EFI, ${MemoryMB} Mo, ${Cpus} vCPU, VMSVGA 128 Mo, 3D OFF)."
    exit 0
}

New-Item -ItemType Directory -Force -Path $VdiDir | Out-Null

& $VBoxManage createvm --name $VmName --ostype Debian_64 --register
& $VBoxManage modifyvm $VmName `
    --firmware efi `
    --memory $MemoryMB `
    --cpus $Cpus `
    --cpuexecutioncap 100 `
    --vram 128 `
    --graphicscontroller vmsvga `
    --accelerate3d off `
    --audio-driver wasapi `
    --audio-controller hda `
    --audio-out on `
    --nic1 nat `
    --clipboard-mode bidirectional `
    --draganddrop disabled

& $VBoxManage createmedium disk --filename $VdiPath --size $DiskSizeMB --format VDI --variant Standard
& $VBoxManage storagectl $VmName --name "SATA" --add sata --controller IntelAhci
& $VBoxManage storageattach $VmName --storagectl "SATA" --port 0 --device 0 --type hdd --medium $VdiPath
& $VBoxManage storageattach $VmName --storagectl "SATA" --port 1 --device 0 --type dvddrive --medium $IsoFull

Write-Output "VM '$VmName' creee avec succes. Demarre-la dans VirtualBox et suis docs/VIRTUALBOX_CHECKLIST.md."
