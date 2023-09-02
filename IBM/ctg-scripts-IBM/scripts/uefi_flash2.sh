#!/bin/bash

# This script is made to flash iMM/uEFI/pDSA code remotely VIA Qtester

# Define our variables. These will be 3 arguments:  type= and version= and host=
# For example:  ./uefi_flash.sh type=uefi@level=g0e104t@host=10.10.1.1

# First we need to set up our vars

split="$1"
num="$2"
test="quick_flash"
type=`echo ${split//@/ } | awk '{print $1}' | tr [A-Z] [a-z]`
version=`echo ${split//@/ } | awk '{print $2}' | tr [A-Z] [a-z]`
host=`echo ${split//@/ } | awk '{print $3}' | tr [A-Z] [a-z]`
type=`echo ${type//type=/ }`
version=`echo ${version//version=/ }`
host=`echo ${host//host=/ }`
log="/tmp/flash/$host/log.txt"
folder="/tmp/flash/$host"
status="/web/status/$test-$host-$num-none.html"
tcomplete="/web/complete/$test-$host-$num-none.html"
complete="/web/complete/$host-complete.html"

# Begin 

echo "Test Started at `date '+%m/%d/%Y_%H:%M:%S'`" > $log

rm -rf $folder
mkdir -p $folder

# Now we check that the iMM can be pinged

ping_var=`ping $host -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_var" == "1" ]
then
	echo "iMM Cannot be pinged. Please check the connection and re-run this script"
	echo "iMM Cannot be pinged. Please check the connection and re-run this script. Test Failed" >> $log
	echo "iMM Cannot be pinged. Please check the connection and re-run this script. Test Failed" >> $status
	# Turn off locator LED
	ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
	rm -f /var/www/html/queue/$host-locator.txt
	cat $status >> $complete
	mv -f $status $tcomplete
	exit 1
else
	# The iMM can be pinged, so we continue with the main flashing section
	echo "iMM can be pinged, lets continue. ."
	echo "iMM can be pinged, lets continue. ." >> $log
	echo "iMM can be pinged, lets continue. ." >> $status
	
	# Now that we know the iMM is up we need to grab the code and extract it into /tmp/flash/<IP_Address>

	file_check=`ls /data/codes/ibm_fw*$type*$version*.bin > /dev/null 2>&1 ; echo $?`
	file=`ls /data/codes/ibm_fw*$type*$version*.bin`
	if [ "$file_check" == "0" ]
	then
		echo "Found: $file, continuing. ."
		echo "Found: $file, continuing. ." >> $log
		echo "Found: $file, continuing. ." >> $status

		# Start the main flash portion here

		# Extract our files

		echo "Extracting UPD file. ." >> $status

		$file -x $folder

		# Now that we have our files extracted, lets run iflash and redirect the output into a file for later

		file2=`echo ${file//\/data\/codes\//}`
		echo "Now_Running $file2 - Started at: `date '+%m/%d/%Y %H:%M:%S'` - This may take up to 15 minutes. ." >> $status

		var=`$folder/iflash --package $folder/*.upd --host $host --force --bypass_platform --unattended >> $folder/log.txt 2>&1 ; echo $?`

		if [ "$var" == "0" ]
		then
			echo "Flash successful. Deuces! :p~"
			echo "Flash successful." >> $log
			echo "Flash Test Passed - Flash successful." >> $status
			# Turn off locator LED
			ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
			rm -f /var/www/html/queue/$host-locator.txt
			cat $folder/log.txt >> $status
			cat $status >> $complete
			mv -f $status $tcomplete
		fi

		if [ "$var" == "3" ]
		then
			echo "Error code: 3 detected. Let's see which error this is. . ."
			echo "Error code: 3 detected. Let's see which error this is. . ." >> $log
			echo "Error code: 3 detected. Let's see which error this is. . ." >> $status
			var31=`cat $log | grep -i "failed to create a transaction" > /dev/null 2>&1 ; echo $?`
			var32=`cat $log | grep -i "waiting for the IMM to reach a ready state" > /dev/null 2>&1 ; echo $?`
			var33=`cat $log | grep -i "Unable to connect to IMM" > /dev/null 2>&1 ; echo $?`
			var34=`cat $log | grep -i "Another update is already" > /dev/null 2>&1 ; echo $?`
			if [ "$var31" == "0" ]
			then
				echo "iMM not in ready state. Failed to create transaction"
				echo "iMM not in ready state. Failed to create transaction Test Failed" >> $log
				echo "iMM not in ready state. Failed to create transaction Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var32" == "0" ]
			then
				echo "iMM Not in ready state."
				echo "iMM Not in ready state. Test Failed" >> $log
				echo "iMM Not in ready state. Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var33" == "0" ]
			then
				echo "Unable to connect to iMM."
				echo "Unable to connect to iMM. Test Failed" >> $log
				echo "Unable to connect to iMM. Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var34" == "0" ]
			then
				echo "Another update is already in progress on this iMM."
				echo "Another update is already in progress on this iMM. Test Failed" >> $log
				echo "Another update is already in progress on this iMM. Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			# Turn off locator LED
			ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
			rm -f /var/www/html/queue/$host-locator.txt
			cat $folder/log.txt >> $status
			cat $status >> $complete
			mv -f $status $tcomplete
			exit 3
		fi

		if [ "$var" == "4" ]
		then
			echo "Error code: 4 detected. Let's see which error this is. . ."
			echo "Error code: 4 detected. Let's see which error this is. . . Test Failed" >> $log
			echo "Error code: 4 detected. Let's see which error this is. . . Test Failed" >> $status
			var41=`cat $log | grep -i updates_disabled > /dev/null 2>&1 ; echo $?`
			var42=`cat $log | grep -i "not valid for this system" > /dev/null 2>&1 ; echo $?`
			var43=`cat $log | grep -i "less than minimum" > /dev/null 2>&1 ; echo $?`
			var44=`cat $log | grep -i "connectivity lost" > /dev/null 2>&1 ; echo $?`
			if [ "$var41" == "0" ]
			then
				echo "Updates are disabled. Maybe DC Power is off?"
				echo "Updates are disabled. Maybe DC Power is off?" >> $log
				echo "Updates are disabled. Maybe DC Power is off?" >> $status
				echo "Let's check the DC Power status and see. ."
				echo "Let's check the DC Power status and see. ." >> $log
				echo "Let's check the DC Power status and see. ." >> $status
				power=`ipmitool -I lan -H $host -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
				if [ "$power" == "off" ]
				then
					echo "Yep, the system power is off. Let's turn it on and wait 5 mins, then try to flash again."
					echo "Yep, the system power is off. Let's turn it on and wait 5 mins, then try to flash again." >> $log
					echo "Yep, the system power is off. Let's turn it on and wait 5 mins, then try to flash again." >> $status
					ipmitool -I lan -H $host -U USERID -P PASSW0RD chassis power on
					echo "Sleeping 5 minutes"
					echo "Sleeping 5 minutes" >> $log
					sleep 5m
					varr=`$folder/iflash --package $folder/*.upd --host $host --force --bypass_platform --unattended >> $folder/log.txt 2>&1 ; echo $?`
					if [ "$varr" == "0" ]
					then
						echo "Flash successful. Deuces! :p~"
						echo "Flash Test Passed" >> $log
					else
						echo "Updates are disabled and the system is on. Giving up. ."
						echo "Updates are disabled and the system is on. Giving up. . Test Failed" >> $log
						echo "Updates are disabled and the system is on. Giving up. . Test Failed" >> $status
					fi
				else
					echo "Power is on, so iMM just isn't ready. We'll wait 2 minutes and try again"
					echo "Power is on, so iMM just isn't ready. We'll wait 2 minutes and try again" >> $log
					echo "Power is on, so iMM just isn't ready. We'll wait 2 minutes and try again" >> $status
					echo "Sleeping 2 minutes"
					echo "Sleeping 2 minutes" >> $log
					echo "Sleeping 2 minutes" >> $status
					sleep 2m
					varr=`$folder/iflash --package $folder/*.upd --host $host --force --bypass_platform --unattended >> $folder/log.txt 2>&1 ; echo $?`
					if [ "$varr" == "0" ]
					then
						echo "Flash successful. Deuces! :p~"
						echo "Flash Test Passed" >> $log
					else
						echo "Updates are disabled and the system is on. Giving up. ."
						echo "Updates are disabled and the system is on. Giving up. . Test Failed" >> $log
						echo "Updates are disabled and the system is on. Giving up. . Test Failed" >> $status
					fi
				fi
			fi
			if [ "$var42" == "0" ]
			then
				echo "Wrong Build ID Detected. Mismatched code fails to flash"
				echo "Wrong Build ID Detected. Mismatched code fails to flash Test Failed" >> $log
				echo "Wrong Build ID Detected. Mismatched code fails to flash Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var43" == "0" ]
			then
				echo "Failed to flash. This level of code is too back-level to flash"
				echo "Failed to flash. This level of code is too back-level to flash Test Failed" >> $log
				echo "Failed to flash. This level of code is too back-level to flash Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var44" == "0" ]
			then
				echo "iMM Connectivity lost during update. Update has more-than-likely failed"
				echo "iMM Connectivity lost during update. Update has more-than-likely failed Test Failed" >> $log
				echo "iMM Connectivity lost during update. Update has more-than-likely failed Test Failed" >> $status
				echo "Here's the whole log:"
				cat $log
			fi
			# Turn off locator LED
			ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
			rm -f /var/www/html/queue/$host-locator.txt
			cat $folder/log.txt >> $status
			cat $status >> $complete
			mv -f $status $tcomplete
			exit 4
		fi

		if [ "$var" == "15" ]
		then
			echo "Error code: 15 detected. We have no clue what happened here. Thanks for the info, iflash!"
			echo "Error code: 15 detected. We have no clue what happened here. Thanks for the info, iflash! Test Failed" >> $log
			echo "Error code: 15 detected. We have no clue what happened here. Thanks for the info, iflash! Test Failed" >> $status
			# Turn off locator LED
			ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
			rm -f /var/www/html/queue/$host-locator.txt
			cat $folder/log.txt >> $status
			cat $status >> $complete
			mv -f $status $tcomplete
			exit 15
		fi

	else
		echo "Cannot_find $version files in the repository. ."
		echo "Cannot_find $version files in the repository. . Test Failed" >> $log
		echo "Cannot_find $version files in the repository. . Test Failed" >> $status
		# Turn off locator LED
		ipmitool -H $host -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$host-locator.txt
		cat $folder/log.txt >> $status
		cat $status >> $complete
		mv -f $status $tcomplete
		exit 1
	fi
fi
exit 0
