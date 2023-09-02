@echo off

setlocal ENABLEDELAYEDEXPANSION

rem Define our variables

set test = 48hr_windows_Pcycle
set ip = %1
set os = %2
set vars = %3
set apc = %4
set port = %5

IF EXIST "C:\fin_time.txt" (
for /f %%a in (c:\start_time.txt) do set start_time=%%a
for /f %%b in (c:\fin_time.txt) do set fin_time=%%b
c:\date.exe +%%s > c:\now.txt
for /f %%c in (c:\now.txt) do set now=%%c
)

ver | find "Version 5" > nul

IF %ERRORLEVEL% == 0 GOTO win2k3

IF %ERRORLEVEL% == 1 GOTO win2k8


:win2k3
echo "You're on win2k3"
IF EXIST "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat" (

		echo "2003 script has been started already"
		rem  ##########   Running 2003  ##########

			rem Now that we have run once, we need to check our duration and then DMI data
		echo "Checking now: %now% vs fin: %fin_time%"
		IF "%now%" GEQ "%fin_time%" (

		rem ####  Test completed ####
			echo "%3 hour warmboot completed, please check the system logs"
			pushd \\10.10.201.110\web
			echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1
			echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
			echo TEST PASSED -- 48hr_windows_Pcycle %2 %1
			echo TEST PASSED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
			if not exist logs\%1\48hr_windows_Pcycle md logs\%1\48hr_windows_Pcycle
			copy c:\*-dmi.txt logs\%1\48hr_windows_Pcycle\
			type status\48hr_windows_Pcycle-%1-%2.html >> complete\%1-complete.html
			move /Y status\48hr_windows_Pcycle-%1-%2.html complete\48hr_windows_Pcycle-%1-%2.html
			popd
			del /q "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat"

		) else (


		rem ####  Test still running ####
			echo "Warmboot still running. ."

			rem Now check DMI data
			c:\dmidecode.exe | find /v "Table" | find /i /v "Wake-up" > c:\current-dmi.txt
			c:\diff.exe c:\initial-dmi.txt c:\current-dmi.txt > nul
			if !ERRORLEVEL! == 1 goto error
			pushd \\10.10.201.110\web
			echo TEST RUNNING -- %test% %2 %1
			echo TEST RUNNING -- %test% %2 %1 > status\48hr_windows_Pcycle-%1-%2.html
			popd
			echo Pausing a few seconds so our HDD can sync up
			ping -n 10 127.0.0.1 > nul
			c:\snmp\snmpset.exe -v1 -c private %4 .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.%5 i 6
		)
		rem  ##########   End Running 2003  ##########



) else (

		echo "2003 script has not been run yet. . Setting up now. ."
		rem  ##########   Setup 2003  ##########

		pushd \\10.10.201.110\web
		echo TEST STARTED -- %test% %2 %1
		echo TEST STARTED -- %test% %2 %1 > status\48hr_windows_Pcycle-%1-%2.html
		popd

			rem Create out batch file and copy it to startup
		echo C:\48hr_windows_Pcycle.bat %1 %2 %3 %4 %5 > c:\warmboot.bat
		copy /Y c:\warmboot.bat "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat"
		echo C:\48hr_windows_Pcycle.bat %1 %2 %3 %4 %5 > c:\warmboot.bat
		copy /Y c:\warmboot.bat "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat"

			rem Copy over our SNMP files
		md c:\snmp
		pushd \\10.10.201.58\data\chris\snmp\
		copy *.* c:\snmp\
		popd

			rem Setup Registry to disable Event Tracker --- yay!
		reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Reliability"
		reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Reliability" /f /v ShutdownReasonOn /t REG_DWORD /d 0
		reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Reliability" /f /v ShutdownReasonUI /t REG_DWORD /d 0

			rem Setup out initial systeminfo file
		c:\dmidecode.exe | find /v "Table" | find /i /v "Wake-up" > c:\initial-dmi.txt

			rem Now we store and save our start date and end date
		c:\date.exe +%%s > c:\start_time.txt
		c:\date.exe -d +48hours +%%s > c:\fin_time.txt

			rem Now reboot
		pushd \\10.10.201.110\web
		
		echo TEST RUNNING -- %test% %2 %1
		echo Test Starting -- %test% vars: %3 %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
		popd
		echo Pausing a few seconds so our HDD can sync up
		ping -n 10 127.0.0.1 > nul
		c:\snmp\snmpset.exe -v1 -c private %4 .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.%5 i 6

		rem  ##########   End Setup 2003  ##########

)
GOTO end


:win2k8
echo "You're on win2k8"
IF EXIST "C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\cycle.bat" (

		echo "2008 script has been started already"
		rem  ##########   Running 2008  ##########

			rem Now that we have run once, we need to check our duration and then DMI data
		echo "Checking now: %now% vs fin: %fin_time%"
		IF "%now%" GEQ "%fin_time%" (

		rem ####  Test completed ####

			echo "%3 hour warmboot completed, please check the system logs"
			pushd \\10.10.201.110\web
			echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1
			echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
			echo TEST PASSED -- 48hr_windows_Pcycle %2 %1
			echo TEST PASSED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
			if not exist logs\%1\48hr_windows_Pcycle md logs\%1\48hr_windows_Pcycle
			copy c:\*-dmi.txt logs\%1\48hr_windows_Pcycle\
			type status\48hr_windows_Pcycle-%1-%2.html >> complete\%1-complete.html
			move /Y status\48hr_windows_Pcycle-%1-%2.html complete\48hr_windows_Pcycle-%1-%2.html
			popd
			del /q "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat"

		) else (


		rem ####  Test still running ####
			echo "Warmboot still running. ."

			rem Now check DMI data
			c:\dmidecode.exe | find /v "Table" | find /i /v "Wake-up" > c:\current-dmi.txt
			c:\diff.exe c:\initial-dmi.txt c:\current-dmi.txt > nul
			if !ERRORLEVEL! == 1 goto error
			pushd \\10.10.201.110\web
			echo TEST RUNNING -- %test% %2 %1
			echo TEST RUNNING -- %test% %2 %1 > status\48hr_windows_Pcycle-%1-%2.html
			popd
			echo Pausing a few seconds so our HDD can sync up
			ping -n 10 127.0.0.1 > nul
			c:\snmp\snmpset.exe -v1 -c private %4 .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.%5 i 6

		rem  ##########   End Running 2008  ##########
		)


) else (


		echo "2008 script has not been run yet. . Setting up now. ."
		rem  ##########   Setup 2008  ##########

		pushd \\10.10.201.110\web
		echo TEST STARTED -- %test% %2 %1
		echo TEST STARTED -- %test% %2 %1 > status\48hr_windows_Pcycle-%1-%2.html
		popd
			rem Create out batch file and copy it to startup
		echo C:\48hr_windows_Pcycle.bat %1 %2 %3 > c:\warmboot.bat
		copy /Y c:\warmboot.bat "C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\cycle.bat"

			rem Copy over our SNMP files
		md c:\snmp
		pushd \\10.10.201.58\data\chris\snmp\
		copy *.* c:\snmp\
		popd

			rem Setup our initial systeminfo file
		c:\dmidecode.exe | find /v "Table" | find /i /v "Wake-up" > c:\initial-dmi.txt

			rem Now we store and save our start date and end date
		c:\date.exe +%%s > c:\start_time.txt
		c:\date.exe -d +48hours +%%s > c:\fin_time.txt

			rem Now reboot
		pushd \\10.10.201.110\web
		echo TEST RUNNING -- %test% %2 %1
		echo TEST RUNNING -- %test% %2 %1 > status\48hr_windows_Pcycle-%1-%2.html
		popd
		echo Pausing a few seconds so our HDD can sync up
		ping -n 10 127.0.0.1 > nul
		c:\snmp\snmpset.exe -v1 -c private %4 .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.%5 i 6


		rem  ##########   End Setup 2008  ##########

)
GOTO end

:error
echo ---------------------------------------- > c:\error.txt
echo ERROR DETECTED!!!!!!   WARMBOOT HALTED!! >> C:\ERROR.TXT
echo ---------------------------------------- >> c:\error.txt
echo . >> c:\error.txt
echo . >> c:\error.txt
echo Here is the diff output: >> c:\error.txt
echo . >> c:\error.txt
echo . >> c:\error.txt
c:\diff.exe c:\initial-dmi.txt c:\current-dmi.txt >> c:\error.txt
type c:\error.txt
pushd \\10.10.201.110\web
echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1
echo TEST COMPLETED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
type c:\error.txt >> status\48hr_windows_Pcycle-%1-%2.html
if not exist logs\%1\48hr_windows_Pcycle md logs\%1\48hr_windows_Pcycle
copy c:\*-dmi.txt logs\%1\48hr_windows_Pcycle\
copy c:\error.txt logs\%1\48hr_windows_Pcycle\
echo TEST FAILED -- 48hr_windows_Pcycle %2 %1
echo TEST FAILED -- 48hr_windows_Pcycle %2 %1 >> status\48hr_windows_Pcycle-%1-%2.html
type status\48hr_windows_Pcycle-%1-%2.html >> complete\%1-complete.html
move /Y status\48hr_windows_Pcycle-%1-%2.html complete\48hr_windows_Pcycle-%1-%2.html
popd
del /q "C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\cycle.bat"
del /q "C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\cycle.bat"
GOTO :end


:end
