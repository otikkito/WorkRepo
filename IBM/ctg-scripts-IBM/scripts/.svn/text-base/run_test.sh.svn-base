#!/bin/bash

iMM="$1"
test="$2"
hostip="$3"
vars="$4"
num="$5"

# Check to make sure there's no more than 2 processes
ps_check=`ps ax | grep run_test | grep $iMM | grep $test | grep $num | wc -l`
if [ "$ps_check" -gt "2" ]
then
	echo "Test $test on $iMM #$num is already running. Exit now." >> /var/log/dup_test.log
else
	echo "Continue"
fi


# Define our status files
test_var=`echo ${test//.bat/}`
test_var=`echo ${test_var//.sh/}`
test_var=`echo ${test_var//.py/}`

# Check for Blade
blade_var=`echo $iMM | grep "-" > /dev/null 2>&1 ; echo $?`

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

# Pull the OS version from our DB
if [ "$blade_var" == "0" ]
then
	os=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$ip_var' AND test = '$test' ORDER BY num LIMIT 1" | grep "os:" | awk '{print $2}'`
elif [ "$test_var" == "quick_flash" ] || [ "$test_var" == "bomc_flash" ]
then
	os="none"
else
	os=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND test = '$test' ORDER BY num LIMIT 1" | grep "os:" | awk '{print $2}'`
fi
os=`echo $os | tr -d "\n"`

# Get the kickstart version selected so we can copy the correct version over to the OS
ks_ver=`mysql -E automated -e "SELECT * FROM done WHERE ip = '$iMM' AND test = 'os_install' ORDER BY num DESC LIMIT 1" | grep stable: | awk '{print $2}'`
ks_ver=`echo $ks_ver | tr -d "\n"`
if [ "$ks_ver" == "yes" ]
then
    ks_ver="script"
else
    ks_ver="testing"
fi

status="/web/status/$test_var-$iMM-$num-$os.html"
tcomplete="/web/complete/$test_var-$iMM-$num-$os.html"
complete="/web/complete/$iMM-complete.html"

# Start our log files out

# echo "<br>" >> $complete
# echo "--------------------------------------------<br>" >> $complete
# echo "-----------Starting $test_var---------------<br>" >> $complete
# echo "--------------------------------------------<br>" >> $complete

#####################################################
## This section is for Quick Flashing iMM's        ##

if [ "$test_var" == "quick_flash" ]
then

echo "<html><body>" > $status
echo "<img src=\"/qtesterImages/BANNER.png\"></img><hr color='blue'><br>" >> $status
echo "Quick Flash test started on $iMM Vars: $vars<br>" >> $status
start_time=`date +'%s'`
complete_time=`date -d "+$timer" +"%s"`
now=`date '+%m/%d/%Y %H:%M:%S'`
# Try and get our timeout value from the tests' txt file if it exists

if [ -f /var/www/html/tests/$test_var.txt ]
then
	timer_var=`cat /var/www/html/tests/$test_var.txt | head -n 1 | grep -i timeout > /dev/null 2>&1 ; echo $?`
	if [ "$timer_var" == "0" ]
	then
		# Do this with the timer var
		has_timer="true"
		timer=`cat /var/www/html/tests/$test_var.txt | head -n 1 | awk '{print $3}'`
	fi
	if [ "$timer_var" == "1" ]
	then
		timer="60minutes"
	fi
fi
if [ ! -f /var/www/html/tests/$test_var.txt ]
then
	timer="60minutes"
fi
echo "You are running $test OS: $os on $iMM through ssh ip $hostip using these vars: $vars timeout: $timer"
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br><br>" >> $status
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br>" >> $complete

ping_var=`ping $iMM -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_var" -ne "0" ]
then
	echo "Cannot Ping_iMM/BMC/AMM $iMM, test fails. ."
	echo "Cannot Ping_iMM/BMC/AMM $iMM, test fails. .<br>" >> $status
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
	echo "Cannot ping_iMM/BMC/AMM $iMM test failed<br>" >> $status
	echo "Cannot ping_iMM/BMC/AMM $iMM Test Failed: $iMM $test $hostip" >> /var/log/run_test.log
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
echo "Ping check passed, moving on. ."
echo "Ping check passed, moving on. .<br>" >> $status


	# Time to start flashing

	echo "Starting script. .<br>" >> $status

	sh /var/www/html/scripts/uefi_flash2.sh $vars $num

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
		echo "Check $current_time against $complete_time"
		if [ "$current_time" -ge "$complete_time" ]
		then
			# Test Timed out - Do this
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
			echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
			echo "TIMED OUT -- $test $os $iMM"
			echo "TIMED OUT -- $test $os $iMM<br>" >> $status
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
			mv -f $status $tcomplete
			exit
		else
			# Test has not timed out yet, keep waiting
			sleep 25s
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
	exit
fi

## End Quick Flash
#####################################################
#####################################################

# Start section for BoMC Flashing

if [ "$test_var" == "bomc_flash" ]
	then
	echo "Starting BoMC Flash"
	if [ "$blade_var" == "0" ]
	then
		status="/web/status/$test_var-$amm-$slot-$num-$os.html"
		tcomplete="/web/complete/$test_var-$amm-$slot-$num-$os.html"
		complete="/web/complete/$amm-$slot-complete.html"
	fi
	echo "<html><body>" > $status
	echo "<img src=\"/qtesterImages/BANNER.png\"></img><hr color='blue'><br>" >> $status
	echo "BoMC Flash test started on $iMM Version: $version<br>" >> $status
	start_time=`date +'%s'`
	complete_time=`date -d "+$timer" +"%s"`
	now=`date '+%m/%d/%Y %H:%M:%S'`

	echo "You are running $test OS: $os on $iMM through ssh ip $hostip using these vars: $vars timeout: $timer"
	echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log
	echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br><br>" >> $status
	echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br>" >> $complete


	# Retrieve host name from database
	if [ "$blade_var" == "0" ]
	then
		host_name=`/var/www/html/amm-list_blades.exp $amm | grep blade\\\[$slot\\\] | awk '{print $2}' | tr -d "\#" | tr -d "\(" | tr -d "\)" | tr -d "\\015\\010\\007"`
	else
		host_name=`mysql -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" | grep host_name: | awk '{print $2}'`	
	fi

	# Time to start flashing

	echo "Starting bomc_flash script $iMM $vars $host_name $num. .<br>" >> $status
	echo "Starting bomc_flash script $iMM $vars $host_name $num. ."

	sh /var/www/html/scripts/bomc-flash.sh $iMM $vars $host_name $num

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
		sleep 10s
	done

	# Check results to see if FFDC data is needed
	ffdc=`cat $tcomplete | tail -n 20 | grep -i FFDC > /dev/null 2>&1 ; echo $?`
	if [ "$ffdc" == "0" ]
	then
		echo "FFDC Needs capturing. " >> $tcomplete
		# Do different stuff if this is a blade
		if [ "$blade_var" == "0" ]
		then
			amm=`echo ${iMM//-/ } | awk '{print $1}'`
			slot=`echo ${iMM//-/ } | awk '{print $2}'`
			echo "Grabbing FFDC from AMM $amm" >> $tcomplete
			sh /var/www/html/scripts/blade_ffdc.sh $amm $slot $num >> $tcomplete
		else
			echo "Grabbing FFDC from iMM $iMM" >> $tcomplete
			echo "Pausing for 6 minutes so iMM can generate. ." >> $tcomplete
			ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD raw 0x3a 0x49 0x01
			sleep 6m
			echo "Now retrieving FFDC. ." >> $tcomplete
			wget http://$iMM/ffdc.tgz -O /var/www/html/files/ffdc/ffdc-$num.tgz
		fi
		echo "Flash Test Failed" >> $tcomplete
	else
		echo "Test passed. Pausing 4 minutes"
		sleep 4m
	fi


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
	cat $status >> $complete
	mv -f $status $tcomplete
	exit 0
fi


# End section for BoMC Flashing


#####################################################
#####################################################
## Begin normal run_test stuff

# Try and get our timeout value from the tests' txt file if it exists

if [ -f /var/www/html/tests/$test_var.txt ]
then
	timer_var=`cat /var/www/html/tests/$test_var.txt | head -n 1 | grep -i timeout > /dev/null 2>&1 ; echo $?`
	if [ "$timer_var" == "0" ]
	then
		# Do this with the timer var
		has_timer="true"
		timer=`cat /var/www/html/tests/$test_var.txt | head -n 1 | awk '{print $3}'`
	fi
	if [ "$timer_var" == "1" ]
	then
		timer="60minutes"
	fi
fi
if [ ! -f /var/www/html/tests/$test_var.txt ]
then
	timer="60minutes"
fi

# Now we set our start time and finish time

start_time=`date +'%s'`
complete_time=`date -d "+$timer" +"%s"`
now=`date '+%m/%d/%Y %H:%M:%S'`

# This script will log into a remote host VIA SSH, copy the test to the local system, then run the test

win2k8=`echo $os | grep win2k8 > /dev/null 2>&1 ; echo $?`
win2k3=`echo $os | grep win2k3 > /dev/null 2>&1 ; echo $?`
rhel=`echo $os | grep rhel > /dev/null 2>&1 ; echo $?`
sles=`echo $os | grep sles > /dev/null 2>&1 ; echo $?`
vmware=`echo $os | grep vmware > /dev/null 2>&1 ; echo $?`

echo "You are running $test OS: $os on $iMM through ssh ip $hostip using these vars: $vars timeout: $timer"
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br>" >> $status
echo "$now - Running: $test OS: $os On: $iMM SSH ip: $hostip Vars: $vars Timeout: $timer<br>" >> $complete

## Check system power
if [ "$blade_var" == "0" ]
then
    power_check=`/var/www/html/amm-power_status.exp $amm $slot | grep Off > /dev/null 2>&1 ; echo $?`
    if [ "$power_check" == "0" ]
    then
	    echo "System power is off. Turning DC on and waiting 10m before continuing. ."
	    echo "System power is off. Turning DC on and waiting 10m before continuing. .<br>" >> $status
	    /var/www/html/amm-power_on.exp $amm $slot > /dev/null 2>&1
	    sleep 10m
    fi
else
    power_check=`ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
    if [ "$power_check" == "off" ]
    then
	    echo "System power is off. Turning DC on and waiting 10m before continuing. ."
	    echo "System power is off. Turning DC on and waiting 10m before continuing. .<br>" >> $status
	    ipmitool -I lan -H $iMM -U USERID -P PASSW0RD chassis power on
	    sleep 10m
    fi
fi

# First ping the OS IP Address to ensure the host is up
ping_var=`ping $hostip -c 1 > /dev/null 2>&1 ; echo $?`
pingtry="1"
while [ "$ping_var" -ne "0" ]
do
	if [ "$pingtry" == "6" ]
	then
		echo "Cannot ping $hostip, test fails. ."
		echo "Cannot ping $hostip, test fails. .<br>" >> $status
		echo "Cannot ping $hostip, test fails. ." >> $complete
		echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
		echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
		echo "Cannot ping $hostip test failed<br>" >> $status
		echo "Cannot ping $hostip Test Failed: $iMM $test $hostip" >> /var/log/run_test.log
		echo "Cannot ping $hostip Test Failed: $iMM $test $hostip" >> $complete
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	else
		echo "Ping attempt $pingtry failed. We'll retry 5 times. .<br>" >> $status
		echo "Ping attempt $pingtry failed. We'll retry 5 times. ." >> $complete
		sleep 5s
		ping_var=`ping $hostip -c 1 > /dev/null 2>&1 ; echo $?`
		let pingtry=$pingtry+1
	fi
done
echo "Ping check passed, moving on. ."
echo "Ping check passed, moving on. .<br>" >> $status
echo "Ping check passed, moving on. ." >> $complete

# Now we check to ensure that SSH is up and running
ssh22=`nmap -p 22 $hostip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
sshtry="1"
while [ "$ssh22" -ne "0" ]
do
	if [ "$sshtry" == "12" ]
	then
		echo "Cannot SSH into $hostip, test fails. ."
		echo "Cannot SSH into $hostip, test fails. .<br>" >> $status
		echo "Cannot SSH into $hostip, test fails. ." >> $complete
		echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
		echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
		echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM" >> $complete
		echo "Cannot SSH into $hostip test failed<br>" >> $status
		echo "Cannot SSH into $hostip Test Failed: $iMM $test $hostip" >> /var/log/run_test.log
		echo "Cannot SSH into $hostip Test Failed: $iMM $test $hostip" >> $complete
		# Turn off locator LED
		ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify 0
		rm -f /var/www/html/queue/$iMM-locator.txt
		# Cleanup on ailse 7
		rm -f /web/queue/$iMM-info.txt
		rm -f /mnt/tftpboot/pxelinux.cfg/01-$nic1_var
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	else
		echo "SSH check $sshtry failed. We'll retry 5 times. .<br>" >> $status
		echo "SSH check $sshtry failed. We'll retry 5 times. ." >> $complete
		sleep 10s
		ssh22=`nmap -p 22 $hostip | grep 22 | grep open > /dev/null 2>&1 ; echo $?`
		let sshtry=$sshtry+1
	fi
done
echo "SSH check passed, moving on. ."
echo "SSH check passed, moving on. .<br>" >> $status
echo "SSH check passed, moving on. .<br>" >> $complete

######################## Start Distro Check Section
########################
# This section checks the target's OS version to make sure we are running things properly


echo "Checking OS version. ."
echo "Checking OS version. .<br>" >> $status
echo "Checking OS version. .<br>" >> $complete

ver_check=`sh /var/www/html/scripts/check_os.sh $os $hostip | tee -a $complete | tee -a $status | grep passed > /dev/null 2>&1 ; echo $?`
if [ "$ver_check" == "1" ]
then
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
	echo "TEST FAILED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $complete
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

########################
######################## End Distro Check Section

# Clear out our SSH key

ssh-keygen -R $hostip

# Here we check to see if we are running APR or PowerCycle. If we are, then we set the timeout, if not keep it -1

timeout_check=`echo $test | grep -i "pcycle\|powercycle\|power_cycle\|apr\.py" > /dev/null 2>&1 ; echo $?`
if [ "$timeout_check" == "0" ]
then
	timeout_val="480"
else
	timeout_val="-1"
fi

if [ "$vmware" == "0" ]
then
	/var/www/html/vmware.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
fi

if [ "$win2k8" == "0" ]
then
	if [ "$iMM" == "10.10.253.93" ] || [ "$iMM" == "10.10.52.91" ] || [ "$iMM" == "10.10.253.31" ]
	then
		/var/www/html/win2k8-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
	else
		/var/www/html/win2k8-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
	fi
fi
if [ "$win2k3" == "0" ]
then
	bat_check=`echo $test | grep \.bat > /dev/null 2>&1 ; echo $?`
	if [ "$bat_check" == "1" ]
	then
		/var/www/html/win2k3-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
	else
		pcycle_check=`echo $test | grep windows_Pcycle > /dev/null 2>&1 ; echo $?`
		if [ "$pcycle_check" == "0" ]
		then
			vars=`echo $vars | tr "@" " "`
			apc=`echo $vars | awk '{print $1}' | tr "=" " " | awk '{print $2}'`
			port=`echo $vars | awk '{print $2}' | tr "=" " " | awk '{print $2}'`
			echo "Found $apc and $port from $vars" >> /tmp/chris
			/var/www/html/win2k3-pcycle.exp $hostip $iMM-$num $test $os $apc $port $ks_ver
		else
			/var/www/html/win2k3.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
		fi
	fi
fi
if [ "$rhel" == "0" ]
then
        echo "RHEL"
	rhel4_check=`echo $os | grep rhel4 > /dev/null 2>&1 ; echo $?`
	if [ "$rhel4_check" == "0" ]
	then
		py_var=`echo $test | grep \.[Pp][Yy] > /dev/null 2>&1 ; echo $?`
		if [ "$py_var" == "0" ]
		then
			if [ "$iMM" == "10.10.253.21" ] || [ "$iMM" == "10.10.52.91" ] || [ "$iMM" == "10.10.253.31" ]
			then
				/var/www/html/rhel42-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
			else
				/var/www/html/rhel42-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
			fi
		else
			/var/www/html/rhel42.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
		fi
	else
		py_var=`echo $test | grep \.[Pp][Yy] > /dev/null 2>&1 ; echo $?`
		if [ "$py_var" == "0" ]
		then
			pcycle_check=`echo $test | grep -i "pcycle\|power_cycle" > /dev/null 2>&1 ; echo $?`
			if [ "$pcycle_check" == "0" ]
			then
				/var/www/html/rhel2-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
			else
				rhel6_test=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
				if [ "$rhel6_test" == "0" ]
				then
					/var/www/html/rhel3-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
				else
					/var/www/html/rhel2-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
				fi
			fi
		else
			rhel66=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
			if [ "$rhel66" == "0" ]
			then
				rhel6efi=`echo $os | grep EFI > /dev/null 2>&1 ; echo $?`
				if [ "$rhel6efi" == "0" ]
				then
					/var/www/html/rhel6.exp $hostip $iMM-$num $test $os $vars 10 $ks_ver
				else
					/var/www/html/asu64 set BootOrder.BootOrder "PXE Network=CD/DVD Rom=Floppy Disk" --host $iMM
					/var/www/html/rhel6.exp $hostip $iMM-$num $test $os $vars 10 $ks_ver
				fi
			else
				/var/www/html/asu64 set BootOrder.BootOrder "PXE Network=CD/DVD Rom=Floppy Disk" --host $iMM
				/var/www/html/rhel.exp $hostip $iMM-$num $test $os $vars 10 $ks_ver
			fi
		fi
	fi
fi
if [ "$sles" == "0" ]
then
        #echo "SLES"
	py_var=`echo $test | grep \.[Pp][Yy] > /dev/null 2>&1 ; echo $?`
	if [ "$py_var" == "0" ]
	then
		if [ "$iMM" == "10.10.253.21" ] || [ "$iMM" == "10.10.52.91" ] || [ "$iMM" == "10.10.253.31" ]
		then
			/var/www/html/sles2-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
		else
			/var/www/html/sles2-new.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
		fi
	else
		/var/www/html/sles.exp $hostip $iMM-$num $test $os $vars $timeout_val $ks_ver
	fi
fi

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
	echo "Check $current_time against $complete_time"
	if [ "$current_time" -ge "$complete_time" ]
	then
		# Test Timed out - Do this
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $iMM<br>" >> $status
		echo "TIMED OUT -- $test $os $iMM"
		echo "TIMED OUT -- $test $os $iMM<br>" >> $status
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
		mv -f $status $tcomplete
		exit
	else
		# Test has not timed out yet, keep waiting
		sleep 25s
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
exit
