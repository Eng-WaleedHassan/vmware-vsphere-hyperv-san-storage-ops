<#
.SYNOPSIS
    Audits a Microsoft Hyper-V Failover Cluster: nodes, CSV free space, and lingering VM checkpoints.
.NOTES
    Author: Waleed Abdel Wanis Hassan (Eng-WaleedHassan)
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$ClusterName,

    [int]$MinCsvFreePercent = 20,
    [int]$MaxCheckpointAgeDays = 3,
    [string]$OutputJson = "./reports/hyperv-cluster-health.json"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Import-Module FailoverClusters, Hyper-V -ErrorAction Stop

$nodes = Get-ClusterNode -Cluster $ClusterName | Select-Object Name, State
$csvs = Get-ClusterSharedVolume -Cluster $ClusterName | ForEach-Object {
    $info = $_.SharedVolumeInfo | Select-Object -First 1
    $pctFree = [math]::Round(($info.Partition.FreeSpace / $info.Partition.Size) * 100, 1)
    [PSCustomObject]@{
        VolumeName  = $_.Name
        OwnerNode   = $_.OwnerNode.Name
        SizeGB      = [math]::Round($info.Partition.Size / 1GB, 1)
        FreeGB      = [math]::Round($info.Partition.FreeSpace / 1GB, 1)
        PercentFree = $pctFree
        AlertFlag   = if ($pctFree -lt $MinCsvFreePercent) { 'LOW_DISK_SPACE' } else { 'OK' }
    }
}

$cutoff = (Get-Date).AddDays(-$MaxCheckpointAgeDays)
$oldSnapshots = foreach ($n in $nodes) {
    Get-VMSnapshot -ComputerName $n.Name -VMName * -ErrorAction SilentlyContinue |
        Where-Object { $_.CreationTime -lt $cutoff } |
        Select-Object VMName, Name, CreationTime, @{N='Host';E={$n.Name}}
}

$report = [PSCustomObject]@{
    GeneratedUtc     = (Get-Date).ToUniversalTime().ToString('o')
    ClusterName      = $ClusterName
    Nodes            = $nodes
    ClusterVolumes   = $csvs
    StaleCheckpoints = @($oldSnapshots)
}

$outDir = Split-Path -Path $OutputJson -Parent
if ($outDir -and -not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}

$report | ConvertTo-Json -Depth 5 | Set-Content -Path $OutputJson -Encoding UTF8
Write-Output "Hyper-V cluster health report saved to $OutputJson"
