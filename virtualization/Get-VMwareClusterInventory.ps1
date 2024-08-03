<#
.SYNOPSIS
    Audits VMware vCenter ESXi hosts, VMFS datastore utilization, and aged VM snapshots via PowerCLI.
.NOTES
    Author: Waleed Abdel Wanis Hassan (Eng-WaleedHassan)
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$VCenterServer,

    [int]$SnapshotAgeDays = 7,
    [int]$MinDatastoreFreePct = 20,
    [string]$OutputCsv = "./reports/vmware-snapshot-audit.csv"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Import-Module VMware.PowerCLI -ErrorAction Stop
Connect-VIServer -Server $VCenterServer | Out-Null

try {
    $cutoff = (Get-Date).AddDays(-$SnapshotAgeDays)
    $snapshots = Get-VM | Get-Snapshot | Where-Object { $_.Created -lt $cutoff } | ForEach-Object {
        [PSCustomObject]@{
            VMName        = $_.VM.Name
            SnapshotName  = $_.Name
            SizeGB        = [math]::Round($_.SizeGB, 2)
            CreatedUtc    = $_.Created.ToUniversalTime().ToString('u')
            AgeDays       = [math]::Round(((Get-Date) - $_.Created).TotalDays, 1)
        }
    }

    $lowDatastores = Get-Datastore | Where-Object {
        ($_.FreeSpaceGB / $_.CapacityGB) * 100 -lt $MinDatastoreFreePct
    } | Select-Object Name, @{N='CapacityGB';E={[math]::Round($_.CapacityGB,1)}}, @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB,1)}}

    if (@($lowDatastores).Count -gt 0) {
        Write-Warning "Datastores below ${MinDatastoreFreePct}% free space detected:"
        $lowDatastores | Format-Table -AutoSize
    }

    $outDir = Split-Path -Path $OutputCsv -Parent
    if ($outDir -and -not (Test-Path $outDir)) {
        New-Item -ItemType Directory -Path $outDir -Force | Out-Null
    }
    $snapshots | Export-Csv -Path $OutputCsv -NoTypeInformation -Encoding UTF8
    Write-Output "Exported $(@($snapshots).Count) aged VMware snapshots -> $OutputCsv"
}
finally {
    Disconnect-VIServer -Server $VCenterServer -Confirm:$false | Out-Null
}
