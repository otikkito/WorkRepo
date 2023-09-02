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

# Start our log files out
echo "<html><body>" > $status
echo "<html><body>" >> $complete
echo "<img src=\"/qtesterImages/BANNER.png\"></img><hr color='blue'><br><br>" >> $status
#echo "<img src=\"http://10.10.201.110/qtesterImages/BANNER.png\"></img><hr color='blue'><br>" >> $complete

echo "<br>" >> $complete
#echo "--------------------------------------------<br>" >> $complete
#echo "-----------Starting $os Install<br>" >> $complete
#echo "--------------------------------------------<br>" >> $complete

# Log our activities
now=`date '+%m/%d/%Y_%H:%M:%S'`
echo "$now - Install OS: $os On: $iMM Vars: $vars" >> /var/log/install_os.log

# First ping 10.10.1.1 and iMM to ensure remote commands will work
pxe_var=`ping 10.10.1.1 -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$pxe_var" == "1" ]
then
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this."
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this.<br>" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM<br>" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM<br>" >> $status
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
	echo "BMC Cannot be pinged. Please check the connection and re-run this script"
	echo "BMC Cannot be pinged. Please check the connection and re-run this script<br>" >> $status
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
	mysql_var=`mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" | wc -l`
	if [ $mysql_var -gt "1" ]
	then
		echo "Database results were found, continuing. ."
		echo "Database results were found, continuing. .<br>" >> $status
		mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" > /web/queue/$iMM-info.txt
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
	mysql -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" > /var/www/html/queue/$iMM-info.txt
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
	ip=`cat /web/queue/$iMM-info.txt | grep bmc_ip | head -n 1| awk '{print $2}'`
	nic1=`cat /web/queue/$iMM-info.txt | grep nic1 | awk '{print $2}'`
	nic1=`echo $nic1 | tr [a-z] [A-Z]`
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

		# Begin by finding out which version of Win we are installing
		win2k3_x86=`echo $os | grep win2k3_x86_DC > /dev/null 2>&1 ; echo $?`
		win2k3_x64=`echo $os | grep win2k3_x64_DC > /dev/null 2>&1 ; echo $?`
		win2k8_x86=`echo $os | grep win2k8_x86_DC > /dev/null 2>&1 ; echo $?`
		win2k8_x64=`echo $os | grep win2k8_x64_DC > /dev/null 2>&1 ; echo $?`
		win2k8_r2=`echo $os | grep win2k8_x64_R2 > /dev/null 2>&1 ; echo $?`

		if [ "$win2k3_x86" == "0" ]
		then
			# Do this for Win2k3_x86_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
				fi
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				cat /var/www/html/generic/win2k3_x86.bat > /mnt/58/winpe/$nic1_mac.bat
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
			# Do this for Win2k3_x64_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
				fi
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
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
			# Do this for Win2k8_x86_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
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
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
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
			# Do this for Win2k8_x64_DC
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				bit_var=`echo $os | grep x86 > /dev/null 2>&1 ; echo $?`
				if [ "$bit_var" == "0" ]
				then
					echo "	kernel Boot/pxeboot.0" >> $pxe_file
				else
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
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
					echo "	kernel Legc/pxeboot.0" >> $pxe_file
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
			driver_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i driver: | awk '{print $2}'`
			if [ "$driver_var" == "" ]
			then
				echo "Setting up Win2k8_x64_R2 stuff. ."
				echo "	kernel Legc/pxeboot.0" >> $pxe_file
				echo "No driver update found, using generic install"
				echo "No driver update found, using generic install<br>" >> $status
				cat /var/www/html/generic/win2k8_x64_R2.bat > /mnt/58/winpe/$nic1_mac.bat
			else
				echo "Setting up Win2k8_x64_R2 stuff. ."
				echo "	kernel Legc/pxeboot.0" >> $pxe_file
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
				sed "s/sp2_x64/$nic1_mac/g" /var/www/html/generic/win2k8_x64_R2.bat >> /mnt/58/winpe/$nic1_mac.bat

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
		
		echo "Windows specific stuff completed. ."
		echo "Windows specific stuff completed. .<br>" >> $status
	fi	# End windows specific stuff
	
	if [ "$type" == "linux" ]
	then	# Start linux specific stuff
		stable_var=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND os = '$os' AND test = 'os_install' ORDER BY num LIMIT 1" | grep -i stable: | awk '{print $2}'`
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
				distro="sles9-sp4"
			fi
			sles10_var=`echo $os | grep sles10 > /dev/null 2>&1 ; echo $?`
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
			sles112_var=`echo $os | grep sles11-sp1 > /dev/null 2>&1 ; echo $?`
			if [ "$sles112_var" == "0" ]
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
					echo "	append initrd=$os-initrd.img vmkopts=debugLogToSerial:1 mem=512M ks=nfs://10.10.201.58/data/$os/01-$nic1_var.cfg" >> $pxe_file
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

			fi	#End RHEL/VMWare Stuff
			vmware41check=`echo $os | grep vmware-4.1 > /dev/null 2>&1 ; echo $?`
			if [ "$vmware41check" == "0" ]
			then
				sed "s/4.0u1/4.1/g" /mnt/nfs/$os/01-$nic1_var.cfg > /tmp/01-$nic1_var.cfg
				mv -f /tmp/01-$nic1_var.cfg /mnt/nfs/$os/01-$nic1_var.cfg
			fi
			# SLES Stuff

			if [ "$sles_var" == "0" ]
			then
			if [ "$xencheck" == "0" ]
			then
			os2=`echo $os`
			os=`echo ${os//-xen/}`
			fi
				echo "Setting up PXE config file. ."
				echo "Setting up PXE config file. .<br>" >> $status
				echo "	append apic $console load_ramdisk=1 initrd=$os-initrd.img autoyast=nfs://10.10.201.58/data/$os/01-$nic1_var.xml install=nfs://10.10.201.58/data/$os/ instmode=nfs" >> $pxe_file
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
				mv /tmp/$ip.xml /mnt/nfs/$os/01-$nic1_var.xml
				# Update kickstart if GUI login was selected
				if [ "$login_update" == "true" ]
				then
					perl /var/www/html/sles_replace.pl /mnt/nfs/$os/01-$nic1_var.xml /var/www/html/Xsetup-sles.sh /tmp/01-$nic1_var.xml
					mv -f /tmp/01-$nic1_var.xml /mnt/nfs/$os/01-$nic1_var.xml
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

			fi	#End SLES Stuff
                echo "linux specific stuff completed. ."
                echo "linux specific stuff completed. .<br>" >> $status
	fi	# End linux specific stuff

# This is the last section that is generic for both linux and windows

	# Now we need to setup the boot order on the host using ASU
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
ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255 > /dev/null 2>&1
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
cat $status >> $complete
mv -f $status $tcomplete

# exit
