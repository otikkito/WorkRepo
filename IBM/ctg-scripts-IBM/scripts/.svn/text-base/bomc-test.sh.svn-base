#!/bin/bash

iMM="$1"
version="$2"

start_time=`date +'%s'`
complete_time=`date -d "+90minutes" +"%s"`
now=`date '+%m/%d/%Y %H:%M:%S'`

echo "BoMC Flash test started on $iMM Version: $version" > $status

# Check for Blade
blade_var=`echo $iMM | grep "-" > /dev/null 2>&1 ; echo $?`
if [ "$blade_var" == "0" ]
then
#	echo "Blade detected. ."
	amm=`echo ${iMM//-/ } | awk '{print $1}'`
	slot=`echo ${iMM//-/ } | awk '{print $2}'`
	# Ping the AMM so we know commands will work
	ping_var=`ping $amm -c 1 > /dev/null 2>&1 ; echo $?`
	if [ "$ping_var" == "1" ]
	then
		echo "AMM Cannot be pinged. Please check the connection and re-run this script"
		echo "AMM Cannot be pinged. Please check the connection and re-run this script" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
#		echo "$now - Failed Install: $os On: $iMM cannot ping iMM" >> /var/log/install_os.log
		# Turn off locator LED
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
#		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
#		cat $status >> $complete
		mv -f $status $tcomplete
		exit 5
	fi
else
	echo "iMM Detected. ."
	# Ping the iMM so we know commands will work
	ping_var=`ping $iMM -c 1 > /dev/null 2>&1 ; echo $?`
	if [ "$ping_var" == "1" ]
	then
		echo "iMM Cannot be pinged. Please check the connection and re-run this script"
		echo "iMM Cannot be pinged. Please check the connection and re-run this script" >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
#		echo "$now - Failed Install: $os On: $iMM cannot ping iMM" >> /var/log/install_os.log
		# Turn off locator LED
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
#		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
#		cat $status >> $complete
		mv -f $status $tcomplete
		exit 5
	fi
fi

# Turn on locator LED
if [ "$blade_var" == "0" ]
then
	amm=`echo ${iMM//-/ } | awk '{print $1}'`
	slot=`echo ${iMM//-/ } | awk '{print $2}'`
	/var/www/html/amm-locator_on.exp $amm $slot > /dev/null 2>&1
	echo "on" > /var/www/html/queue/$amm-$slot-locator.txt
else
	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
	echo "on" > /var/www/html/queue/$iMM-locator.txt
fi

# First ping 10.10.1.1 to ensure remote commands will work
pxe_var=`ping 10.10.1.1 -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$pxe_var" == "1" ]
then
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this."
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this." >> $status
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status
		echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
		# Turn off locator LED
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
#		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
#		cat $status >> $complete
		mv -f $status $tcomplete
	exit 4
fi

# Get MAC Address
if [ "$blade_var" == "0" ]
then
	nic1=`/var/www/html/amm-get_mac.exp $amm $slot | grep "MAC Address 1:" | awk '{print $4}'`
	nic1=`echo $nic1 | tr -d "\n"`
	nic1=`echo $nic1 | tr -d "\r"`
	nic1_mac=`echo ${nic1//:/-}`
	nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
	pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
#	echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file"
else
	# Check the info DB for data
	db_check=`mysql -E automated -e "SELECT COUNT(*) FROM info WHERE ip = '$iMM' LIMIT 1" | tail -n 1 | awk '{print $2}'`
	if [ "$db_check" == "0" ]
	then
		echo "No DB Results found, exitting."
		exit 3
	else
#		echo "DB Results found, continuing. ."
		# Get the MAC Address
		nic1=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | grep nic1: | awk '{print $2}'`
		nic1=`echo $nic1 | tr -d "\n"`
		nic1=`echo $nic1 | tr -d "\r"`
		nic1_mac=`echo ${nic1//:/-}`
		nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
		pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
#		echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file"
	fi

fi

# Check that DHCP has this MAC address assigned to bomclinux, if not fail

dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bomclinux > /dev/null 2>&1 ; echo $?`
if [ "$dhcp_check" -ne "0" ]
then
	echo "Failed to find $nic1 in DHCP. Please add this MAC Address to the DNS Malta/Elba/BoMC Section on http://10.10.1.1"
	exit 2
else
	# Start main script section
#	echo "Found $nic1 in DHCP, continuing. ."

	# Setup the log file name

	hostname=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | awk '{print $2}'`
	status="/var/www/html/status/log-$hostname.txt"
	tcomplete="/var/www/html/complete/log-$hostname.txt"

	# Now we need to check for and clear any existing PXE config
	
	if [ -f "$pxe_file" ]
	then
#		echo "File $pxe_file exists, clearing config. ."
		echo "File $pxe_file exists, clearing config. ." >> $status
		rm -f $pxe_file
	else
#		echo "$pxe_file does not exist, continuing to next section. ."
		echo "$pxe_file does not exist, continuing to next section. ." >> $status
	fi

	# First we copy over a generic template, sed'ing out the replace_me for the version
	sed "s/replace_me/$version/g" /web/generic/bomc > $pxe_file
	sed "s/replace_hostname/$hostname/g" $pxe_file > /tmp/$hostname.pxe
	cat /tmp/$hostname.pxe > $pxe_file
	rm -f /tmp/$hostname.pxe

#	echo "Generic PXE file copied over. ."
	echo "Generic PXE file copied over. ." >> $status

	# Now we need to set the boot order and reboot to PXE

	if [ "$blade_var" == "0" ]
	then
		# Set blade boot order with expect
#		echo "Setting up boot order. ."
		echo "Setting up boot order. ." >> $status
		/var/www/html/amm-boot_pxe.exp $amm $slot > /dev/null 2>&1
	
		# Last we reset power
		/var/www/html/amm-reset_blade.exp $amm $slot > /dev/null 2>&1
	else
		# Set iMM boot using IPMI

#		echo "Setting up boot order through IPMI. ."
		echo "Setting up boot order through IPMI. ." >> $status
		ipmitool -I lan -H $iMM -C 3 -U USERID -P PASSW0RD chassis bootdev pxe

		# Last we check the power state and reset/power on accordingly
		power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power" == "on" ]
		then
			ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power reset
		else
			ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power on
		fi
	fi

	# Now that our boot order is set, and the machine is rebooting, we sleep for 5 minutes
	echo "Test running, started at $start_time" >> $status
	sleep 5m

	# For now we'll exit cleanly, until I get some error checking going on

	while [ ! -e "$tcomplete" ]
	do
		# Turn on locator LED
		if [ "$blade_var" == "0" ]
		then
			ip_var=`echo ${iMM//-/|||}`
			amm=`echo ${iMM//-/ } | awk '{print $1}'`
			slot=`echo ${iMM//-/ } | awk '{print $2}'`
			/var/www/html/amm-locator_on.exp $amm $slot > /dev/null 2>&1
			echo "on" > /var/www/html/queue/$amm-$slot-locator.txt
		else
			ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 255
			echo "on" > /var/www/html/queue/$iMM-locator.txt
		fi
		# Do this with test-set timer
# 		echo "TEST RUNNING -- Waiting for $tcomplete to complete. ."
	
		current_time=`date +'%s'`
			# Now compare our start time to our current time
#		echo "Check $current_time against $complete_time"
		if [ "$current_time" -ge "$complete_time" ]
		then
			# Test Timed out - Do this
#			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM" >> $status
#			echo "TIMED OUT -- $test $os $iMM"
			echo "TIMED OUT -- $test $os $iMM" >> $status
#			echo "$now - Timed out: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log
			# Turn off locator LED
			if [ "$blade_var" == "0" ]
			then
				ip_var=`echo ${iMM//-/|||}`
				amm=`echo ${iMM//-/ } | awk '{print $1}'`
				slot=`echo ${iMM//-/ } | awk '{print $2}'`
				/var/www/html/amm-locator_off.exp $amm $slot > /dev/null 2>&1
				rm -f /var/www/html/queue/$amm-$slot-locator.txt
			else
				ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
				rm -f /var/www/html/queue/$iMM-locator.txt	
			fi
			# Cleanup on ailse 7
#			cat $status >> $complete
			mv -f $status $tcomplete
			exit
		else
			# Test has not timed out yet, keep waiting
			sleep 1m
		fi
	done


	# Turn off locator LED
	if [ "$blade_var" == "0" ]
	then
		amm=`echo ${iMM//-/ } | awk '{print $1}'`
		slot=`echo ${iMM//-/ } | awk '{print $2}'`
		/var/www/html/amm-locator_off.exp $amm $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$amm-$slot-locator.txt
	else
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
	fi


	# Clean up in case the test left anything behind
	rm -f $status
	exit 0

	# End main script section
fi

exit 0
