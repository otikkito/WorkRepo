#!/bin/bash

iMM="$1"
os="$2"
vars="$3"

# Define our status files
status="/web/status/os_install-$iMM-$os.txt"
tcomplete="/web/complete/os_install-$iMM-$os.txt"
complete="/web/complete/$iMM-complete.txt"

# Turn on locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
echo "on" > /var/www/html/queue/$iMM-locator.txt

# Log our activities
now=`date '+%m/%d/%Y_%H:%M:%S'`
echo "$now - Install OS: $os On: $iMM Vars: $vars" >> /var/log/install_os.log

# First ping 10.10.1.1 and iMM to ensure remote commands will work
pxe_var=`ping 10.10.1.1 -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$pxe_var" == "1" ]
then
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this."
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this." >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
	exit
fi

ping_var=`ping $iMM -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_var" == "1" ]
then
	echo "BMC Cannot be pinged. Please check the connection and re-run this script"
	echo "BMC Cannot be pinged. Please check the connection and re-run this script" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
	exit
else		# Begin main OS Install portion
	echo "TEST STARTED -- os_install $os $iMM "
	echo "$os INSTALL STARTED -- $iMM " > $status
	echo "$iMM is pingable, continuing. ."
	echo "$iMM is pingable, continuing. ." >> $status
	
# Now import machine data into temporary file
	mysql_var=`mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" | wc -l`
	if [ $mysql_var -gt "1" ]
	then
		echo "Database results were found, continuing. ."
		echo "Database results were found, continuing. ." >> $status
		mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" > /web/queue/$iMM-info.txt
	else
		# If you failed here, then the server info is not in the database..
		echo "No DB results found, please input machine data into database"
		echo "No DB results found, please input machine data into database" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	fi
# Now we setup our variables from the DB
	mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" > /var/www/html/queue/$iMM-info.txt
	if [ ! -e /var/www/html/queue/$iMM-info.txt ]
	then
		echo "No DB results found, please input machine data into database"
		echo "No DB results found, please input machine data into database" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	fi
	host_name=`cat /web/queue/$iMM-info.txt | grep host_name | awk '{print $2}'`
	server_name=`cat /web/queue/$iMM-info.txt | grep server_name | awk '{print $2}'`
	mtm=`cat /web/queue/$iMM-info.txt | grep mtm | awk '{print $2}'`
	serial=`cat /web/queue/$iMM-info.txt | grep serial | awk '{print $2}'`
	uuid=`cat /web/queue/$iMM-info.txt | grep uuid | awk '{print $2}'`
	asset=`cat /web/queue/$iMM-info.txt | grep asset | awk '{print $2}'`
	ip=`cat /web/queue/$iMM-info.txt | grep bmc_ip | head -n 1| awk '{print $2}'`
	nic1=`cat /web/queue/$iMM-info.txt | grep nic1 | awk '{print $2}'`
	nic1_mac=`echo ${nic1//:/-}`
	nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
	apc_ip=`cat /web/queue/$iMM-info.txt | grep apc_ip | awk '{print $2}'`
	apc_port=`cat /web/queue/$iMM-info.txt | grep apc_port | awk '{print $2}'`
	pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
	xencheck=`echo $os | grep xen > /dev/null 2>&1 ; echo $?`

# Remove any pre-existing OS-IP file
rm -f /var/www/html/queue/$nic1_mac.txt

###############  This section is being removed because static-DHCP sucks...  ################
# This section sets up the Static IP Address for NIC1 which is required for checking the OS install status
	# Remove any existing static IP
#	echo "Removing any existing IP configuration for $nic1"
#	echo "Removing any existing IP configuration for $nic1" >> $status
#		# Lock file section
#		while [ -e "/web/queue/lock" ]
#			do
#			echo "File is locked, will wait 20 seconds and try again."
#			echo "File is locked, will wait 20 seconds and try again." >> $status
#			sleep 20
#			done
#		if [ ! -e "/web/queue/lock" ]
#		then
#			touch /web/queue/lock
#		fi
#	ssh_rem=`ssh root@10.10.1.1 "./dns-rem.sh $nic1"`
#	if [ "$ssh_rem" == "BAD MAC ADDRESS" ] || [ "$ssh_rem" == "Success!" ]
#	then
#		echo "MAC $nic1 removed successfully. ."
#		echo "MAC $nic1 removed successfully. ." >> $status
#	else
#		echo "failed to remove MAC $nic1 because $ssh_rem"
#		echo "failed to remove MAC $nic1 because $ssh_rem" >> $status
#	fi
#
#	# Now we add our host name and MAC addy to get a static IP
#	echo "Getting Static IP for $nic1. ."
#	echo "Getting Static IP for $nic1. ." >> $status
#	ssh_add=`ssh root@10.10.1.1 "./dns-add.sh $nic1 $host_name"`
#	ssh_add_var=`echo $ssh_add | awk '{print $1}'`
#	ssh_add_ip=`echo $ssh_add | awk '{print $4}'`
#	if [ "$ssh_add_var" == "Unique" ]
#	then
#		echo "Added $nic1 and got IP $ssh_add_ip"
#		echo "Added $nic1 and got IP $ssh_add_ip" >> $status
#	else
#		echo "Failed to add $mac into IP database because $ssh_add"
#		echo "Failed to add $mac into IP database because $ssh_add" >> $status
#		exit
#	fi
#		rm -f /web/queue/lock
#
# Now we need to check for and clear any existing PXE config
	
	if [ -f "$pxe_file" ]
	then
		echo "File $pxe_file exists, clearing config. ."
		echo "File $pxe_file exists, clearing config. ." >> $status
		rm -f $pxe_file
	else
		echo "$pxe_file does not exist, continuing to next section. ."
		echo "$pxe_file does not exist, continuing to next section. ." >> $status
	fi
# Now we need to setup a new PXE config file using variables from above

	# First we copy over a generic template
	cp /web/generic/default $pxe_file
	echo "Generic PXE file copied over. ."
	echo "Generic PXE file copied over. ." >> $status

# Now we need to setup OS Specific things, so first we check the OS Type and set it to linux or windows
	os_var=`echo $os | grep -i win > /dev/null 2>&1 ; echo $?`
	if [ "$os_var" == "0" ]
	then
		type="windows"
	else
		type="linux"
	fi
	echo "$type $os OS install detected. ."
	echo "$type $os OS install detected. ." >> $status
	
# Now that we know the type of install, move on to setup OS-specific stuff
	# First, we'll setup windows
	if [ "$type" == "windows" ]
	then	# Start windows specific stuff
		echo "Setting up PXE config file. ."
		echo "Setting up PXE config file. ." >> $status
		bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
		if [ "$bit_var" == "0" ]
		then
			echo "	kernel Boot/pxeboot.0" >> $pxe_file
		else
			echo "	kernel Legc/pxeboot.0" >> $pxe_file
		fi

		# Begin section to setup the MAC .BAT file, first we need to know the exact $os version
		win2k3_x86=`echo $os | grep win2k3_x86 > /dev/null 2>&1 ; echo $?`
		win2k3_x64=`echo $os | grep win2k3_x64 > /dev/null 2>&1 ; echo $?`
		win2k8_x86=`echo $os | grep win2k8_x86 > /dev/null 2>&1 ; echo $?`
		win2k8_x64=`echo $os | grep win2k8_x64 > /dev/null 2>&1 ; echo $?`

		if [ "$win2k3_x86" == "0" ]
		then
			cat /var/www/html/generic/win2k3_x86.bat > /mnt/58/winpe/$nic1_mac.bat
			echo ""
		fi

		if [ "$win2k3_x64" == "0" ]
		then
			# Do this for Win2k3_x64_DC
			cat /var/www/html/generic/win2k3_x64.bat > /mnt/58/winpe/$nic1_mac.bat
		fi

		if [ "$win2k8_x86" == "0" ]
		then
			# Do this for Win2k8_x86_DC
			cat /var/www/html/generic/win2k8_x86.bat > /mnt/58/winpe/$nic1_mac.bat
		fi

		if [ "$win2k8_x64" == "0" ]
		then
			# Do this for Win2k8_x64_DC
			cat /var/www/html/generic/win2k8_x64.bat > /mnt/58/winpe/$nic1_mac.bat
		fi
		
		echo "Windows specific stuff completed. ."
		echo "Windows specific stuff completed. ." >> $status
	fi	# End windows specific stuff
	
	if [ "$type" == "linux" ]
	then	# Start linux specific stuff
		echo "	kernel $os-vmlinuz" >> $pxe_file

			# Check for linux version
			bit_var=`echo $os | grep 32bit > /dev/null 2>&1 ; echo $?`
			rhel_var=`echo $os | grep rhel > /dev/null 2>&1 ; echo $?`
			rhel3_var=`echo $os | grep rhel3 > /dev/null 2>&1 ; echo $?`
			if [ "$rhel3_var" == "0" ]
			then
			distro="rhel3"
			fi
			rhel4_var=`echo $os | grep rhel4 > /dev/null 2>&1 ; echo $?`
			if [ "$rhel4_var" == "0" ]
			then
			distro="rhel4"
			fi
			rhel5_var=`echo $os | grep rhel5 > /dev/null 2>&1 ; echo $?`
			if [ "$rhel5_var" == "0" ]
			then
			distro="rhel5"
			fi
			sles_var=`echo $os | grep sles > /dev/null 2>&1 ; echo $?`
			sles9_var=`echo $os | grep sles9 > /dev/null 2>&1 ; echo $?`
			if [ "$sles9_var" == "0" ]
			then
			distro="sles9-sp3"
			fi
			sles10_var=`echo $os | grep sles10 > /dev/null 2>&1 ; echo $?`
			if [ "$sles10_var" == "0" ]
			then
			distro="sles10-sp2"
			fi
			sles11_var=`echo $os | grep sles11 > /dev/null 2>&1 ; echo $?`
			if [ "$sles11_var" == "0" ]
			then
			distro="sles11"
			fi
			vmware_var=`echo $os | grep vmware > /dev/null 2>&1 ; echo $?`
			vmware2_var=`echo $os | grep "vmware-2" > /dev/null 2>&1 ; echo $?`
			if [ "$vmware2_var" == "0" ]
			then
			distro="vmware-2"
			fi
			vmware3_var=`echo $os | grep "vmware-3" > /dev/null 2>&1 ; echo $?`
			if [ "$vmware3_var" == "0" ]
			then
			distro="vmware-3"
			fi
			vmware4_var=`echo $os | grep "vmware-4" > /dev/null 2>&1 ; echo $?`
			if [ "$vmware4_var" == "0" ]
			then
			distro="vmware-4"
			fi

			# RHEL / VMWare stuff
			if [ "$rhel_var" == "0" ] || [ "$vmware_var" == "0" ]
			then	#Start RHEL/VMware Stuff
			echo "Setting up PXE config file. ."
			echo "Setting up PXE config file. ." >> $status
			if [ "$xencheck" == "0" ]
			then
			os=`echo ${os//-xen/}`
			fi
				if [ "$rhel4_var" == "0" ] || [ "$rhel3_var" == "0" ]
				then
					echo "	append ks=nfs:10.10.201.58:/data/$os/01-$nic1_var.cfg initrd=$os-initrd.img devfs=nomount ramdisk_size=9216 ksdevice=eth0 console=tty1" >> $pxe_file
				else
					if [ "$distro" == "vmware-4" ]
					then
						echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 mem=512M ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg" >> $pxe_file
						echo "  IPAPPEND 2" >> $pxe_file
					else
						echo "	append noipv6 noreboot=1 ks=nfs:10.10.201.58:/data/$os/01-$nic1_var.cfg initrd=$os-initrd.img devfs=nomount ramdisk_size=9216 ksdevice=eth0 console=tty1" >> $pxe_file
					fi
				fi
			echo "Setting up $os config file. ."
			if [ "$xencheck" == "0" ]
			then
			sed "s|/data/nfs|/data/$os|g" /web/generic/$distro-xen-ks-nfs.cfg > /mnt/nfs/$os/01-$nic1_var.cfg
			else
			sed "s|/data/nfs|/data/$os|g" /web/generic/$distro-ks-nfs.cfg > /mnt/nfs/$os/01-$nic1_var.cfg
			fi
				sed "s/replace_me/$ip/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/$ip.cfg
				mv /tmp/$ip.cfg /mnt/nfs/$os/01-$nic1_var.cfg
			fi	#End RHEL/VMWare Stuff

			# SLES Stuff

			if [ "$sles_var" == "0" ]
			then
			if [ "$xencheck" == "0" ]
			then
			os=`echo ${os//-xen/}`
			fi
				echo "Setting up PXE config file. ."
				echo "Setting up PXE config file. ." >> $status
				echo "	append apic console=tty1 load_ramdisk=1 initrd=$os-initrd.img autoyast=nfs://10.10.201.58/data/$os/01-$nic1_var.xml install=nfs://10.10.201.58/data/$os/ instmode=nfs" >> $pxe_file
				echo "Setting up $os config file. ."
				if [ "$xencheck" == "0" ]
				then
				sed "s/ipaddr/$ip/g" /web/generic/$distro-autoyast-xen.xml > /mnt/nfs/$os/01-$nic1_var.xml
				else
				sed "s/ipaddr/$ip/g" /web/generic/$distro-autoyast.xml > /mnt/nfs/$os/01-$nic1_var.xml
				fi
				sed "s/replace_me/$ip/g" /mnt/nfs/$os/01-$nic1_var.xml > /tmp/$ip.xml
				mv /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml
			fi	#End SLES Stuff
                echo "linux specific stuff completed. ."
                echo "linux specific stuff completed. ." >> $status
	fi	# End linux specific stuff

# This is the last section that is generic for both linux and windows

	# Now we need to setup the boot order on the host using ASU
	echo "Setting up boot order through IPMI. ."
	echo "Setting up boot order through IPMI. ." >> $status
	ipmitool -I lanplus -H $ip -C 3 -U USERID -P PASSW0RD chassis bootdev pxe

	# Last we check the power state and reset/power on accordingly
	power=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
	if [ "$power" == "on" ]
	then
		ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
	else
		ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
	fi

fi	# End main OS Install portion
echo "$type OS Install now starting. ."
echo "$type OS Install now starting. ." >> $status
if [ "$type" == "windows" ]
then
	sleep_var="2m"
	wait_var="2m"
else
	sleep_var="2m"
	wait_var="2m"
fi
echo "Script will sleep $sleep_var for OS install. ."
echo "Script will sleep $sleep_var for OS install. ." >> $status
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM"
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM" >> $status
# Turn on locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255 > /dev/null 2>&1
echo "on" > /var/www/html/queue/$iMM-locator.txt

sleep $sleep_var
echo "Waiting for Desktop. ."
echo "Waiting for Desktop. ." >> $status
echo "TEST RUNNING os_install $os $iMM"
echo "TEST RUNNING os_install $os $iMM" >> $status

# Start section that monitors the queue folder for OS completion/IP address retrieval
sleep_time=`echo ${sleep_var//m/}`
wait_time=`echo ${wait_var//m/}`
while [ ! -e /var/www/html/queue/$nic1_mac.txt ]
do
	reset_time="4m"
	total_time=`expr $sleep_time + $wait_time`
	wait_time=`expr $wait_time + 2`
	if [ "$total_time" == "50" ] && [ "$ac_cycle" == "yes" ]
	then	# Check for OS install fail
		# This means the OS install has failed miserably so we'll call it a FAILED test
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	fi
	if [ "$total_time" == "50" ]
	then
		# This means the OS install has hung up and needs A/C cycling to (hopefully) finish
		echo "OS Install has hung up..  "
		# Lets check the power state to make sure DC power is on
		power_check=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power_check" == "on" ]
		then
		echo "Power is on, so we will send A/C cycle command to try and revive it. ."
		snmpset -v1 -c private $apc_ip .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$apc_port i 6
		echo "A/C cycle sent, now we re-start timer. ."
		sleep_time="30"
		wait_time="2"
		ac_cycle="yes"
		else
		echo "Seems the Power button has been pressed and DC is off. Issuing Power on command. ."
		ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
		# Turn on locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
		echo "on" > /var/www/html/queue/$iMM-locator.txt
		fi
		sleep $reset_time
	fi
	echo "OS not ready yet, waited $total_time, waiting longer for /var/www/html/queue/$nic1_mac.txt to appear. ."
	echo "TEST RUNNING -- os_install $os $iMM"
	# Turn on locator LED
	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
	echo "on" > /var/www/html/queue/$iMM-locator.txt
	sleep $wait_var
done
# Old command -- ssh_add_ip=`cat /var/www/html/queue/$nic1_mac.txt | awk '{print $14}'`
echo "Getting MAC $nic1_mac IP info. ."
ipaddr=`cat /var/www/html/queue/$nic1_mac.txt | head -n 1`
ipaddr=`echo ${ipaddr// /}`
ipaddr=`echo ${ipaddr//../}`
ipaddr=`echo ${ipaddr//IPAddress:/}`
ipaddr=`echo ${ipaddr//IPv4Address:/}`
ipaddr=`echo ${ipaddr//.:/}`
ipaddr=`echo ${ipaddr//IPAddress/}`
ipaddr=`echo ${ipaddr//IPv4Address/}`
# ssh22=`nmap -p 22 $ipaddr | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
# while [ $ssh22 -ne 0 ]
# do
# echo "SSH not ready yet on $ipaddr, waiting longer. ."
# echo "SSH not ready yet, waiting longer. ." >> $status
# sleep $wait_var
# ssh22=`nmap -p 22 $ipaddr | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
# done

######################    This section is being removed since DHCP sucks    ##################
#if [ "$vmware_var" == "0" ]
#then	# This is for slack VMWare, check to see when OS is complete
#	while [ ! -e /var/www/html/queue/$ip.txt ]
#	do
#		echo "Desktop not ready yet, waiting longer. ."
#		echo "Desktop not ready yet, waiting longer. ." >> $status
#		sleep $wait_var
#	done
#		ssh_add_ip=`cat /var/www/html/queue/$ip.txt | awk '{print $3}'`
#		ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#		while [ $ssh22 -ne 0 ]
#		do
#		echo "Desktop not ready yet, waiting longer. ."
#		echo "Desktop not ready yet, waiting longer. ." >> $status
#		sleep $wait_var
#		ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#		done
#else	# If we're not VMWare, go to  our normal OS check using ssh
#ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#while [ $ssh22 -ne 0 ]
#do
#	echo "Desktop not ready yet, waiting longer. ."
#	echo "Desktop not ready yet, waiting longer. ." >> $status
#	sleep $wait_var
#	ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#done
#sleep 13
#fi
echo "$os installation completed on $host_name - IP $ipaddr"
echo "$os installation completed on $host_name - IP $ipaddr" >> $status
echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
echo "TEST PASSED -- os_install $os $iMM"
echo "TEST PASSED -- os_install $os $iMM" >> $status
# Turn off locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
rm -f /var/www/html/queue/$iMM-locator.txt

# Cleanup on ailse 7
rm -f /web/queue/$iMM-info.txt
rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
cat $status >> $complete
mv -f $status $tcomplete

# exit
