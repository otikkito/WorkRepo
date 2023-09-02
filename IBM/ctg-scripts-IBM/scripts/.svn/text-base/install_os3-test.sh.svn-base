#!/bin/bash

iMM="$1"
slot="$2"
os="$3"
vars="$4"

# Define our status files
status="/web/status/os_install-$iMM-$slot-$os.txt"
tcomplete="/web/complete/os_install-$iMM-$slot-$os.txt"
complete="/web/complete/$iMM-$slot-complete.txt"

# Turn on locator LED
/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
echo "on" > /var/www/html/queue/$iMM-$slot-locator.txt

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
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
	exit
fi

ping_var=`ping localhost -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_var" == "1" ]
then
	echo "iMM Cannot be pinged. Please check the connection and re-run this script"
	echo "iMM Cannot be pinged. Please check the connection and re-run this script" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		# Turn off locator LED
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
	exit
else		# Begin main OS Install portion
	echo "TEST STARTED -- os_install $os $iMM "
	echo "$os INSTALL STARTED -- $iMM " > $status

# Get MAC Address of blade
	nic1=`/var/www/html/amm-get_mac.exp $iMM $slot | grep "MAC Address 1:" | awk '{print $4}'`
	nic1=`echo $nic1 | tr -d "\n"`
	nic1=`echo $nic1 | tr -d "\r"`
	echo "MAC Address: $nic1"
	nic1_mac=`echo ${nic1//:/-}`
	nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
	pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
	xencheck=`echo $os | grep xen > /dev/null 2>&1 ; echo $?`

# Remove any pre-existing OS-IP file
rm -f /var/www/html/queue/$nic1_mac.txt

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
	echo "Setting up boot order. ."
	echo "Setting up boot order. ." >> $status
	/var/www/html/amm-boot_pxe.exp $iMM $slot > /dev/null 2>&1

	# Last we reset power
	/var/www/html/amm-reset_blade.exp $iMM $slot > /dev/null 2>&1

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

# Now we wait 8 minutes for the OS install to start, then change boot order back
echo "Sleeping 8m for PXE to complete at `date '+%m/%d/%Y_%H:%M:%S'`"
sleep 8m
echo "8m sleep over, change boot order. ."

/var/www/html/amm-boot_hd0.exp $iMM $slot > /dev/null 2>&1

echo "Script will sleep $sleep_var for OS install. ."
echo "Script will sleep $sleep_var for OS install. ." >> $status
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM"
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM" >> $status
# Turn on locator LED
/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
echo "on" > /var/www/html/queue/$iMM-$slot-locator.txt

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
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	fi
	if [ "$total_time" == "50" ]
	then
		# This means the OS install has hung up and needs D/C cycling to (hopefully) finish
		echo "OS Install has hung up..  "
		echo "OS Install has hung up..  " >> $status
		echo "Seems the Power button has been pressed and DC is off. Issuing Power on command. ."
		echo "Install Tanked Seems the Power button has been pressed and DC is off. Issuing Power on command. ." >> $status
		/var/www/html/amm-reset_blade.exp $iMM $slot > /dev/null 2>&1
		# Turn on locator LED
		/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
		echo "on" > /var/www/html/queue/$iMM-$slot-locator.txt
		sleep $reset_time
	fi
	echo "OS not ready yet, waited $total_time, waiting longer for /var/www/html/queue/$nic1_mac.txt to appear. ."
	echo "TEST RUNNING -- os_install $os $iMM"
	# Turn on locator LED
	/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
	echo "on" > /var/www/html/queue/$iMM-$slot-locator.txt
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
/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
rm -f /var/www/html/queue/$iMM-$slot-locator.txt

# Cleanup on ailse 7
rm -f /web/queue/$iMM-info.txt
rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
cat $status >> $complete
mv -f $status $tcomplete

# exit
