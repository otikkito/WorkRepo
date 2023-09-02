#!/bin/bash

# This script is run from Qtester and uses bootable media creater 

# Begin 

iMM="$1"
split="$2"
host="$3"
num="$4"
version=`echo ${split//=/ } | awk '{print $2}'`
start_time=`date +'%s'`
complete_time=`date -d "+190minutes" +"%s"`
now=`date '+%m/%d/%Y %H:%M:%S'`
test="bomc_flash"

# Check to make sure there's no more than 1 process
ps_check=`ps ax | grep "bomc-flash" | grep $iMM | grep $host | grep $num | wc -l`
if [ "$ps_check" -gt "1" ]
then
	echo "BoMC Test $test on $iMM #$num is already running. Exit now." >> /var/log/dup_test.log
else
	echo "Continue"
fi

# Check for Blade
blade_var=`echo $iMM | grep "-" > /dev/null 2>&1 ; echo $?`
if [ "$blade_var" == "0" ]
then
	amm=`echo ${iMM//-/ } | awk '{print $1}'`
	slot=`echo ${iMM//-/ } | awk '{print $2}'`
	status="/web/status/log-$host.txt"
	tcomplete="/web/complete/log-$host.txt"
	status2="/web/status/$test-$amm-$slot-$num-none.html"
	tcomplete2="/web/complete/$test-$amm-$slot-$num-none.html"
	complete="/web/complete/$amm-$slot-complete.html"
	echo "Blade detected. .<br>" >> $status
	echo "Ping the AMM so we know commands will work<br>" >> $status
	ping_var=`ping $amm -c 1 > /dev/null 2>&1 ; echo $?`
	if [ "$ping_var" == "1" ]
	then
		echo "AMM Cannot be pinged. Please check the connection and re-run this script"
		echo "AMM Cannot be pinged. Please check the connection and re-run this script" >> $status2
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status2
		echo "$now - Failed Install: $os On: $iMM cannot ping iMM" >> /var/log/install_os.log
		# Turn off locator LED
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		cat $status >> $status2
		mv -f $status2 $tcomplete2
		exit 5
	fi
else
	status="/web/status/log-$host.txt"
	tcomplete="/web/complete/log-$host.txt"
	status2="/web/status/$test-$iMM-$num-none.html"
	tcomplete2="/web/complete/$test-$iMM-$num-none.html"
	complete="/web/complete/$iMM-complete.html"
	echo "iMM Detected. .<br>" >> $status
	echo "iMM Detected. ."
	# Ping the iMM so we know commands will work
	ping_var=`ping $iMM -c 1 > /dev/null 2>&1 ; echo $?`
	if [ "$ping_var" == "1" ]
	then
		echo "iMM Cannot be pinged. Please check the connection and re-run this script"
		echo "iMM Cannot be pinged. Please check the connection and re-run this script" >> $status2
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status2
		echo "$now - Failed Install: $os On: $iMM cannot ping iMM" >> /var/log/install_os.log
		# Turn off locator LED
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		cat $status >> $status2
		mv -f $status2 $tcomplete2
		exit 5
	fi
fi

# First we have to delete any leftovers
rm -f $status $tcomplete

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
	echo "10.10.1.1 is down. This is bad. Contact Chris to fix this." >> $status2
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status2
		echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
		# Turn off locator LED
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$iMM-$slot-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
#		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		cat $status >> $status2
		mv -f $status2 $tcomplete2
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
	echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file<br>" >> $status2
else
	echo "Checking for MAC address. ."
	# Check the info DB for data
	db_check=`mysql -E automated -e "SELECT COUNT(*) FROM info WHERE ip = '$iMM' LIMIT 1" | tail -n 1 | awk '{print $2}'`
	if [ "$db_check" == "0" ]
	then
		echo "No DB Results found, exitting." >> $status2
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
		echo "TEST FAILED -- os_install $os $iMM"
		echo "TEST FAILED -- os_install $os $iMM" >> $status2
		echo "$now - Failed No DB results found" >> /var/log/install_os.log
		exit 3
	else
		echo "DB Results found, continuing. ."
		# Get the MAC Address
		nic1=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | grep nic1: | awk '{print $2}'`
		nic1=`echo $nic1 | tr -d "\n"`
		nic1=`echo $nic1 | tr -d "\r"`
		nic1_mac=`echo ${nic1//:/-}`
		nic1_var=`echo ${nic1//:/-} | tr [A-Z] [a-z]`
		pxe_file="/mnt/tftpboot/pxelinux.cfg/01-$nic1_var"
		echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file<br>" >> $status2
		echo "MAC Address: $nic1 - $nic1_mac - $nic1_var - $pxe_file"
	fi

fi

#  Check DHCP to see if this machine is already there
echo "Checking whether $nic1 exists in dhcpd.conf. .<br>" >> $status2
machine_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 > /dev/null 2>&1 ; echo $?`
if [ "$machine_check" == "0" ]
then
	## Machine exists in DNS/DHCP, lets see what it's linked to
	echo "Found $nic1 in dhcpd.conf, examining. .<br>" >> $status2
	dns_check1=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep filename > /dev/null 2>&1 ; echo $?`
	if [ "$dns_check1" == "1" ]
	then
		## Machine exists, not linked to EFI or BoMC, so it's just a host in dhcpd.conf
		## We need to store the data to re-submit it when done
		dns_host=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | awk '{print $2}'`
		echo "$dns_host" > /tmp/bomc-$iMM.txt
		echo "$nic1" >> /tmp/bomc-$iMM.txt
		echo "DNS Hostname $dns_host with MAC $nic1 will be restored after completion . .<br>" >> $status2
		resubmit="true"
		echo "Temporarily removing $dns_host. .<br><pre><font color=green>" >> $status2
		links -dump "http://10.10.1.1/dns/update.php?host=$dns_host&malta= &remove=on" >> $status2
		echo "</font></pre><br>" >> $status2
	fi
	dns_check2=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bootx64 > /dev/null 2>&1 ; echo $?`
	if [ "$dns_check2" == "0" ]
	then
		### Machine exists, but is linked to an EFI install. We can just remove this machine
		dns_host=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | awk '{print $2}'`
		links -dump "http://10.10.1.1/dns/update.php?host=$dns_host&malta= &remove=on"
	fi
fi

# Check that DHCP has this MAC address assigned to bomclinux, if not fail
echo "Running DHCP check"
echo "Running DHCP check" >> $status
dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bomclinux > /dev/null 2>&1 ; echo $?`
dhcp_num="1"
if [ "$dhcp_check" -ne "0" ]
then
	echo "$nic1 doesn't link to bomclinux, let's add it. .<br>" >> $status2
	echo "$nic1 doesn't link to bomclinux, let's add it. ."

	# Lock file section. It appears that loading this from 2 hosts at the same
	# time causes the dhcpd.conf file to become corrupted, so we need to create
	# a lock file that ensures only 1 host can access this page at a time...
	lock="/tmp/lock"
	# Check for lock file
	echo "Checking for lock file"
	echo "Checking for lock file" >> $status2
	if [ -f $lock ]
	then
		echo "Lock file exists. Wait until it's gone to proceed. ."
		echo "Lock file exists. Wait until it's gone to proceed. ." >> $status2
		while [ -f $lock ]
		do
			if [ "$dhcp_num" -lt "26" ]
			then
				echo "Waiting for lockfile to be removed. ."
				echo "Waiting for lockfile to be removed. ." >> $status2
				sleep 1m
				let dhcp_num=$dhcp_num+1
			else
				echo "Waited 25 times, killing lock file. ."
				echo "Waited 25 times, killing lock file. ." >> $status2
				rm -f $lock
			fi
		done
		echo "Now creating lock file" >> $status2
		echo "Now creating lock file"
		echo "$iMM has lock" > /tmp/lock
	else
		echo "No lock file found. Creating it. ."
		echo "No lock file found. Creating it. ." >> $status2
		echo "$iMM has lock" > /tmp/lock
	fi

	echo "Adding $host to DHCP bomclinux. .<br>" >> $status2
	echo "Loading: http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit<br>" >> $status2
	echo "Loading: http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit"
	# Check result to ensure success
	links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
	echo "############"
	cat /tmp/$nic1_var.txt
	link_error=`cat /tmp/$nic1_var.txt`
	echo "############"
	link_check=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
	link_check3=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i exists | grep -i hostname > /dev/null 2>&1 ; echo $?`
	link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
#	link_check="0"
	if [ "$link_check" == "0" ] || [ "$link_check3" == "0" ]
	then
		if [ "$link_check" == "0" ]
		then
			echo "DHCP Web update complete"
			echo "DHCP Web update complete" >> $status2
		else
			echo "DHCP Message: Hostname Exists"
			echo "DHCP Message: Hostname Exists" >> $status2
		fi
		echo "Removing lock file.."
		echo "Removing lock file.." >> $status2
		rm -f /tmp/lock
	elif [ "$link_check2" == "0" ]
	then
		echo "Host name is pingable, we'll wait 2 mins and try again. ."
		echo "Host name is pingable, we'll wait 2 mins and try again. ." >> $status2
		sleep 2m
		links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
		link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
		while [ "$link_check2" == "0" ]
		do
			rm -f $lock
			echo "Host name is pingable still, we'll wait 2 more mins and try again. ."
			echo "Host name is pingable still, we'll wait 2 more mins and try again. ." >> $status2
			sleep 2m
			echo "$iMM has lock" > /tmp/lock
			links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit" > /tmp/$nic1_var.txt
			link_check2=`cat /tmp/$nic1_var.txt | grep -i "rational return" | grep -i pingable > /dev/null 2>&1 ; echo $?`
		done
		rm -f $lock
	else
		echo "DHCP Update failed with error: $link_error"
		echo "DHCP Update failed with error: $link_error" >> $status2
		echo "We'll try again one more time only"
		echo "We'll try again one more time only" >> $status2
		link_var=`links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit" | tee -a $status`
		link_check=`echo $link_var | grep -i "rational return" | grep -i success > /dev/null 2>&1 ; echo $?`
		if [ "$link_check" == "0" ]
		then
			echo "DHCP Update complete.."
			echo "DHCP Update complete.." >> $status2
			echo "Removing lock file.."
			echo "Removing lock file.." >> $status2
			rm -f /tmp/lock
		else
			echo "DHCP Update failed for the last time."
			echo "Removing lock file.."
			echo "Removing lock file.." >> $status2
			rm -f /tmp/lock
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
			echo "TEST FAILED -- os_install $os $iMM"
			echo "TEST FAILED -- os_install $os $iMM" >> $status2
			echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
			cat $status2 >> $complete
			mv -f $status2 $tcomplete2
			exit 2
		fi
	fi
	if [ -f $lock ]
	then
		rm -f $lock
	fi
	#http://10.10.1.1/dns/update.php?host=MEGA_SIT_84&mac=00:21:5E:5D:13:60&filename="filename bomclinux.0";&folder=&malta=on&add=submit
	dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bomclinux > /dev/null 2>&1 ; echo $?`
	if [ "$dhcp_check" -ne "0" ]
	then
		echo "We didn't detect the MAC address still, let's try again. .<br>" >> $status2
		links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&filename=filename%20%22bomclinux.0%22;&folder=&malta=on&add=submit" >> $status2
		dhcp_check=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | grep bomclinux > /dev/null 2>&1 ; echo $?`
		if [ "$dhcp_check" -ne "0" ]
		then
			echo "Something is wrong. Failed!" >> $status2
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM"
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- os_install $os $iMM" >> $status2
			echo "TEST FAILED -- os_install $os $iMM"
			echo "TEST FAILED -- os_install $os $iMM" >> $status2
			echo "$now - Failed Install: $os On: $iMM cannot ping 10.10.1.1" >> /var/log/install_os.log
			exit 2
		fi
	fi

fi
	# Start main script section
#	echo "Found $nic1 in DHCP, continuing. ."

	# Setup the hostname

	hostname=`cat /mnt/pxe/var/www/html/dns/dhcpd.conf | grep $nic1 | awk '{print $2}'`

	echo "Setting up $hostname"
	# Now we need to check for and clear any existing PXE config
	
	if [ -f "$pxe_file" ]
	then
		echo "File $pxe_file exists, clearing config. ."
		echo "File $pxe_file exists, clearing config. .<br>" >> $status2
		rm -f $pxe_file
	else
		echo "$pxe_file does not exist, continuing to next section. ."
		echo "$pxe_file does not exist, continuing to next section. .<br>" >> $status2
	fi

	# First we copy over a generic template, sed'ing out the replace_me for the version
	echo "Updating version info to $version.zip<br>" >> $status2
	echo "Updating version info to $version.zip"
	sed "s/replace_me/$version/g" /web/generic/bomc > $pxe_file
	sed "s/replace_hostname/$hostname/g" $pxe_file > /tmp/$hostname.pxe
	cat /tmp/$hostname.pxe > $pxe_file
	while [ ! -f "$pxe_file" ]
	do
		echo "PXE file not available... let's keep trying" >> $status2
		cat /tmp/$hostname.pxe > $pxe_file
		sleep 5s
	done
#	rm -f /tmp/$hostname.pxe

	echo "Generic PXE file copied over. ."
	echo "Generic PXE file copied over. .<br>" >> $status2

	# Now we need to set the boot order and reboot to PXE

	if [ "$blade_var" == "0" ]
	then
		# Set blade boot order with expect
		echo "Setting up boot order through AMM. ."
		echo "Setting up boot order through AMM. .<br>" >> $status2
		/var/www/html/amm-boot_pxe.exp $amm $slot > /dev/null 2>&1
	
		# Last we reset power
		/var/www/html/amm-reset_blade.exp $amm $slot > /dev/null 2>&1
	else
		# Set iMM boot using IPMI

		echo "Setting up boot order through IPMI. ."
		echo "Setting up boot order through IPMI. .<br>" >> $status2
		ipmitool -I lan -H $iMM -C 3 -U USERID -P PASSW0RD chassis bootdev pxe

		# Last we check the power state and reset/power on accordingly
		power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power" == "on" ]
		then
			ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power reset
		else
			ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power on
		fi
		sleep 5s
		power=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
		if [ "$power" == "off" ]
		then
			ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power on
		fi
	fi


	# Now that our boot order is set, and the machine is rebooting, we sleep for 5 minutes
	echo "BoMC $version test running, started at `date`<br>" >> $status2
	echo "<pre>" >> $status2
	sleep 5m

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
 		echo "TEST RUNNING -- Waiting for $tcomplete to complete. ."
	
		current_time=`date +'%s'`
			# Now compare our start time to our current time
#		echo "Check $current_time against $complete_time"
		if [ "$current_time" -ge "$complete_time" ]
		then
			# Test Timed out - Do this
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
			#echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
			echo "TIMED OUT -- $test $os $iMM"
			#echo "TIMED OUT -- $test $os $iMM<br>" >> $status
			echo "$now - Timed out: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log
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
			cat $status >> $complete
			cat $status >> $status2
			mv -f $status $tcomplete
			exit
		else
			# Test has not timed out yet, keep waiting
			sleep 20s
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

	echo "BoMC Flash completed at `date`<br>" >> $status2
	echo "Removing $host from DHCP. ." >> $status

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
	links -dump "http://10.10.1.1/dns/update.php?host=$host&malta= &remove=on" >> $status

	sleep 10s
	## Check to see if we need to resubmit DNS info
	if [ "$resubmit" == "true" ]
	then
		dns_host=`head -n 1 /tmp/bomc-$iMM.txt`
		echo "Restoring $dns_host with MAC $nic1 . .<br>" >> $status
		links -dump "http://10.10.1.1/dns/update.php?host=$host&mac=$nic1&add=submit" >> $status2
	fi
	rm -f /tmp/lock
	if [ -f $lock ]
	then
		rm -f $lock
	fi

#	links -dump "http://10.10.1.1/dns/update.php?host=$host&malta= &remove=on"
#	echo "Pausing for 4 minutes so 2node can shut down properly. ."
#	echo "Pausing for 4 minutes so 2node can shut down properly. ." >> $status2
#	sleep 4m
	# Clean up in case the test left anything behind
	# Cleanup on ailse 7
#	cat $status >> $tcomplete
#	cat $tcomplete >> $complete
	cat $tcomplete >> $status2
	cat $status2 >> $complete
	rm -f $status $tcomplete
	mv $status2 $tcomplete2

	exit 0

	# End main script section
fi

exit 0
