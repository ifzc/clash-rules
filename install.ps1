$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:LOCALAPPDATA 'ClashRules'
$task = 'Clash-Personal-Direct'
if (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) { throw 'Task already exists' }
$python = python -c "import sys,pathlib;print(pathlib.Path(sys.executable).with_name('pythonw.exe'))"
if (!(Test-Path $python)) {throw 'Python missing'}
New-Item -ItemType Directory -Path $dir -Force | Out-Null
Copy-Item "$PSScriptRoot/update.py" $dir
$action = New-ScheduledTaskAction -Execute $python -Argument ('-I "'+$dir+'\update.py"')
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$login = New-ScheduledTaskTrigger -AtLogOn -User $user
$hour = New-ScheduledTaskTrigger -Once -At (Get-Date).AddHours(1) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 2)
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $task -Action $action -Trigger @($login,$hour) -Principal $principal -Settings $settings | Out-Null
Start-ScheduledTask -TaskName $task
