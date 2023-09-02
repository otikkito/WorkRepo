#!/bin/bash

iMM="$1"
os="$2"
vars="$3"
num="$4"

# Define our status files
status="/web/status/os_install-$iMM-$num-$os.html"
tcomplete="/web/complete/os_install-$iMM-$num-$os.html"
complete="/web/complete/$iMM-complete.html"

# Turn on locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
echo "on" > /var/www/html/queue/$iMM-locator.txt

# Log our activities
now=`date '+%m/%d/%Y_%H:%M:%S'`

# Start our log files out
echo "<html><body>" > $status
echo "<img src=\"/qtesterImages/BANNER.png\"></img><hr color='blue'><br>" >> $status


# echo "<br>" >> $complete
# echo "--------------------------------------------<br>" >> $complete
# echo "-----------Starting $os Install<br>" >> $complete
# echo "--------------------------------------------<br>" >> $complete
# echo "$now - Started Install: $os On: $iMM Vars: $vars" >> /var/log/install_os.log

# First ping 10.10.1.1 and iMM to ensure remote commands will work
pxe_var=`ping 10.10.1.1 -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$pxe_var" == "1" ]
then
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this."
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this.<br><br>" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br><br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br><br>" >> $status
		echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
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
	echo "iMM Cannot be pinged. Please check the connection and re-run this script"
	echo "iMM Cannot be pinged. Please check the connection and re-run this script<br>" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
		echo "$now - Failed Install: $os On: $iMM cannot ping iMM" >> /var/log/install_os.log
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
	echo "$os INSTALL STARTED -- $iMM <br>" >> $status
	echo "$iMM is pingable, continuing. ."
	echo "$iMM is pingable, continuing. .<br>" >> $status
	
# Now import machine data into temporary file
	mysql_var=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | wc -l`
	if [ $mysql_var -gt "1" ]
	then
		echo "Database results were found, continuing. ."
		echo "Database results were found, continuing. .<br>" >> $status
		mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" > /var/www/html/queue/$iMM-info.txt
	else
		# If you failed here, then the server info is not in the database..
		echo "No DB results found, please input machine data into database"
		echo "No DB results found, please input machine data into database<br>" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
		echo "$now - Failed Install: $os On: $iMM no DB results found" >> /var/log/install_os.log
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
	mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" > /var/www/html/queue/$iMM-info.txt
	if [ ! -e /var/www/html/queue/$iMM-info.txt ]
	then
		echo "No DB results found, please input machine data into database"
		echo "No DB results found, please input machine data into database<br>" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
		echo "$now - Failed Install: $os On: $iMM no DB results found" >> /var/log/install_os.log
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
	ip=`cat /web/queue/$iMM-info.txt | grep ip | head -n 1| awk '{print $2}'`
	imm_mac=`cat /web/queue/$iMM-info.txt | grep imm_mac | awk '{print $2}'`
	nic1=`cat /web/queue/$iMM-info.txt | grep nic1 | awk '{print $2}'`
	nic1=`echo $nic1 | tr [a-z] [A-Z]`
	nic1_mac=`echo ${nic1//:/-}`
	nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
	nic2=`cat /web/queue/$iMM-info.txt | grep nic2 | awk '{print $2}'`
	apc_ip=`cat /web/queue/$iMM-info.txt | grep apc_ip | awk '{print $2}'`
	apc_port=`cat /web/queue/$iMM-info.txt | grep apc_port | awk '{print $2}'`
	pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
	xencheck=`echo $os | grep xen > /dev/null 2>&1 ; echo $?`
	echo "Chris: $nic1 - $nic1_mac - $nic1_var - $pxe_file"

# Remove any pre-existing OS-IP file
rm -f /var/www/html/queue/$nic1_mac*

# Check the OS version for EFI or not
efi_true=`echo $os | grep EFI > /dev/null 2>&1 ; echo $?`
if [ "$efi_true" == "0" ]
then
	echo "EFI os install detected. ."
	echo "EFI os install detected. .<br>" >> $status
else
	echo "Legacy os install detected. ."
	echo "Legacy os install detected. .<br>" >> $status

	# Check DNS/DHCP Page for this MAC
	echo "Running DNS/DHCP check on $nic1"
	echo "Running DNS/DHCP check on $nic1<br>" >> $status
	dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep -i "bootx64\|bomc" > /dev/null 2>&1 ; echo $?`
	if [ "$dhcp_check" == "0" ]
	then
		echo "$nic1 is currently set for EFI, removing it. ."
		echo "$nic1 is currently set for EFI, removing it. .<br>" >> $status
		echo "<pre>" >> $status
		links -dump "http://10.10.1.1/dns/update.php?host=$host_name&malta= &remove=on" >> $status
		echo "</pre>" >> $status
	else
		echo "$nic1 is not registered in DNS/DHCP"
		echo "$nic1 is not registered in DNS/DHCP<br>" >> $status
	fi
fi
###############  This section is being removed because static-DHCP sucks...  ################
# This section sets up the Static IP Address for NIC1 which is required for checking the OS install status
	# Remove any existing static IP
#	echo "Removing any existing IP configuration for $nic1"
#	echo "Removing any existing IP configuration for $nic1<br>" >> $status
#		# Lock file section
#		while [ -e "/web/queue/lock" ]
#			do
#			echo "File is locked, will wait 20 seconds and try again."
#			echo "File is locked, will wait 20 seconds and try again.<br>" >> $status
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
#		echo "MAC $nic1 removed successfully. .<br>" >> $status
#	else
#		echo "failed to remove MAC $nic1 because $ssh_rem"
#		echo "failed to remove MAC $nic1 because $ssh_rem<br>" >> $status
#	fi
#
#	# Now we add our host name and MAC addy to get a static IP
#	echo "Getting Static IP for $nic1. ."
#	echo "Getting Static IP for $nic1. .<br>" >> $status
#	ssh_add=`ssh root@10.10.1.1 "./dns-add.sh $nic1 $host_name"`
#	ssh_add_var=`echo $ssh_add | awk '{print $1}'`
#	ssh_add_ip=`echo $ssh_add | awk '{print $4}'`
#	if [ "$ssh_add_var" == "Unique" ]
#	then
#		echo "Added $nic1 and got IP $ssh_add_ip"
#		echo "Added $nic1 and got IP $ssh_add_ip<br>" >> $status
#	else
#		echo "Failed to add $mac into IP database because $ssh_add"
#		echo "Failed to add $mac into IP database because $ssh_add<br>" >> $status
#		exit
#	fi
#		rm -f /web/queue/lock
#
# Now we need to check for and clear any existing PXE config
	
	if [ -f "$pxe_file" ]
	then
		echo "File $pxe_file exists, clearing config. ."
		echo "File $pxe_file exists, clearing config. .<br>" >> $status
		rm -f $pxe_file
	else
		echo "$pxe_file does not exist, continuing to next section. ."
		echo "$pxe_file does not exist, continuing to next section. .<br>" >> $status
	fi
# Now we need to setup a new PXE config file using variables from above

	# First we copy over a generic template
	cp /web/generic/default $pxe_file
	echo "Generic PXE file copied over. ."
	echo "Generic PXE file copied over. .<br>" >> $status

# Now we need to setup OS Specific things, so first we check the OS Type and set it to linux or windows
	os_var=`echo $os | grep -i win > /dev/null 2>&1 ; echo $?`
	if [ "$os_var" == "0" ]
	then
		type="windows"
	else
		type="linux"
	fi
	echo "$type $os OS install detected. ."
	echo "$type $os OS install detected. .<br>" >> $status
	
# Now that we know the type of install, move on to setup OS-specific stuff
	# First, we'll setup windows
	if [ "$type" == "windows" ]
	then	# Start windows specific stuff
		echo "Setting up PXE config file. ."
		echo "Setting up PXE config file. .<br>" >> $status
		os_version=`echo ${os//_DC}`
		rm -f /mnt/58/winpe/$nic1_mac.bat

		# Begin section to setup the MAC .BAT file, first we need to know the exact $os version
		win2k3_x86=`echo $os | grep win2k3_x86 > /dev/null 2>&1 ; echo $?`
		win2k3_x64=`echo $os | grep win2k3_x64_DC > /dev/null 2>&1 ; echo $?`
		win2k8_x86=`echo $os | grep win2k8_x86_DC > /dev/null 2>&1 ; echo $?`
		win2k8_x64=`echo $os | grep win2k8_x64_DC > /dev/null 2>&1 ; echo $?`
		win2k8_r2=`echo $os | grep win2k8_x64_R2 > /dev/null 2>&1 ; echo $?`
		efi_r2=`echo $os | grep win2k8_x64_EFI_R2 > /dev/null 2>&1 ; echo $?`

		# Clear out any left-over files
		rm -f /mnt/58/winpe/$nic1_mac.*

		if [ "$win2k3_x86" == "0" ]
		then
			/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
				rbc_check=`echo $os | grep RBC > /dev/null 2>&1 ; echo $?`
				if [ "$rbc_check" == "0" ]
				then
					cat /var/www/html/generic/win2k3_x86_RBC.bat > /mnt/58/winpe/$nic1_mac.bat
				else
					cat /var/www/html/generic/win2k3_x86.bat > /mnt/58/winpe/$nic1_mac.bat
				fi
			else
				os_version=`echo ${os//_DC}`
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "	kernel diskless3-vmlinuz" >> $pxe_file
				echo "	append mem=8G maxcpus=4 initrd=d3 root=/dev/ram0 init=disklessrc NFSROOT=10.10.201.58:/data/diskless3 ramdisk_size=23000 ETHERNET=eth0 SNAPSHOT=$os_version console=tty1 driver=$driver version=$version" >> $pxe_file
			fi
			stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
			stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
			if [ "$stable_check" == "0" ]
			then
				echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
				echo "yes" > /mnt/58/winpe/$nic1_mac.txt
			else
				echo "Stable version of kickstart will be used. .<br>" >> $status
			fi
		fi

		if [ "$win2k3_x64" == "0" ]
		then
			/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
			# Do this for Win2k3_x64_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
				cat /var/www/html/generic/win2k3_x64.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				os_version=`echo ${os//_DC}`
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "	kernel diskless3-vmlinuz" >> $pxe_file
				echo "	append mem=8G maxcpus=4 initrd=d3 root=/dev/ram0 init=disklessrc NFSROOT=10.10.201.58:/data/diskless3 ramdisk_size=23000 ETHERNET=eth0 SNAPSHOT=$os_version console=tty1 driver=$driver version=$version" >> $pxe_file
			fi
			stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
			stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
			if [ "$stable_check" == "0" ]
			then
				echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
				echo "yes" > /mnt/58/winpe/$nic1_mac.txt
			else
				echo "Stable version of kickstart will be used. .<br>" >> $status
			fi
		fi

		if [ "$win2k8_x86" == "0" ]
		then
			/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
			# Do this for Win2k8_x86_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				cat /var/www/html/generic/win2k8_x86.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				# Begin Driver update section
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
					# First thing to do: setup the winpe .BAT file using our variables
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "@echo on" > /mnt/58/winpe/$nic1_mac.bat
				echo "rem pushd to driver folder and load it into winpe" >> /mnt/58/winpe/$nic1_mac.bat
				echo "pushd \\\\10.10.201.58\\drivers\\x86\\win2k8\\$driver\\$version" >> /mnt/58/winpe/$nic1_mac.bat
				echo "FOR %%F in (*.inf) DO drvload %%F" >> /mnt/58/winpe/$nic1_mac.bat
				echo "popd" >> /mnt/58/winpe/$nic1_mac.bat
				sed "s/sp2_x86/$nic1_mac/g" /var/www/html/generic/win2k8_x86.bat >> /mnt/58/winpe/$nic1_mac.bat

					# Now we just need to update our .XML answer file to point to the right driver
				sed "s/DRIVER_REPLACE/$driver/g" /mnt/nfs/unattend/win2k3/site/sed_x86.xml > /tmp/$nic1_mac.xml
				sed "s/VERSION_REPLACE/$version/g" /tmp/$nic1_mac.xml > /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
				rm -f /tmp/$nic1_mac.xml
			fi
			stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
			stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
			if [ "$stable_check" == "0" ]
			then
				echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
				echo "yes" > /mnt/58/winpe/$nic1_mac.txt
			else
				echo "Stable version of kickstart will be used. .<br>" >> $status
			fi
		fi

		if [ "$win2k8_x64" == "0" ]
		then
			/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
			# Do this for Win2k8_x64_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				cat /var/www/html/generic/win2k8_x64.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				# Begin Driver update section
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Test/pxeboot.0" >> $pxe_file
				fi
					# First thing to do: setup the winpe .BAT file using our variables
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "@echo on" > /mnt/58/winpe/$nic1_mac.bat
				echo "rem pushd to driver folder and load it into winpe" >> /mnt/58/winpe/$nic1_mac.bat
				echo "pushd \\\\10.10.201.58\\drivers\\x64\\win2k8\\$driver\\$version" >> /mnt/58/winpe/$nic1_mac.bat
				echo "FOR %%F in (*.inf) DO drvload %%F" >> /mnt/58/winpe/$nic1_mac.bat
				echo "popd" >> /mnt/58/winpe/$nic1_mac.bat
				sed "s/sp2_x64/$nic1_mac/g" /var/www/html/generic/win2k8_x64.bat >> /mnt/58/winpe/$nic1_mac.bat

					# Now we just need to update our .XML answer file to point to the right driver
				sed "s/DRIVER_REPLACE/$driver/g" /mnt/nfs/unattend/win2k3/site/sed_x64.xml > /tmp/$nic1_mac.xml
				sed "s/VERSION_REPLACE/$version/g" /tmp/$nic1_mac.xml > /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
				rm -f /tmp/$nic1_mac.xml
			fi
			stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
			stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
			if [ "$stable_check" == "0" ]
			then
				echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
				echo "yes" > /mnt/58/winpe/$nic1_mac.txt
			else
				echo "Stable version of kickstart will be used. .<br>" >> $status
			fi
		fi

		if [ "$win2k8_r2" == "0" ]
		then
			/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				echo "Setting up Win2k8_x64_R2 stuff. ."
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				echo "	kernel Test/pxeboot.0" >> $pxe_file
				cat /var/www/html/generic/win2k8_x64_R2.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				echo "Setting up Win2k8_x64_R2 stuff. ."
				echo "	kernel Test/pxeboot.0" >> $pxe_file
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "@echo on" > /mnt/58/winpe/$nic1_mac.bat
				echo "rem pushd to driver folder and load it into winpe" >> /mnt/58/winpe/$nic1_mac.bat
				echo "pushd \\\\10.10.201.58\\drivers\\x64\\win2k8\\$driver\\$version" >> /mnt/58/winpe/$nic1_mac.bat
				echo "FOR %%F in (*.inf) DO drvload %%F" >> /mnt/58/winpe/$nic1_mac.bat
				echo "popd" >> /mnt/58/winpe/$nic1_mac.bat
				sed "s/R2_x64/$nic1_mac/g" /var/www/html/generic/win2k8_x64_R2.bat >> /mnt/58/winpe/$nic1_mac.bat

					# Now we just need to update our .XML answer file to point to the right driver
				sed "s/DRIVER_REPLACE/$driver/g" /mnt/nfs/unattend/win2k3/site/R2_sed.xml > /tmp/$nic1_mac.xml
				sed "s/VERSION_REPLACE/$version/g" /tmp/$nic1_mac.xml > /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
				rm -f /tmp/$nic1_mac.xml
			fi
			stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
			stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
			if [ "$stable_check" == "0" ]
			then
				echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
				echo "yes" > /mnt/58/winpe/$nic1_mac.txt
			else
				echo "Stable version of kickstart will be used. .<br>" >> $status
			fi
		fi

		if [ "$efi_r2" == "0" ]
		then
			echo "Setting up EFI R2. ."
			echo "Setting up EFI R2. .<br>" >> $status
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				cat /var/www/html/generic/win2k8_x64_EFI_R2.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				echo "Setting up Win2k8_x64_R2 stuff. ."
				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
				driver=`echo $driver | tr -d "\n"`
				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
				version=`echo $version | tr -d "\n"`
				echo "Driver update $driver version $version found. ."
				echo "Driver update $driver version $version found. .<br>" >> $status
				echo "@echo on" > /mnt/58/winpe/$nic1_mac.bat
				echo "rem pushd to driver folder and load it into winpe" >> /mnt/58/winpe/$nic1_mac.bat
				echo "pushd \\\\10.10.201.58\\drivers\\x64\\win2k8\\$driver\\$version" >> /mnt/58/winpe/$nic1_mac.bat
				echo "FOR %%F in (*.inf) DO drvload %%F" >> /mnt/58/winpe/$nic1_mac.bat
				echo "popd" >> /mnt/58/winpe/$nic1_mac.bat
				sed "s/efi-r2/$nic1_mac/g" /var/www/html/generic/win2k8_x64_EFI_R2.bat >> /mnt/58/winpe/$nic1_mac.bat

					# Now we just need to update our .XML answer file to point to the right driver
				sed "s/DRIVER_REPLACE/$driver/g" /mnt/nfs/unattend/win2k3/site/efi-sed.xml > /tmp/$nic1_mac.xml
				sed "s/VERSION_REPLACE/$version/g" /tmp/$nic1_mac.xml > /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
				rm -f /tmp/$nic1_mac.xml
			fi
            rm -f /var/www/html/queue/$nic1_mac-*
			echo "Checking to see if there are any current RDmounts, if so we will unmount them. ."
			echo "Checking to see if there are any current RDmounts, if so we will unmount them. .<br>" >> $status
			rd_check=`/var/www/html/rdmount -q | grep $iMM > /dev/null 2>&1 ; echo $?`
			if [ "$rd_check" == "1" ]
			then
				echo "No current RDmounts found, continuing. ."
				echo "No current RDmounts found, continuing. .<br>" >> $status
			fi
			while [ "$rd_check" -lt "1" ]
			do
				token_number=`/var/www/html/rdmount -q | grep $iMM | grep R2_EFI | awk '{print $2}' | tr -d ":"`
				echo "RDmount $token_number found, unmounting. ."
				echo "RDmount $token_number found, unmounting. .<br>" >> $status
				/var/www/html/rdumount $token_number
				rd_check=`/var/www/html/rdmount -q | grep $iMM > /dev/null 2>&1 ; echo $?`
			done

			echo "Checking to make sure DC power is on. RDmount doesn't like the system power off. ."
			echo "Checking to make sure DC power is on. RDmount doesn't like the system power off. .<br>" >> $status
			power=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
			if [ "$power" == "off" ]
			then
				echo "Qtester detected the system power is off. Turning it on and pausing 90 seconds. ."
				echo "Qtester detected the system power is off. Turning it on and pausing 90 seconds. .<br>" >> $status
				ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
				# Now sleep for 1.5 minutes so that the system can boot
				sleep 90s
			fi
			echo "DC power check complete. Moving on. ."
			echo "DC power check complete. Moving on. .<br>" >> $status
			echo "Mounting EFI ISO Image. ."
			echo "Mounting EFI ISO Image. .<br>" >> $status
			rdmount=`sh /var/www/html/scripts/rdmount.sh $iMM USERID PASSW0RD /var/www/html/R2_EFI.iso > /dev/null 2>&1 ; echo $?`
            if [ "$rdmount" -ne "0" ]
            then
                echo "RDMount Failed once, we'll retry one time and then stop after one more failure. ."
                echo "RDMount Failed once, we'll retry one time and then stop after one more failure. .<br>" >> $status
                rdmount=`sh /var/www/html/scripts/rdmount.sh $iMM USERID PASSW0RD /var/www/html/R2_EFI.iso > /dev/null 2>&1 ; echo $?`
            fi
			if [ "$rdmount" == "0" ]
			then
				echo "RDmount successful. Lets move on. ."
				echo "RDmount successful. Lets move on. .<br>" >> $status
				echo "Checking boot order with ASU. ."
				echo "Checking boot order with ASU. .<br>" >> $status
				boot_var=`/var/www/html/asu show --host $iMM | grep -i boot | grep -i order | grep -i -v wol`
				boot_check=`echo $boot_var | tr " " "_" | tr "=" " " | awk '{print $2}'`
				check_var=`echo $boot_check | grep DVD > /dev/null 2>&1 ; echo $?`
				if [ "$check_var" == "0" ]
				then
					echo "Boot order is good, moving on. ."
					echo "Boot order is good, moving on. .<br>" >> $status
				else
					echo "Changing boot order to default. ."
					echo "Changing boot order to default settings. .<br>" >> $status
					/var/www/html/asu set BootOrder.BootOrder "CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network" --host $iMM
					echo "Boot order changed. ."
					echo "Boot order changed. .<br>" >> $status
				fi
				echo "Now rebooting to start the install. ."
				echo "Now rebooting to start the install. .<br>" >> $status
				power=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
				if [ "$power" == "on" ]
				then
					ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
				else
					ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
				fi

				echo "Now we wait for the RAM disk to load. ."
				echo "Now we wait for the RAM disk to load. .<br>" >> $status
				
				echo "Waiting for GPT check to run. ."
				echo "Waiting for GPT check to run. .<br>" >> $status
				gpt_file="/var/www/html/queue/$nic1_mac-gpt.txt"
				while [ ! -e $gpt_file ]
				do
					echo "Waiting for $gpt_file to be created. ."
					#echo "Waiting for $gpt_file to be created. .<br>" >> $status
					sleep 1m
				done
				check_mbr=`cat $gpt_file | grep yes > /dev/null 2>&1 ; echo $?`
				if [ "$check_mbr" == "0" ]
				then
					# If this is yes, than we need to reboot. .
					echo "GPT check shows that we have to reboot to set up the HDD correctly. ."
					echo "GPT check shows that we have to reboot to set up the HDD correctly. .<br>" >> $status
					ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
					sleep 1m
				fi
				echo "GPT check complete, moving on. ."
				echo "GPT check complete, moving on. .<br>" >> $status

				echo "Now waiting for RAM disk to load and start. ."
				echo "Now waiting for RAM disk to load and start. .<br>" >> $status
				efi_file="/var/www/html/queue/$nic1_mac-efi.txt"
				while [ ! -e $efi_file ]
				do
					echo "Waiting for $efi_file to be created. ."
					#echo "Waiting for $efi_file to be created. .<br>" >> $status
					sleep 1m
				done
				echo "RAM disk loaded, unmounting ISO. ."
				echo "RAM disk loaded, unmounting ISO. .<br>" >> $status
				token_num=`/var/www/html/rdmount -q | grep $iMM | grep R2_EFI | awk '{print $2}' | tr -d ":"`
				rdumount=`sh /var/www/html/scripts/rdumount.sh $token_num > /dev/null 2>&1 ; echo $?`
				if [ "$rdumount" == "0" ]
				then
					echo "Unmount complete. Moving on. ."
					echo "Unmount complete. Moving on. .<br>" >> $status
				else
					echo "Unmount failed. Lets try again and just move on. ."
					echo "Unmount failed. Lets try again and just move on. .<br>" >> $status
					token_num=`/var/www/html/rdmount -q | grep $iMM | grep R2_EFI | awk '{print $2}' | tr -d ":"`
					rdumount=`sh /var/www/html/scripts/rdumount.sh $token_num > /dev/null 2>&1 ; echo $?`
				fi
				stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
				stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
				if [ "$stable_check" == "0" ]
				then
					echo "Testing/Beta version of kickstart will be used. .<br>" >> $status
					echo "yes" > /mnt/58/winpe/$nic1_mac.txt
				else
					echo "Stable version of kickstart will be used. .<br>" >> $status
				fi
			else
				echo "RDmount failed. Stopping here. ."
				echo "RDmount failed. Stopping here. .<br>" >> $status
				echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
				echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
				echo "TEST FAILED -- os_install $os $iMM"
				echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
				echo "$now - Failed Install: $os On: $iMM - RDMount failed" >> /var/log/install_os.log
				# Turn off locator LED
				ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
				rm -f /var/www/html/queue/$iMM-locator.txt
				# Cleanup on ailse 7
				rm -f /web/queue/$iMM-info.txt
				rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
				cat $status >> $complete
				mv -f $status $tcomplete
				exit 1
			fi
#			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
#			if [ "$driver_var" == "" ]
#			then
#				echo "Setting up Win2k8_efi_R2 stuff. ."
#				echo "No driver update found, using generic install"
#				echo "No driver update found, using generic install<br>" >> $status
#				echo "	kernel Test/pxeboot.0" >> $pxe_file
#				cat /var/www/html/generic/win2k8_x64_R2.bat > /mnt/58/winpe/$nic1_mac.bat
#			else
#				echo "Setting up Win2k8_x64_R2 stuff. ."
#				echo "	kernel Test/pxeboot.0" >> $pxe_file
#				driver=`echo ${driver_var//|||/ } | awk '{print $1}'`
#				driver=`echo $driver | tr -d "\n"`
#				version=`echo ${driver_var//|||/ } | awk '{print $2}'`
#				version=`echo $version | tr -d "\n"`
#				echo "Driver update $driver version $version found. ."
#				echo "Driver update $driver version $version found. .<br>" >> $status
#				echo "@echo on" > /mnt/58/winpe/$nic1_mac.bat
#				echo "rem pushd to driver folder and load it into winpe" >> /mnt/58/winpe/$nic1_mac.bat
#				echo "pushd \\\\10.10.201.58\\drivers\\x64\\win2k8\\$driver\\$version" >> /mnt/58/winpe/$nic1_mac.bat
#				echo "FOR %%F in (*.inf) DO drvload %%F" >> /mnt/58/winpe/$nic1_mac.bat
#				echo "popd" >> /mnt/58/winpe/$nic1_mac.bat
#				sed "s/R2_x64/$nic1_mac/g" /var/www/html/generic/win2k8_x64_R2.bat >> /mnt/58/winpe/$nic1_mac.bat
#
#					# Now we just need to update our .XML answer file to point to the right driver
#				sed "s/DRIVER_REPLACE/$driver/g" /mnt/nfs/unattend/win2k3/site/R2_sed.xml > /tmp/$nic1_mac.xml
#				sed "s/VERSION_REPLACE/$version/g" /tmp/$nic1_mac.xml > /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
#				rm -f /tmp/$nic1_mac.xml
#			fi
		fi
		
		echo "Windows specific stuff completed. ."
		echo "Windows specific stuff completed. .<br>" >> $status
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
			rhel6_var=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
			if [ "$rhel6_var" == "0" ]
			then
			distro="rhel6"
			fi
			sles_var=`echo $os | grep sles > /dev/null 2>&1 ; echo $?`
			sles9_var=`echo $os | grep sles9 > /dev/null 2>&1 ; echo $?`
			if [ "$sles9_var" == "0" ]
			then
			distro="sles9-sp3"
			fi
			sles10_var=`echo $os | grep sles10-sp2 > /dev/null 2>&1 ; echo $?`
			if [ "$sles10_var" == "0" ]
			then
			distro="sles10-sp2"
			fi
			sles103_var=`echo $os | grep sles10-sp3 > /dev/null 2>&1 ; echo $?`
			if [ "$sles103_var" == "0" ]
			then
			distro="sles10-sp3"
			fi
			sles11_var=`echo $os | grep sles11 > /dev/null 2>&1 ; echo $?`
			if [ "$sles11_var" == "0" ]
			then
			distro="sles11"
			fi
			sles111_var=`echo $os | grep sles11-sp1 > /dev/null 2>&1 ; echo $?`
			if [ "$sles111_var" == "0" ]
			then
			distro="sles11-sp1"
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
			vmware4u1_var=`echo $os | grep "vmware-4.1u1" > /dev/null 2>&1 ; echo $?`
			if [ "$vmware4u1_var" == "0" ]
			then
			distro="vmware-4.1u1"
			fi

			# Check for GUI or CLI from the queue
			login_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i login: | awk '{print $2}'`
			if [ "$login_var" == "" ]
			then
				login_update="false"
				echo "No root login update needed"
				echo "No root login update needed<br>" >> $status
			fi
			if [ "$login_var" == "cli" ]
			then
				login_update="false"
				echo "CLI Root login selected"
				echo "CLI Root login selected<br>" >> $status
			fi
			if [ "$login_var" == "gui" ]
			then
				login_update="true"
				echo "GUI Root login selected"
				echo "GUI Root login selected<br>" >> $status
			fi


			# Check for SOL settings
			sol_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i sol: | awk '{print $2}'`
			if [ "$sol_var" == "" ]
			then
				console="console=tty1"
				echo "No SOL updates detected. ."
				echo "No SOL updates detected. .<br>" >> $status
			else
				# Deturmine what SOL settings to use and set variable accordingly
				com119=`echo $sol_var | grep com1_19 > /dev/null 2>&1 ; echo $?`
				com219=`echo $sol_var | grep com2_19 > /dev/null 2>&1 ; echo $?`
				com115=`echo $sol_var | grep com1_115 > /dev/null 2>&1 ; echo $?`
				com215=`echo $sol_var | grep com2_115 > /dev/null 2>&1 ; echo $?`
				if [ "$com119" == "0" ]
				then
					console="console=tty1 console=ttyS0,19200n8 text nofb vga=normal"
					echo "Detected SOL install on COM1 19200"
					echo "Detected SOL install on COM1 19200<br>" >> $status
				fi
				if [ "$com219" == "0" ]
				then
					console="console=tty1 console=ttyS1,19200n8 text nofb vga=normal"
					echo "Detected SOL install on COM2 19200"
					echo "Detected SOL install on COM2 19200<br>" >> $status
				fi
				if [ "$com115" == "0" ]
				then
					console="console=tty1 console=ttyS0,115200n8 text nofb vga=normal"
					echo "Detected SOL install on COM1 115200"
					echo "Detected SOL install on COM1 115200<br>" >> $status
				fi
				if [ "$com215" == "0" ]
				then
					console="console=tty1 console=ttyS1,115200n8 text nofb vga=normal"
					echo "Detected SOL install on COM2 115200"
					echo "Detected SOL install on COM2 115200<br>" >> $status
				fi

			fi

			# RHEL / VMWare stuff
			if [ "$rhel_var" == "0" ] || [ "$vmware_var" == "0" ]
			then	#Start RHEL/VMware Stuff


				#### Start EFI section
				rhel_eficheck=`echo $os | grep rhel6 | grep EFI > /dev/null 2>&1 ; echo $?`
				if [ "$rhel_eficheck" == "0" ]
				then
					echo "Starting RHEL EFI Install. ."
					echo "Starting RHEL EFI Install. .<br>" >> $status

					# We have to set the boot order to defaults for things to work properly
					echo "Resetting boot order"
					echo "Resetting boot order<br>" >> $status
					/var/www/html/asu batch /var/www/html/pxe_efi.bat --host $iMM

					# Turn off the system
					efi_power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
					while [ "$efi_power" == "on" ]
					do
						echo "Turning system off to be sure DHCP update works. ."
						echo "Turning system off to be sure DHCP update works. .<br>" >> $status
						ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power off
						sleep 1m
						efi_power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
					done
					echo "System is off, now adding $host_name to DHCP. ."
					echo "System is off, now adding $host_name to DHCP. .<br>" >> $status
					## Add system to DHCP web page
					echo "Checking for MAC address in MySQL databse. ."
					echo "Checking for MAC address in MySQL databse. .<br>" >> $status
					# Check the info DB for data
					db_check=`mysql -E automated -e "SELECT COUNT(*) FROM info WHERE ip = '$iMM' LIMIT 1" | tail -n 1 | awk '{print $2}'`
					if [ "$db_check" == "0" ]
					then
						echo "No DB Results found, exitting." >> $status
						echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
						echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
						echo "TEST FAILED -- os_install $os $iMM"
						echo "TEST FAILED -- os_install $os $iMM" >> $status
						echo "$now - Failed Install: $os On: $iMM System not found in DB" >> /var/log/install_os.log
						exit 3
					else
						echo "DB Results found, continuing. ."
						echo "DB Results found, continuing. .<br>" >> $status
						# Get the MAC Address
						nic1=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | grep nic1: | awk '{print $2}'`
						nic1=`echo $nic1 | tr -d "\n"`
						nic1=`echo $nic1 | tr -d "\r"`
						nic1_mac=`echo ${nic1//:/-}`
						nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
						pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
						echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file<br>" >> $status
						echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file"
					fi
					

					##### Check to see if we need to be added or not
					dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bootx64 > /dev/null 2>&1 ; echo $?`
					if [ "$dhcp_check" -ne "0" ]
					then
						# Lock file section. It appears that loading this from 2 hosts at the same
						# time causes the dhcpd.conf file to become corrupted, so we need to create
						# a lock file that ensures only 1 host can access this page at a time...
						lock="/tmp/lock"
						# Check for lock file
						echo "Checking for lock file"
						echo "Checking for lock file" >> $status
						if [ -f $lock ]
						then
							echo "Lock file exists. Wait until it's gone to proceed. ."
							echo "Lock file exists. Wait until it's gone to proceed. ." >> $status
							while [ -f $lock ]
							do
								echo "Waiting for lockfile to be removed. ."
								echo "Waiting for lockfile to be removed. ." >> $status
								sleep 1m
							done
							echo "Now creating lock file" >> $status
							echo "Now creating lock file"
							echo "locked" > /tmp/lock
						else
							echo "No lock file found. Creating it. ."
							echo "No lock file found. Creating it. ." >> $status
							echo "locked" > /tmp/lock
						fi

						echo "Adding $host_name to DHCP RHEL6 Install. .<br>" >> $status
						echo "Loading: http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit<br>" >> $status
						echo "Loading: http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit"
						# Check result to ensure success
						links -dump "http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
						echo "############"
						echo "<pre>" >> $status
						cat /tmp/$nic1_var.txt >> $status
						echo "</pre>" >> $status
						link_error=`cat /tmp/$nic1_var.txt`
						echo "############"
						link_check=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
						link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
					#	link_check="0"
						if [ "$link_check" == "0" ]
						then
							echo "DHCP Web update complete"
							echo "DHCP Web update complete<br>" >> $status
							echo "Removing lock file.."
							echo "Removing lock file..<br>" >> $status
							rm -f /tmp/lock
						elif [ "$link_check2" == "0" ]
						then
							echo "Host name is pingable, we'll wait 2 mins and try again. ."
							echo "Host name is pingable, we'll wait 2 mins and try again. .<br>" >> $status
							sleep 2m
							links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
							link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
							while [ "$link_check2" == "0" ]
							do
								echo "Host name is pingable still, we'll wait 2 more mins and try again. ."
								echo "Host name is pingable still, we'll wait 2 more mins and try again. .<br>" >> $status
								sleep 2m
								links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
								link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
							done
						else
							echo "DHCP Update failed with error: $link_error"
							echo "DHCP Update failed with error: $link_error<br>" >> $status
							echo "We'll try again one more time only"
							echo "We'll try again one more time only<br>" >> $status
							link_var=`links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22rh6/bootx64.efi%22;&folder=&malta=on&add=submit" | tee -a $status`
							link_check=`echo $link_var | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
							if [ "$link_check" == "0" ]
							then
								echo "DHCP Update complete.."
								echo "DHCP Update complete..<br>" >> $status
								echo "Removing lock file.."
								echo "Removing lock file..<br>" >> $status
								rm -f /tmp/lock
							else
								echo "DHCP Update failed for the last time."
								echo "Removing lock file.."
								echo "Removing lock file..<br>" >> $status
								rm -f /tmp/lock
								echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
								echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
								echo "TEST FAILED -- os_install $os $iMM"
								echo "TEST FAILED -- os_install $os $iMM" >> $status
								echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
								exit 2
							fi
						fi
						if [ -f $lock ]
						then
							rm -f $lock
						fi
					fi

					# Update kickstart if GUI login was selected
					if [ "$login_update" == "true" ]
					then
						cat /var/www/html/Xsetup.sh >> /mnt/nfs/$os/01-$nic1_var.cfg
					fi


					## Now our machine is setup to boot RH6 EFI install, I think we're done here...

				else

				#### End EFI Part, Start non-EFI
					/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
					echo "Setting up PXE config file. ."
					echo "Setting up PXE config file. .<br>" >> $status
					if [ "$xencheck" == "0" ]
					then
						os2=`echo $os`
						os=`echo ${os//-xen/}`
					fi
					if [ "$rhel4_var" == "0" ] || [ "$rhel3_var" == "0" ]
					then
						echo "	append ks=nfs:10.10.201.58:/data/$os/01-$nic1_var.cfg initrd=$os-initrd.img devfs=nomount ramdisk_size=9216 ksdevice=eth0 $console" >> $pxe_file
					else
						if [ "$distro" == "vmware-4" ]
						then
							mkg_check=`echo $host_name | grep MKG > /dev/null 2>&1 ; echo $?`
							if [ "$mkg_check" == "0" ]
							then
								echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 ksdevice=vmnic0 ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg debugLogToSerial=1 vmkConsole=false mem=512M quiet allowInterleavedNUMAnodes=TRUE IPAPPEND 1" >> $pxe_file
								echo "MKG Detected, adjusting boot options. .<br>" >> $status
							else
								echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 ksdevice=vmnic0 ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg debugLogToSerial=1 vmkConsole=false mem=512M quiet IPAPPEND 1" >> $pxe_file
							fi
							echo "  IPAPPEND 2" >> $pxe_file
						elif [ "$distro" == "vmware-4.1u1" ]
						then
							mkg_check=`echo $host_name | grep MKG > /dev/null 2>&1 ; echo $?`
							if [ "$mkg_check" == "0" ]
							then
								echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 ksdevice=vmnic0 ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg debugLogToSerial=1 vmkConsole=false mem=512M quiet allowInterleavedNUMAnodes=TRUE IPAPPEND 1" >> $pxe_file
								echo "MKG Detected, adjusting boot options. .<br>" >> $status
							else
								echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 ksdevice=vmnic0 ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg debugLogToSerial=1 vmkConsole=false mem=512M quiet IPAPPEND 1" >> $pxe_file
							fi
							echo "  IPAPPEND 2" >> $pxe_file
						else
							echo "	append noipv6 noreboot=1 ks=nfs:10.10.201.58:/data/$os/01-$nic1_var.cfg initrd=$os-initrd.img devfs=nomount ramdisk_size=9216 ksdevice=eth0 $console" >> $pxe_file
						fi
					fi
					echo "Setting up $os config file. ."
					if [ "$xencheck" == "0" ]
					then
						rhel5u5_check=`echo $os | grep rhel5-u > /dev/null 2>&1 ; echo $?`
						if [ "$rhel5u5_check" == "0" ]
						then
							sed "s|/data/nfs|/data/$os|g" /web/generic/$distro-ks-nfs.cfg > /mnt/nfs/$os/01-$nic1_var.cfg
							sed "s/#xen/@xen/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/01-$nic1_var.cfg
							mv -f /tmp/01-$nic1_var.cfg /mnt/nfs/$os/01-$nic1_var.cfg
						else
							sed "s|/data/nfs|/data/$os|g" /web/generic/$distro-xen-ks-nfs.cfg > /mnt/nfs/$os/01-$nic1_var.cfg
						fi
					else
						sed "s|/data/nfs|/data/$os|g" /web/generic/$distro-ks-nfs.cfg > /mnt/nfs/$os/01-$nic1_var.cfg
					fi
					vmware41check=`echo $os | grep vmware-4.1 > /dev/null 2>&1 ; echo $?`
					if [ "$vmware41check" == "0" ]
					then
						sed "s/4.0u1/4.1/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/01-$nic1_var.cfg
						mv -f /tmp/01-$nic1_var.cfg /mnt/nfs/$os/01-$nic1_var.cfg
						mkg_check=`echo $host_name | grep MKG > /dev/null 2>&1 ; echo $?`
						if [ "$mkg_check" == "0" ]
						then
						#	echo "grub_var=\`cat /boot/grub/grub.conf | grep kernel | head -n 1\`" >> /mnt/nfs/$os/01-$nic1_var.cfg
							echo "sed \"s|\`cat /boot/grub/grub.conf | grep kernel | head -n 1\`|\`cat /boot/grub/grub.conf | grep kernel | head -n 1\` allowInterleavedNUMAnodes=TRUE|g\" /boot/grub/grub.conf > /tmp/grub.conf" >> /mnt/nfs/$os/01-$nic1_var.cfg
							echo "cat /tmp/grub.conf > /boot/grub/grub.conf" >> /mnt/nfs/$os/01-$nic1_var.cfg
						fi
					fi
					if [ "$bit_var" == "0" ]
					then
						echo "wget --directory-prefix=/tmp http://10.10.1.1/data/windows/linux/asu" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "cd /tmp" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "chmod a+x /tmp/asu" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "/tmp/asu set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "Going to run /tmp/asu set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip<br>" >> $status
					elif [ "$vmware_var" == "0" ]
					then
						echo "mkdir /tmp/mount" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "mount -r 10.10.201.58:/data /tmp/mount" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "cp /tmp/mount/windows/linux/asu /tmp" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "chmod a+x /tmp/asu" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "/tmp/asu set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "Going to run /tmp/asu set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip<br>" >> $status
					else
						echo "wget --directory-prefix=/tmp http://10.10.1.1/data/windows/linux/asu64" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "cd /tmp" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "chmod a+x /tmp/asu64" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "/tmp/asu64 set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "Going to run /tmp/asu64 set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\" --host $ip<br>" >> $status
					fi
					sed "s/replace_me/$ip/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/$ip.cfg
					mv /tmp/$ip.cfg /mnt/nfs/$os/01-$nic1_var.cfg
					if [ "$xencheck" == "0" ]
					then
						sed "s/python_change_me/$os2/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/$ip.cfg
					else
						sed "s/python_change_me/$os/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/$ip.cfg
					fi
					mv /tmp/$ip.cfg /mnt/nfs/$os/01-$nic1_var.cfg

					# Update kickstart if GUI login was selected
					if [ "$login_update" == "true" ]
					then
						cat /var/www/html/Xsetup.sh >> /mnt/nfs/$os/01-$nic1_var.cfg
					fi

					# Check to see which version of kickstart we will use
					if [ "$xencheck" == "0" ]
					then
						stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os2' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
					else
						stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
					fi

					stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
					if [ "$stable_check" == "0" ]
					then
						echo "Testing/Beta kickstart selected. .<br>" >> $status
						sed "s/kickstart_script\.py/kickstart_testing\.py/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/$ip.cfg
						mv /tmp/$ip.cfg /mnt/nfs/$os/01-$nic1_var.cfg
						echo "mv /root/kickstart_testing.py /root/kickstart_script.py" >> /mnt/nfs/$os/01-$nic1_var.cfg
						echo "mv /opt/python/lib/python2.6/site-packages/kickstart_testing.py /opt/python/lib/python2.6/site-packages/kickstart_script.py" >> /mnt/nfs/$os/01-$nic1_var.cfg
					else
						echo "Stable kickstart selected. .<br>" >> $status
					fi

				fi #### End non-EFI section
			fi	#End RHEL/VMWare Stuff

			# SLES Stuff

			if [ "$sles_var" == "0" ]
			then
				if [ "$xencheck" == "0" ]
				then
					os2=`echo $os`
					os=`echo ${os//-xen/}`
				fi

				#########  Start EFI Install Section



				sles_eficheck=`echo $os | grep sles | grep EFI > /dev/null 2>&1 ; echo $?`
				if [ "$sles_eficheck" == "0" ]
				then
					echo "Starting SLES EFI Install. ."
					echo "Starting SLES EFI Install. .<br>" >> $status

					# We have to set the boot order to defaults for things to work properly
					echo "Resetting boot order"
					echo "Resetting boot order<br>" >> $status
					/var/www/html/asu batch /var/www/html/pxe_efi.bat --host $iMM

					# Turn off the system
					efi_power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
					while [ "$efi_power" == "on" ]
					do
						echo "Turning system off to be sure DHCP update works. ."
						echo "Turning system off to be sure DHCP update works. .<br>" >> $status
						ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power off
						sleep 1m
						efi_power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
					done
					echo "System is off, now adding $host_name to DHCP. ."
					echo "System is off, now adding $host_name to DHCP. .<br>" >> $status
					## Add system to DHCP web page
					echo "Checking for MAC address in MySQL databse. ."
					echo "Checking for MAC address in MySQL databse. .<br>" >> $status
					# Check the info DB for data
					db_check=`mysql -E automated -e "SELECT COUNT(*) FROM info WHERE ip = '$iMM' LIMIT 1" | tail -n 1 | awk '{print $2}'`
					if [ "$db_check" == "0" ]
					then
						echo "No DB Results found, exitting." >> $status
						echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
						echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
						echo "TEST FAILED -- os_install $os $iMM"
						echo "TEST FAILED -- os_install $os $iMM" >> $status
						echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
						exit 3
					else
						echo "DB Results found, continuing. ."
						echo "DB Results found, continuing. .<br>" >> $status
						# Get the MAC Address
						nic1=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | grep nic1: | awk '{print $2}'`
						nic1=`echo $nic1 | tr -d "\n"`
						nic1=`echo $nic1 | tr -d "\r"`
						nic1_mac=`echo ${nic1//:/-}`
						nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
						pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
						echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file<br>" >> $status
						echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file"
					fi
					

					##### Check to see if we need to be added or not
					dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bootx64 > /dev/null 2>&1 ; echo $?`
					if [ "$dhcp_check" -ne "0" ]
					then
						# Lock file section. It appears that loading this from 2 hosts at the same
						# time causes the dhcpd.conf file to become corrupted, so we need to create
						# a lock file that ensures only 1 host can access this page at a time...
						lock="/tmp/lock"
						# Check for lock file
						echo "Checking for lock file"
						echo "Checking for lock file" >> $status
						if [ -f $lock ]
						then
							echo "Lock file exists. Wait until it's gone to proceed. ."
							echo "Lock file exists. Wait until it's gone to proceed. ." >> $status
							while [ -f $lock ]
							do
								echo "Waiting for lockfile to be removed. ."
								echo "Waiting for lockfile to be removed. ." >> $status
								sleep 1m
							done
							echo "Now creating lock file" >> $status
							echo "Now creating lock file"
							echo "locked" > /tmp/lock
						else
							echo "No lock file found. Creating it. ."
							echo "No lock file found. Creating it. ." >> $status
							echo "locked" > /tmp/lock
						fi

						echo "Adding $host_name to DHCP SLES11 Install. .<br>" >> $status
						echo "Loading: http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit<br>" >> $status
						echo "Loading: http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit"
						# Check result to ensure success
						links -dump "http://10.10.1.1/dns/update.php?host=$host_name&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
						echo "############"
						echo "<pre>" >> $status
						cat /tmp/$nic1_var.txt >> $status
						echo "</pre>" >> $status
						link_error=`cat /tmp/$nic1_var.txt`
						echo "############"
						link_check=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
						link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
					#	link_check="0"
						if [ "$link_check" == "0" ]
						then
							echo "DHCP Web update complete"
							echo "DHCP Web update complete<br>" >> $status
							echo "Removing lock file.."
							echo "Removing lock file..<br>" >> $status
							rm -f /tmp/lock
						elif [ "$link_check2" == "0" ]
						then
							echo "Host name is pingable, we'll wait 2 mins and try again. ."
							echo "Host name is pingable, we'll wait 2 mins and try again. .<br>" >> $status
							sleep 2m
							links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
							link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
							while [ "$link_check2" == "0" ]
							do
								echo "Host name is pingable still, we'll wait 2 more mins and try again. ."
								echo "Host name is pingable still, we'll wait 2 more mins and try again. .<br>" >> $status
								sleep 2m
								links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
								link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
							done
						else
							echo "DHCP Update failed with error: $link_error"
							echo "DHCP Update failed with error: $link_error<br>" >> $status
							echo "We'll try again one more time only"
							echo "We'll try again one more time only<br>" >> $status
							link_var=`links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22sles11/bootx64.efi%22;&folder=&malta=on&add=submit" | tee -a $status`
							link_check=`echo $link_var | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
							if [ "$link_check" == "0" ]
							then
								echo "DHCP Update complete.."
								echo "DHCP Update complete..<br>" >> $status
								echo "Removing lock file.."
								echo "Removing lock file..<br>" >> $status
								rm -f /tmp/lock
							else
								echo "DHCP Update failed for the last time."
								echo "Removing lock file.."
								echo "Removing lock file..<br>" >> $status
								rm -f /tmp/lock
								echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
								echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
								echo "TEST FAILED -- os_install $os $iMM"
								echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
								echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
								exit 2
							fi
						fi
						if [ -f $lock ]
						then
							rm -f $lock
						fi
					fi

					# Update kickstart if GUI login was selected
					if [ "$login_update" == "true" ]
					then
						cat /var/www/html/Xsetup.sh >> /mnt/nfs/$os/01-$nic1_var.cfg
					fi


					## Now our machine is setup to boot RH6 EFI install, I think we're done here...




				else

				######### End EFI Section
					/var/www/html/asu batch /var/www/html/pxe_asu.bat --host $iMM
					echo "Setting up PXE config file. ."
					echo "Setting up PXE config file. .<br>" >> $status
					echo "	append apic $console load_ramdisk=1 initrd=$os-initrd.img autoyast=nfs://10.10.201.58/data/$os/01-$nic1_var.xml install=nfs://10.10.201.58/data/$os/ instmode=nfs brokenmodules=be2net" >> $pxe_file
					echo "Setting up $os config file. ."
					if [ "$xencheck" == "0" ]
					then
						sed "s/ipaddr/$ip/g" /web/generic/$distro-autoyast-xen.xml > /mnt/nfs/$os/01-$nic1_var.xml
					else
						sed "s/ipaddr/$ip/g" /web/generic/$distro-autoyast.xml > /mnt/nfs/$os/01-$nic1_var.xml
					fi
					sed "s/replace_me/$ip/g" /mnt/nfs/$os/01-$nic1_var.xml > /tmp/$ip.xml
					mv /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml
					if [ "$xencheck" == "0" ]
					then
						sed "s/python_change_me/$os2/g" /mnt/nfs/$os/01-$nic1_var.xml > /tmp/$ip.xml
					else
						sed "s/python_change_me/$os/g" /mnt/nfs/$os/01-$nic1_var.xml > /tmp/$ip.xml
					fi
					mv -f /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml

					# Update kickstart if GUI login was selected
					if [ "$login_update" == "true" ]
					then
						perl /var/www/html/sles_replace.pl /mnt/nfs/$os/01-$nic1_var.xml /var/www/html/Xsetup-sles.sh /tmp/01-$nic1_var.xml
						mv -f /tmp/01-$nic1_var.xml /mnt/nfs/$os/01-$nic1_var.xml
					fi

					# Check to see which version of kickstart we will use
					if [ "$xencheck" == "0" ]
					then
						stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os2' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
					else
						stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
					fi

					stable_check=`echo $stable_var | grep no > /dev/null 2>&1 ; echo $?`
					if [ "$stable_check" == "0" ]
					then
						echo "Testing/Beta kickstart selected. .<br>" >> $status
						sed "s/kickstart_script\.py/kickstart_testing\.py/g" /mnt/nfs/$os/01-$nic1_var.xml > /tmp/$ip.xml
						mv /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml
						perl /var/www/html/sles_replace.pl /mnt/nfs/$os/01-$nic1_var.xml /var/www/html/kickstart_replace.txt /tmp/$ip.xml
						mv -f /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml
					else
						echo "Stable kickstart selected. .<br>" >> $status
					fi
				fi
			fi	#End SLES Stuff
                echo "linux specific stuff completed. ."
                echo "linux specific stuff completed. .<br>" >> $status
	fi	# End linux specific stuff

# This is the last section that is generic for both linux and windows

	# Now we need to setup the boot order on the host using ASU
	# echo "Setting up boot order through ASU. ."
	# echo "Setting up boot order through ASU. .<br>" >> $status
	# /web/asu set BootOrder.BootOrder "PXE Network=CD/DVD Rom=Floppy Disk" --host $ip

	if [ "$efi_r2" == "0" ]
	then
		echo "Skipping this section for EFI install. ."
	else
		echo "Setting up boot order through IPMI. ."
	        echo "Setting up boot order through IPMI. .<br>" >> $status
	        ipmitool -I lan -H $ip -C 3 -U USERID -P PASSW0RD chassis bootdev pxe

		# Last we check the power state and reset/power on accordingly
		power=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power" == "on" ]
		then
			ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
		else
			ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
		fi
	fi
	# This section is for non-uEFI Windows installs to check for a GPT partition
#	if [ "$win2k8_x86" == "0" ] || [ "$win2k8_x64" == "0" ] || [ "$win2k8_r2" == "0" ]
	if [ "$win2k8_r2" == "0" ] || [ "$win2k8_x64" == "0" ]
	then
		echo "Waiting for GPT check to run. ."
		echo "Waiting for GPT check to run. .<br>" >> $status
		gpt_file="/var/www/html/queue/$nic1_mac-gpt.txt"
		while [ ! -e $gpt_file ]
		do
			echo "Waiting for $gpt_file to be created. ."
			echo "Waiting for $gpt_file to be created. .<br>" >> $status
			sleep 1m
		done
		check_mbr=`cat $gpt_file | grep yes > /dev/null 2>&1 ; echo $?`
		if [ "$check_mbr" == "0" ]
		then
			# If this is yes, than we need to reboot. .
			echo "GPT check shows that we have to reboot to set up the HDD correctly. ."
			echo "GPT check shows that we have to reboot to set up the HDD correctly. .<br>" >> $status
			ipmitool -I lan -H $ip -C 3 -U USERID -P PASSW0RD chassis bootdev pxe
			ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
			sleep 1m
		fi
		echo "GPT check complete, moving on. ."
		echo "GPT check complete, moving on. .<br>" >> $status
	fi



fi	# End main OS Install portion
echo "$type OS Install now starting. ."
echo "$type OS Install now starting. .<br>" >> $status
if [ "$type" == "windows" ]
then
	sleep_var="2m"
	wait_var="2m"
else
	sleep_var="2m"
	wait_var="2m"
fi
echo "Script will sleep $sleep_var for OS install. ."
echo "Script will sleep $sleep_var for OS install. .<br>" >> $status
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM"
echo "TEST RUNNING started `date '+%m/%d/%Y_%H:%M:%S'` os_install $os $iMM<br>" >> $status
# Turn on locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
echo "on" > /var/www/html/queue/$iMM-locator.txt

sleep $sleep_var
echo "Waiting for Desktop. ."
echo "Waiting for Desktop. .<br>" >> $status
echo "TEST RUNNING os_install $os $iMM"
echo "TEST RUNNING os_install $os $iMM<br>" >> $status

# Start section that monitors the queue folder for OS completion/IP address retrieval
sleep_time=`echo ${sleep_var//m/}`
wait_time=`echo ${wait_var//m/}`
while [ ! -e /var/www/html/queue/$nic1_mac.txt ]
do
	reset_time="4m"
	total_time=`expr $sleep_time + $wait_time`
	wait_time=`expr $wait_time + 2`
	if [ "$total_time" == "60" ] && [ "$ac_cycle" == "yes" ]
	then	# Check for OS install fail
		# This means the OS install has failed miserably so we'll call it a FAILED test
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
		echo "$now - Failed Install: $os On: $iMM Install timed out" >> /var/log/install_os.log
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
	if [ "$total_time" == "60" ]
	then
		# This means the OS install has hung up and needs A/C cycling to (hopefully) finish
		echo "OS Install has hung up..  "
		echo "OS Install has hung up..  <br>" >> $status
		# Lets check the power state to make sure DC power is on
		power_check=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power_check" == "on" ]
		then
		echo "Power is on, so we will send A/C cycle command to try and revive it. ."
		echo "Power is on, so we will send A/C cycle command to try and revive it. .<br>" >> $status
		snmpset -v1 -c private $apc_ip .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$apc_port i 6
		echo "A/C cycle sent, now we re-start timer. ."
		sleep_time="30"
		wait_time="2"
		ac_cycle="yes"
		else
		echo "Seems the Power button has been pressed and DC is off. Issuing Power on command. ."
		echo "Seems the Power button has been pressed and DC is off. Issuing Power on command. .<br>" >> $status
		ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
		# Turn on locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
		echo "on" > /var/www/html/queue/$iMM-locator.txt
		fi
		sleep $reset_time
	fi
	echo "OS not ready yet, waited $total_time, waiting longer for /var/www/html/queue/$nic1_mac.txt to appear. ."
	#echo "OS not ready yet, waited $total_time so far, waiting longer for /var/www/html/queue/$nic1_mac.txt to appear. .<br>" >> $status
	echo "TEST RUNNING -- os_install $os $iMM"
	# Turn on locator LED
	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
	echo "on" > /var/www/html/queue/$iMM-locator.txt
	sleep $wait_var
done
# Old command -- ssh_add_ip=`cat /var/www/html/queue/$nic1_mac.txt | awk '{print $14}'`
echo "Getting MAC $nic1_mac IP info. ."
echo "Getting MAC $nic1_mac IP info. .<br>" >> $status
ipaddr=`cat /var/www/html/queue/$nic1_mac.txt | head -n 1`
ipaddr=`echo ${ipaddr// /}`
ipaddr=`echo ${ipaddr//../}`
ipaddr=`echo ${ipaddr//IPAddress:/}`
ipaddr=`echo ${ipaddr//IPv4Address:/}`
ipaddr=`echo ${ipaddr//.:/}`
ipaddr=`echo ${ipaddr//IPAddress/}`
ipaddr=`echo -n ${ipaddr//IPv4Address/}`
ipaddr=`echo $ipaddr | tr -d "\n"`
ipaddr=`echo $ipaddr | tr -d "\r"`
ipaddr=`echo $ipaddr | tr -d "\t"`
ipaddr=`echo $ipaddr | tr -d "\v"`

######################## Start Distro Check Section
########################
# This section checks the target's OS version to make sure we are running things properly


echo "Checking OS version on $ipaddr. ."
echo "Checking OS version on $ipaddr. .<br>" >> $status

ver_check=`sh /var/www/html/scripts/check_os.sh $os $ipaddr | tee -a $status | grep passed > /dev/null 2>&1 ; echo $?`
if [ "$ver_check" == "1" ]
then
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
	# Turn off locator LED
	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
	rm -f /var/www/html/queue/$iMM-locator.txt
	# Cleanup on ailse 7
	rm -f /web/queue/$iMM-info.txt
	rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
	rm -f /mnt/58/winpe/$nic1_mac.bat
	rm -f /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
	cat $status >> $complete
	mv -f $status $tcomplete
	exit 1
fi

########################
######################## End Distro Check Section

############  If a GUI linux install was chosen, we need to check that X Was setup correctly
if [ "$type" == "linux" ]
then
    if [ "$login_update" == "true" ]
    then
        ssh-keygen -R $ipaddr
        xcheck=`/var/www/html/xcheck.exp $ipaddr | grep "No such file" > /dev/null 2>&1 ; echo $?`
        ssh-keygen -R $ipaddr
        xcheck2=`/var/www/html/xcheck2.exp $ipaddr | grep " sh /root/x.sh" > /dev/null 2>&1 ; echo $?`
        if [ "$xcheck" == "0" ] || [ "$xcheck2" == "1" ]
        then
            # fail test, X is not detected
            echo "GUI Login was set, but X was not setup properly. Failing test."
            echo "GUI Login was set, but X was not setup properly. Failing test.<br>" >> $status
	        echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
	        echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
	        # Turn off locator LED
	        ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
	        rm -f /var/www/html/queue/$iMM-locator.txt
	        # Cleanup on ailse 7
	        rm -f /web/queue/$iMM-info.txt
	        rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
	        rm -f /mnt/58/winpe/$nic1_mac.bat
	        rm -f /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
	        cat $status >> $complete
	        mv -f $status $tcomplete
	        exit 1
        fi
    fi
fi
############  End GUI check

### Remove RHEL6/SLES11 EFI DHCP's
if [ "$rhel_eficheck" == "0" ] || [ "$sles_eficheck" == "0" ]
then
	echo "Removing $host_name from DHCP. ." >> $status
	# Check again for lock file
	lock="/tmp/lock"
	echo "Checking for lock file"
	echo "Checking for lock file" >> $status
	if [ -f $lock ]
	then
		echo "Lock file exists. Wait until it's gone to proceed. ."
		echo "Lock file exists. Wait until it's gone to proceed. ." >> $status
		while [ -f $lock ]
		do
			echo "Waiting for lockfile to be removed. ."
			echo "Waiting for lockfile to be removed. ." >> $status
			sleep 1m
		done
		echo "Now creating lock file" >> $status
		echo "Now creating lock file"
		echo "locked" > /tmp/lock
	else
		echo "No lock file found. Creating it. ."
		echo "No lock file found. Creating it. ." >> $status
		echo "locked" > /tmp/lock
	fi
	links -dump "http://10.10.1.1/dns/update.php?host=$host_name&malta= &remove=on" >> $status
	rm -f /tmp/lock
	if [ -f $lock ]
	then
		rm -f $lock
	fi

fi



# ssh22=`nmap -p 22 $ipaddr | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
# while [ $ssh22 -ne 0 ]
# do
# echo "SSH not ready yet on $ipaddr, waiting longer. ."
# echo "SSH not ready yet, waiting longer. .<br>" >> $status
# sleep $wait_var
# ssh22=`nmap -p 22 $ipaddr | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
# done

######################    This section is being removed since DHCP sucks    ##################
#if [ "$vmware_var" == "0" ]
#then	# This is for slack VMWare, check to see when OS is complete
#	while [ ! -e /var/www/html/queue/$ip.txt ]
#	do
#		echo "Desktop not ready yet, waiting longer. ."
#		echo "Desktop not ready yet, waiting longer. .<br>" >> $status
#		sleep $wait_var
#	done
#		ssh_add_ip=`cat /var/www/html/queue/$ip.txt | awk '{print $3}'`
#		ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#		while [ $ssh22 -ne 0 ]
#		do
#		echo "Desktop not ready yet, waiting longer. ."
#		echo "Desktop not ready yet, waiting longer. .<br>" >> $status
#		sleep $wait_var
#		ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#		done
#else	# If we're not VMWare, go to  our normal OS check using ssh
#ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#while [ $ssh22 -ne 0 ]
#do
#	echo "Desktop not ready yet, waiting longer. ."
#	echo "Desktop not ready yet, waiting longer. .<br>" >> $status
#	sleep $wait_var
#	ssh22=`nmap -p 22 $ssh_add_ip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
#done
#sleep 13
#fi
echo "$os installation completed on $host_name - IP $ipaddr"
echo "$os installation completed on $host_name - IP $ipaddr<br>" >> $status
echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
echo "TEST PASSED os_install $os $iMM"
echo "TEST PASSED os_install $os $iMM<br>" >> $status
echo "$now - Passed Install: $os On: $iMM Vars: $vars" >> /var/log/install_os.log
# Turn off locator LED
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
rm -f /var/www/html/queue/$iMM-locator.txt

# Cleanup on ailse 7
rm -f /web/queue/$iMM-info.txt
rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
rm -f /mnt/58/winpe/$nic1_mac.bat
rm -f /mnt/nfs/unattend/win2k3/site/$nic1_mac.xml
cat $status >> $complete
mv -f $status $tcomplete

# exit
