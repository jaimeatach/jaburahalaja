# Vigía de Otzar (2/12/2026; el usuario: "haz algo para que ya se quede vivo").
# Lo corre Windows cada 5 minutos (tarea "Otzar Vigia", paso [66] del instalador). Si el PILOTO no está
# corriendo, o lleva más de 60 min sin dar señal (colgado), lo cierra y lo vuelve a abrir con PILOTO.bat.
# El piloto, a su vez, revive al robot de WhatsApp. Escribe lo que hace en C:\OTZAR\vigia.log.
$ErrorActionPreference = 'SilentlyContinue'
$log  = 'C:\OTZAR\vigia.log'
$lock = 'C:\OTZAR\piloto.lock'
function Anota($t) { Add-Content -Path $log -Value ("[{0:dd/MM HH:mm:ss}] {1}" -f (Get-Date), $t) -Encoding UTF8 }

$procs  = Get-CimInstance Win32_Process
$piloto = @($procs | Where-Object { $_.Name -like 'python*' -and $_.CommandLine -match 'piloto\.py' })
$edad   = 9999
if (Test-Path $lock) { $edad = ((Get-Date) - (Get-Item $lock).LastWriteTime).TotalMinutes }

$motivo = ''
if ($piloto.Count -eq 0) { $motivo = 'el piloto no estaba corriendo' }
elseif ($edad -gt 60)    { $motivo = ('el piloto no daba señal hace {0:N0} min (colgado)' -f $edad) }
elseif ($piloto.Count -gt 1) {
  # dos pilotos: se queda el más nuevo
  $piloto | Sort-Object CreationDate | Select-Object -SkipLast 1 | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
  Anota 'había dos pilotos: cerré el más viejo'
}
if (-not $motivo) { exit 0 }

Anota ("REVIVO: " + $motivo)
$procs | Where-Object { ($_.Name -like 'python*' -and $_.CommandLine -match 'piloto\.py') -or
                        ($_.Name -eq 'cmd.exe' -and $_.CommandLine -match 'PILOTO\.bat') } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Remove-Item $lock -Force
Start-Sleep -Seconds 3
Start-Process -FilePath 'C:\robotwhats\PILOTO.bat' -WorkingDirectory 'C:\robotwhats'
Anota 'piloto abierto de nuevo (él revive al robot)'
