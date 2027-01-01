@echo off
rem Corre una sola vez, al terminar de instalarse Windows. Deja listas las ventanas sueltas y descarga Office desde Microsoft.
set L=C:\OEM\registro.txt
set TS=HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services
echo inicio %date% %time% > %L%
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server" /v fDenyTSConnections /t REG_DWORD /d 0 /f >> %L% 2>&1
reg add "%TS%" /v fAllowUnlistedRemotePrograms /t REG_DWORD /d 1 /f >> %L% 2>&1
reg add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Terminal Server\TSAppAllowList" /v fDisabledAllowList /t REG_DWORD /d 1 /f >> %L% 2>&1
rem al cerrar la ultima ventana, la sesion se cierra al minuto
reg add "%TS%" /v RemoteAppLogoffTimeLimit /t REG_DWORD /d 60000 /f >> %L% 2>&1
netsh advfirewall firewall set rule group="@FirewallAPI.dll,-28752" new enable=yes >> %L% 2>&1
powercfg /change standby-timeout-ac 0
powercfg /change monitor-timeout-ac 0
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:winexe /out:C:\OEM\agente.exe C:\OEM\agente.cs >> %L% 2>&1
mkdir C:\Office 2>nul
curl.exe -fL --retry 5 -o C:\Office\setup.exe https://officecdn.microsoft.com/pr/wsus/setup.exe >> %L% 2>&1
echo office %time% >> %L%
echo office > \\host.lan\Data\paso.txt
C:\Office\setup.exe /configure C:\OEM\office.xml >> %L% 2>&1
echo salida %errorlevel% %time% >> %L%
rem nadie queda con la sesion abierta en la pantalla escondida: si no, las ventanas sueltas no abren
reg add "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon" /v AutoAdminLogon /t REG_SZ /d 0 /f >> %L% 2>&1
set R=no
if exist "C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE" set R=si
if not exist C:\OEM\agente.exe set R=no
copy /y %L% \\host.lan\Data\registro.txt >nul
echo office=%R% > \\host.lan\Data\listo.txt
shutdown /r /t 5
