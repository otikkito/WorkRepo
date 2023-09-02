#!/bin/bash

iMM="$1"
slot="$2"
test="$3"
hostip="$4"
vars="$5"
amm="$iMM-$slot"

### Testing SVN

# Turn on locator LED
/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
echo "on" > /var/www/html/queue/$amm-locator.txt

# Pull the OS version from our DB
os=`mysql -E automated -e "SELECT * FROM queue WHERE ip = '$iMM' AND test = '$test' ORDER BY num LIMIT 1" | grep "os:" | awk '{print $2}'`
os=`echo $os | tr -d "\n"`

# Define our status files
test_var=`echo ${test//.bat/}`
test_var=`echo ${test_var//.sh/}`
test_var=`echo ${test_var//.py/}`
status="/web/status/$test_var-$amm-$os.txt"
tcomplete="/web/complete/$test_var-$amm-$os.txt"
complete="/web/complete/$amm-complete.txt"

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

echo "You are running $test OS: $os on $amm through ssh ip $hostip using these vars: $vars timeout: $timer"
echo "Run2 -- $now - Running: $test OS: $os On: $amm SSH ip: $hostip Vars: $vars Timeout: $timer" >> /var/log/run_test.log

win2k8=`echo $os | grep win2k8 > /dev/null 2>&1 ; echo $?`
win2k3=`echo $os | grep win2k3 > /dev/null 2>&1 ; echo $?`
rhel=`echo $os | grep rhel > /dev/null 2>&1 ; echo $?`
sles=`echo $os | grep sles > /dev/null 2>&1 ; echo $?`

if [ "$win2k8" == "0" ]
then
	echo "Win2k8"
	/var/www/html/win2k8.exp $hostip $amm $test $os $vars
fi
if [ "$win2k3" == "0" ]
then
        echo "Win2k3"
	/var/www/html/win2k3.exp $hostip $amm $test $os $vars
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
			/var/www/html/rhel42.exp $hostip $amm $test $os $vars
		else
			/var/www/html/rhel4.exp $hostip $amm $test $os $vars
		fi
	else
		py_var=`echo $test | grep \.[Pp][Yy] > /dev/null 2>&1 ; echo $?`
		if [ "$py_var" == "0" ]
		then
			/var/www/html/rhel2.exp $hostip $amm $test $os $vars
		else
			/var/www/html/rhel.exp $hostip $amm $test $os $vars
		fi
	fi
fi
if [ "$sles" == "0" ]
then
        echo "SLES"
	py_var=`echo $test | grep \.[Pp][Yy] > /dev/null 2>&1 ; echo $?`
	if [ "$py_var" == "0" ]
	then
		/var/www/html/sles2.exp $hostip $amm $test $os $vars
	else
		/var/www/html/sles.exp $hostip $amm $test $os $vars
	fi
fi

while [ ! -e "$tcomplete" ]
do
	# Turn on locator LED
	/var/www/html/amm-locator_on.exp $iMM $slot > /dev/null 2>&1
	echo "on" > /var/www/html/queue/$amm-locator.txt

	# Do this with test-set timer
	echo "TEST RUNNING -- Waiting for $tcomplete to complete. ."
	current_time=`date +'%s'`

		# Now compare our start time to our current time
	echo "Check $current_time against $complete_time"
	if [ "$current_time" -ge "$complete_time" ]
	then
		# Test Timed out - Do this
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $amm"
		echo "TEST COMPLETED at `date '+%m/%d/%Y_%H:%M:%S'` -- $test $os $amm" >> $status
		echo "TIMED OUT -- $test $os $amm"
		echo "TIMED OUT -- $test $os $amm" >> $status
		# Turn off locator LED
		/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
		rm -f /var/www/html/queue/$amm-locator.txt
		# Cleanup on ailse 7
		cat $status >> $complete
		mv -f $status $tcomplete
		exit
	else
		# Test has not timed out yet, keep waiting
		sleep 1m
	fi
done


# Turn off locator LED
/var/www/html/amm-locator_off.exp $iMM $slot > /dev/null 2>&1
rm -f /var/www/html/queue/$amm-locator.txt


# Clean up in case the test left anything behind
rm -f $status
