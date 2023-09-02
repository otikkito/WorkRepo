#!/bin/bash

# This script is made to flash iMM/uEFI/pDSA code remotely VIA a simple web interface

# Define our variables. These will be 3 arguments:  type= and version= and host=
# For example:  ./uefi_flash.sh type=uefi@level=g0e104t@host=10.10.1.1

# First we need to set up our vars

split="$1"
type=`echo ${split//@/ } | awk '{print $1}' | tr [A-Z] [a-z]`
version=`echo ${split//@/ } | awk '{print $2}' | tr [A-Z] [a-z]`
host=`echo ${split//@/ } | awk '{print $3}' | tr [A-Z] [a-z]`
type=`echo ${type//type=/ }`
version=`echo ${version//version=/ }`
host=`echo ${host//host=/ }`
log="/tmp/flash/$host/log.txt"
folder="/tmp/flash/$host"
rm -rf $folder
mkdir -p $folder

echo "Flash Started at `date '+%m/%d/%Y_%H:%M:%S'`" > $log

# Now we check that the iMM can be pinged

ping_var=`ping $host -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_var" == "1" ]
then
	echo "iMM Cannot be pinged. Please check the connection and re-run this script"
	echo "iMM Cannot be pinged. Please check the connection and re-run this script" >> $log
	exit 1
else
	# The iMM can be pinged, so we continue with the main flashing section
	echo "iMM can be pinged, lets continue. ."
	echo "iMM can be pinged, lets continue. ." >> $log
	
	# Now that we know the iMM is up we need to grab the code and extract it into /tmp/flash/<IP_Address>

	file_check=`ls /data/codes/ibm_fw*$type*$version*.bin > /dev/null 2>&1 ; echo $?`
	file=`ls /data/codes/ibm_fw*$type*$version*.bin`
	if [ "$file_check" == "0" ]
	then
		echo "Found: $file, continuing. ."
		echo "Found: $file, continuing. ." >> $log

		# Start the main flash portion here

		# Extract our files

		$file -x $folder

		# Now that we have our files extracted, lets run iflash and redirect the output into a file for later

		var=`$folder/iflash --package $folder/*.upd --host $host --force --bypass_platform --unattended >> $folder/log.txt 2>&1 ; echo $?`
		if [ "$var" == "0" ]
		then
			echo "Flash successful. Deuces! :p~"
			echo "Flash successful." >> $log
		fi

		if [ "$var" == "3" ]
		then
			echo "Error code: 3 detected. Let's see which error this is. . ."
			echo "Error code: 3 detected. Let's see which error this is. . ." >> $log
			var31=`cat $log | grep -i "failed to create a transaction" > /dev/null 2>&1 ; echo $?`
			var32=`cat $log | grep -i "waiting for the IMM to reach a ready state" > /dev/null 2>&1 ; echo $?`
			var33=`cat $log | grep -i "Unable to connect to IMM" > /dev/null 2>&1 ; echo $?`
			var34=`cat $log | grep -i "Another update is already" > /dev/null 2>&1 ; echo $?`
			if [ "$var31" == "0" ]
			then
				echo "iMM not in ready state. Failed to create transaction"
				echo "iMM not in ready state. Failed to create transaction" >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var32" == "0" ]
			then
				echo "iMM Not in ready state."
				echo "iMM Not in ready state." >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var33" == "0" ]
			then
				echo "Unable to connect to iMM."
				echo "Unable to connect to iMM." >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var34" == "0" ]
			then
				echo "Another update is already in progress on this iMM."
				echo "Another update is already in progress on this iMM." >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			exit 3
		fi

		if [ "$var" == "4" ]
		then
			echo "Error code: 4 detected. Let's see which error this is. . ."
			echo "Error code: 4 detected. Let's see which error this is. . ." >> $log
			var41=`cat $log | grep -i updates_disabled > /dev/null 2>&1 ; echo $?`
			var42=`cat $log | grep -i "not valid for this system" > /dev/null 2>&1 ; echo $?`
			var43=`cat $log | grep -i "less than minimum" > /dev/null 2>&1 ; echo $?`
			var44=`cat $log | grep -i "connectivity lost" > /dev/null 2>&1 ; echo $?`
			if [ "$var41" == "0" ]
			then
				echo "Updates are disabled. Maybe DC Power is off?"
				echo "Updates are disabled. Maybe DC Power is off?" >> $log
				echo "Let's check the DC Power status and see. ."
				echo "Let's check the DC Power status and see. ." >> $log
				power=`ipmitool -I lan -H $host -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
				if [ "$power" == "off" ]
				then
					echo "Yep, the system power is off. Let's turn it on and wait 5 mins, then try to flash again."
					echo "Yep, the system power is off. Let's turn it on and wait 5 mins, then try to flash again." >> $log
					ipmitool -I lan -H $host -U USERID -P PASSW0RD chassis power on
					echo "Sleeping 5 minutes"
					echo "Sleeping 5 minutes" >> $log
					sleep 5m
					varr=`$folder/iflash --package $folder/*.upd --host $host --force --bypass_platform --unattended >> $folder/log.txt 2>&1 ; echo $?`
					if [ "$varr" == "0" ]
					then
						echo "Flash successful. Deuces! :p~"
						echo "Flash successful." >> $log
					else
						echo "Updates are disabled and the system is on. Giving up. ."
						echo "Updates are disabled and the system is on. Giving up. ." >> $log
						echo "Here's the whole log:"
						cat $log
					fi
				fi
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var42" == "0" ]
			then
				echo "Wrong Build ID Detected. Mismatched code fails to flash"
				echo "Wrong Build ID Detected. Mismatched code fails to flash" >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var43" == "0" ]
			then
				echo "Failed to flash. This level of code is too back-level to flash"
				echo "Failed to flash. This level of code is too back-level to flash" >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			if [ "$var44" == "0" ]
			then
				echo "iMM Connectivity lost during update. Update has more-than-likely failed"
				echo "iMM Connectivity lost during update. Update has more-than-likely failed" >> $log
				echo "Here's the whole log:"
				cat $log
			fi
			exit 4
		fi

		if [ "$var" == "15" ]
		then
			echo "Error code: 15 detected. We have no clue what happened here. Thanks for the info, iflash!"
			echo "Error code: 15 detected. We have no clue what happened here. Thanks for the info, iflash!" >> $log
			exit 15
		fi

	else
		echo "Cannot find any $version files in the repository. ."
		echo "Cannot find any $version files in the repository. ." >> $log
		exit 1
	fi
fi
exit 0
