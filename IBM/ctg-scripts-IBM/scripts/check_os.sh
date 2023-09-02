#!/bin/bash

# Check OS distro remotely

os="$1"
hostip="$2"
command="/root/nmap-5.21/nmap"
expect="/var/www/html/scp.exp"


# First thing we need to do is make sure that the OS is correctly reporting the OS version
echo "Checking to make sure we get a valid version from the OS. .<br>"
check_os=`$command -O -v $hostip | grep Running:`
# echo "check_os data1: $check_os"
if [ "$check_os" == "" ]
then
	echo "Nothing returned from OS check. Checking for VMWare. .<br>"
	check_os_vmware=`$command -O -v $hostip | grep -i vmware > /dev/null 2>&1 ; echo $?`
	if [ "$check_os_vmware" == "0" ]
	then
		echo "VMWare detected. Moving on. .<br>"
        echo "Distro check passed. Moving on. .<br>"
        exit 0
	else
		echo "OS Check returned nothing, we will retry until we get a response. .<br>"
		while [ "$check_os" == "" ]
		do
			echo "Waiting 5 seconds to retry. .<br>"
			sleep 5s
			check_os=`$command -O -v $hostip | grep Running:`
			# echo "check_os data2: $check_os"
		done
		echo "OS version found: $check_os, moving on. .<br>"
	fi
else
	echo "OS version found: $check_os, moving on. .<br>"
fi
# Check for windows or linux

win_check=`echo $os | grep win > /dev/null 2>&1 ; echo $?`
if [ "$win_check" == "0" ]
then
	# We are checking for windows
	# echo "Windows time - $os"

	# First thing we do is nmap the IP and store the output
	nmap_data=`echo $check_os grep Running:`
	# echo "Data found: $nmap_data"
	# Now we check which distro of windows we have
	win2k3_check=`echo $nmap_data | grep 2003 > /dev/null 2>&1 ; echo $?`
	if [ "$win2k3_check" == "0" ]
	then
		distro="win2k3"
		echo "We have win2k3!<br>"
	fi

	win2k8_check=`echo $nmap_data | grep 2008 > /dev/null 2>&1 ; echo $?`
	if [ "$win2k8_check" == "0" ]
	then
		distro="win2k8"
		echo "We have win2k8!<br>"
	fi

	# Last we run a check to see if Linux was discovered
	lin_check=`echo $nmap_data | grep -i linux > /dev/null 2>&1 ; echo $?`
	if [ "$lin_check" == "0" ]
	then
		distro="linux"
		echo "We have linux installed but should be windows!!<br>"
	fi

	# Check for VMware
	vmware_check=`$command -O -v $hostip | grep -i vmware > /dev/null 2>&1 ; echo $?`
	if [ "$vmware_check" == "0" ]
	then
		distro="vmware"
		echo "We have VMware installed but should be windows!!<br>"
	fi

else
	# We are checking for linux

	# echo "Linux time - $os"

	# First we have to check for VMWare, since VMWare 4 doesn't like nmap

	nmap_vmware=`$command -O -v $hostip | grep -i vmware > /dev/null 2>&1 ; echo $?`
	if [ "$nmap_vmware" == "0" ]
	then
		#echo "Data found: $nmap_vmware"
		# We are running VMWare
		distro="vmware"
	else
		# Check nmap data to make sure that linux is installed
		nmap_data=`echo $check_os | grep Running:`
		# echo "Data found: $nmap_data"
		check_linux=`echo $nmap_data | grep -i linux > /dev/null 2>&1 ; echo $?`
		if [ "$check_linux" == "0" ]
		then
			# If this is 0, proceed. If not, we are running windows
			# echo "Linux detected on $hostip, checking version. ."

			# Check to make sure SSH is up and running
			ssh22=`nmap -p 22 $hostip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
			while [ $ssh22 -ne 0 ]
			do
				echo "SSH not ready yet on $hostip, waiting longer. .<br>"
				sleep 5s
				ssh22=`nmap -p 22 $hostip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
			done

			# Since nmap won't give us a description of linux, we need to check /etc/issue to see which distro we have
			ssh-keygen -R $hostip > /dev/null 2>&1
			$expect $hostip > /tmp/$hostip-exp.txt

			echo "Expect output: `cat /tmp/$hostip-exp.txt`<br>"
			out_check=`cat /tmp/$hostip-exp.txt`
			out_num="1"
			while [ "$out_check" == "" ]
			do
				if [ "$out_num" == "7" ]
				then
					echo "Distro Check failed.. Unable to read /etc/issue | SSH problem..<br>"
					exit 1
				else
					echo "Nothing returned from /etc/issue. Trying again. .<br>"
					ssh-keygen -R $hostip > /dev/null 2>&1
					$expect $hostip > /tmp/$hostip-exp.txt
					out_check=`cat /tmp/$hostip-exp.txt`
					let out_num=$out_num+1
				fi
			done
			# Now we check for which distro of linux we have
			rhel_check=`cat /tmp/$hostip-exp.txt | grep -i "Red Hat" > /dev/null 2>&1 ; echo $?`
			#echo "check this: $rhel_check"
			if [ "$rhel_check" == "0" ]
			then
				# echo "We have Red Hat, now check the version. ."
				rhel3_ver=`cat /tmp/$hostip-exp.txt | grep -i "Red Hat" | grep 3\\\. > /dev/null 2>&1 ; echo $?`
				rhel4_ver=`cat /tmp/$hostip-exp.txt | grep -i "Red Hat" | grep 4\\\. > /dev/null 2>&1 ; echo $?`
				rhel5_ver=`cat /tmp/$hostip-exp.txt | grep -i "Red Hat" | grep 5\\\. > /dev/null 2>&1 ; echo $?`
				rhel6_ver=`cat /tmp/$hostip-exp.txt | grep -i "Red Hat" | grep 6\\\. > /dev/null 2>&1 ; echo $?`
				if [ "$rhel3_ver" == "0" ]
				then
					echo "RHEL3 DETECTED!<br>"
					distro="rhel3"
				fi
				if [ "$rhel4_ver" == "0" ]
				then
					echo "RHEL4 DETECTED!<br>"
					distro="rhel4"
				fi
				if [ "$rhel5_ver" == "0" ]
				then
					echo "RHEL5 DETECTED!<br>"
					distro="rhel5"
				fi
				if [ "$rhel6_ver" == "0" ]
				then
					echo "RHEL6 DETECTED!<br>"
					distro="rhel6"
				fi
			fi

			sles_check=`cat /tmp/$hostip-exp.txt | grep -i SUSE > /dev/null 2>&1 ; echo $?`
			if [ "$sles_check" == "0" ]
			then
				# echo "We have SLES, now checking version. ."
				sles9_ver=`cat /tmp/$hostip-exp.txt | grep -i SUSE | grep 9 > /dev/null 2>&1 ; echo $?`
				sles10_ver=`cat /tmp/$hostip-exp.txt | grep -i SUSE | grep 10 > /dev/null 2>&1 ; echo $?`
				sles11_ver=`cat /tmp/$hostip-exp.txt | grep -i SUSE | grep 11 > /dev/null 2>&1 ; echo $?`
				if [ "$sles9_ver" == "0" ]
				then
					echo "SLES9 DETECTED!<br>"
					distro="sles9"
				fi
				if [ "$sles10_ver" == "0" ]
				then
					echo "SLES10 DETECTED!<br>"
					distro="sles10"
				fi
				if [ "$sles11_ver" == "0" ]
				then
					echo "SLES11 DETECTED!<br>"
					distro="sles11"
				fi
			fi
			vmware_check=`cat /tmp/$hostip-exp.txt | grep -i VMware > /dev/null 2>&1 ; echo $?`
			if [ "$vmware-check" == "0" ]
			then
				distro="vmware"
				echo "We have VMWare!<br>"
			fi
		else
			distro="windows"
		fi
	fi
fi

# Now we just need to check that the OS version supplied by Qtester matches what is actually installed on the target system

target_check=`echo $os | grep $distro > /dev/null 2>&1 ; echo $?`
if [ "$target_check" == "0" ]
then
	# If this is 0, then we are good to go. Put status into the log and move on
	echo "Distro check passed. Moving on. .<br>"
else
	# If this returned 1 than we do not have matching OS distro's
	echo "Distro check failed. Qtester says we should have $os installed, but we detected $distro installed on the machine. .<br>"
	exit 1
fi
