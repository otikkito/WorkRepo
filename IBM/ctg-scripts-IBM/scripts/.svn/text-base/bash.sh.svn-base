#!/bin/bash
clear
echo -e '\E[30;32m'"\033[1m          |||||||||||||||||||||||||||||||||||||||||\033[0m"
echo -e '\E[30;32m'"\033[1m          ||                                     ||\033[0m"
echo -e '\E[30;32m'"\033[1m          ||            Welcome!!                ||\033[0m"
echo -e '\E[30;32m'"\033[1m          ||     BIOS Lab Power Cycler!!         ||\033[0m"
echo -e '\E[30;32m'"\033[1m          ||                                     ||\033[0m"
echo -e '\E[30;32m'"\033[1m          |||||||||||||||||||||||||||||||||||||||||\033[0m"

IP="replace_me1"
PORT="replace_me2"
run_length="replace_me3"
amm_ip=""
status2="/root/status.txt"
HILITE="\033[1m"
NORMAL="\033[0m"
GREEN="\033[1;32m"
time="1s"
limit="5"

# Setup Qtester info
iMM="$1"
num="$2"
os="$3"
vars="$4"
test="PowerCycle-iMM"


# Check Qtester Connection
qping=`ping 10.10.201.110 -c 1 > /dev/null 2>&1`
if [ "$qping" == "1" ]
then
	if [ -f /root/x.sh ]
	then
		chvt 7
	else
		chvt 1
	fi
	echo "Qtester cannot be pinged!."
	echo "Qtester cannot be pinged!.<br>" >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
	wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
	/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
	exit 1
fi
sleep 10s
mkdir -p /media/nfs3
mount 10.10.201.110:/ /media/nfs3


# Check that our IP Addresses entered above can be pinged
echo -n "Checking that APC $IP can be pinged. . "
echo "Checking that APC $IP can be pinged. . " >> $status
apc_check=`ping $IP -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$apc_check" == "1" ]
then
	if [ -f /root/x.sh ]
	then
		chvt 7
	else
		chvt 1
	fi
	echo "APC IP $IP cannot be pinged! Please re-start this script and ensure the IP entered is correct and up."
	echo "<br>APC IP $IP cannot be pinged! Please re-start this script and ensure the IP entered is correct and up.<br>" >> $status
    echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
    echo "TEST FAILED -- $test $os $iMM"
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
	wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
	/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
	exit 1
fi
echo "done"
echo "done<br>" >> $status


## Check that the NFS mount is good, if RHEL6 is being used
rhel6check=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
if [ "$rhel6check" == "0" ]
then
nfscheck1=`stat -f -L -c %T /media/nfs3 | grep nfs > /dev/null 2>&1 ; echo $?`
if [ "$nfscheck1" == "0" ]
then
	echo "NFS Check 1 passed. ."
else
	## Not an nfs mount, let's keep trying
	while [ "$nfscheck1" -ne "0" ]
	do
		echo "waiting 5 secs, then retry NFS mount . ."
		sleep 5s
		mount 10.10.201.110:/ /media/nfs3
		## Check that the NFS mount is good
		nfscheck1=`stat -f -L -c %T /media/nfs3 | grep nfs > /dev/null 2>&1 ; echo $?`
	done
fi

## Now check that we can read a file on the NFS mount
nfscheck2=`head -n 1 /media/nfs3/test.txt | grep yes > /dev/null 2>&1 ; echo $?`
if [ "$nfscheck2" == "0" ]
then
	echo "NFS Check 2 passed, moving along. ."
else
	echo "NFS Mount issue! We'll retry until things work. ."
	while [ "$nfscheck2" -ne "0" ]
	do
		umount /media/nfs3
		/etc/init.d/network restart
		sleep 10s
		mount 10.10.201.110:/ /media/nfs3
		nfscheck2=`head -n 1 /media/nfs3/test.txt | grep yes > /dev/null 2>&1 ; echo $?`
	done
fi
fi

#  Define our status files
status="/media/nfs3/var/www/html/status/$test-$iMM-$num-$os.html"		# Current status of the running test
tcomplete="/media/nfs3/var/www/html/complete/$test-$iMM-$num-$os.html"	# Complete status of individual test
complete="/media/nfs3/var/www/html/complete/$iMM-complete.html"		# Complete queue status to view overall log

MACHINE="snmp_uefi"
HOST=`ifconfig | grep inet\ addr | head -n1 | awk '{print $2}'`
HOSTNAME=`echo ${HOST:5:13}`

status_file="/logs/$MACHINE-$HOSTNAME-status.txt"
loop_file="/logs/$MACHINE-$HOSTNAME-loops.txt"
initial_dmi="/logs/$MACHINE-$HOSTNAME-initial.dmi"
current_dmi="/logs/$MACHINE-$HOSTNAME-current.dmi"

## Check how long the system took to boot

time_file="/tmp/last_boot.txt"
last_boot=`head -n 1 $time_file`
too_long="2400"
current_boot=`date +%s`

time_diff=$(( $current_boot - $last_boot ))

if [ "$time_diff" -gt "$too_long" ]
then
	if [ -f /root/x.sh ]
	then
		chvt 7
	else
		chvt 1
	fi
	overtime=$(( $time_diff / 60 ))
	lasttimeboot=`date -d @$last_boot`
	echo "System took more than 40 minutes to boot, fail!"
	echo "System took $overtime minutes to boot. Test failed!<br>" >> $status
	echo "Last boot occurred at $lasttimeboot<br>" >> $status
	echo "Current boot time: `date`<br>" >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
	wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
	/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
	exit 1
else
	undertime=$(( $time_diff / 60 ))
	echo "Boot time check passed, system took $undertime minutes to boot. ."
	echo "Boot time check passed, system took $undertime minutes to boot. .<br>" >> $status
fi

### Mark system as being used by Qtester
cat /root/message.txt > /dev/tty4
echo -n "       Test: PowerCycle-iMM" > /dev/tty4
echo "	Vars: $vars" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "" > /dev/tty4
echo "################################################################################" > /dev/tty4
chvt 4



echo -n "Mounting logs folder. . "
# Check that logs folder exists. If not, create it
if [ ! -d /logs ]
then
	mkdir /logs > /dev/null 2>&1
fi
mount 10.10.1.1:/data/logs /logs
sleep 2
echo "done"
number=5
echo -en "${HILITE}Waiting for filesystems to stabilize${NORMAL}"
COUNTER=0
while [ $COUNTER -lt $number ];
	do
		sleep $time
		echo -en "${GREEN}.${NORMAL}"
		COUNTER=$((COUNTER+1))
	done
echo "done"

# Setup .bashrc
echo -n "Writing .bashrc. . "
echo "source /etc/bashrc" > /root/.bashrc
echo "setterm -blank 0" >> /root/.bashrc
# echo "service ipmi start" >> /root/.bashrc
echo "var=\`tty | grep tty1 > /dev/null 2>&1 ; echo \$?\`" >> /root/.bashrc
echo "if [ \"\$var\" == \"0\" ]" >> /root/.bashrc
echo "then" >> /root/.bashrc
echo "sh /root/bash.sh $iMM $num $os $vars" >> /root/.bashrc
echo "else" >> /root/.bashrc
echo "echo \"Not running commands on \`tty\`\"" >> /root/.bashrc
echo "fi" >> /root/.bashrc
echo "done"

if [ ! -e /tmp/pcycle ]
then		# If pcycle has not been started, do this
	#echo "Setting up A/C cycle. ."

	# Start of main script
	loops=`cat $loop_file | wc -l`
	start_time=`date +'%s'`
	complete_time=`date -d "+$run_length hours" +"%s"`
	echo "Loop #$loops started at: `date` for duration: $run_length hrs"
	echo "<font color=blue>Loop #$loops started at: `date` for duration: $run_length hrs<br></font>" >> $status
	echo "duration: $vars" > /tmp/pcycle
	echo "start_time $start_time" >> /tmp/pcycle
	echo "complete_time $complete_time" >> /tmp/pcycle
	echo "We ran again" > /tmp/hasrun
	echo -n "Grabbing pcycle files. . "
	echo "Grabbing Pcycle files. .<br>" >> $status
	wget http://10.10.201.110/cdc_interface.sh  > /dev/null 2>&1
	wget http://10.10.201.110/sel.exp  > /dev/null 2>&1
	wget http://10.10.201.110/sel_clear.exp  > /dev/null 2>&1
	chmod a+x *.exp  > /dev/null 2>&1
	echo "done"
	echo -n "Starting IPMI Drivers. . "
	echo "Starting IPMI Drivers. . " >> $status
	ipmi_check=`/etc/init.d/ipmi start > /root/ipmi.txt 2>&1 ; echo $?`
	if [ "$ipmi_check" == "1" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "----------------------------------------"
		echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
		echo "----------------------------------------"
		echo "Failed to start IPMI Drivers. Test Failed."
		echo "Failed to start IPMI Drivers. Test Failed." >> $status
		cat /root/ipmi.txt
		echo "<br><pre><font color=red>" >> $status
		cat /root/ipmi.txt >> $status
		echo "</pre></font>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	echo "done"
	echo "done<br>" >> $status

	# Check that ABR isn't triggered
	echo -n "Checking ABR Status using IPMI ABR raw command. ."
	echo "Checking ABR Status using IPMI ABR raw command. . " >> $status
	abr_var=`ipmitool raw 0x3a 0x1c 0x02 | grep 01 > /dev/null 2>&1 ; echo $?`
	if [ "$abr_var" == "0" ]
	then
		## If this is 0 then ABR has already been triggered and we must fail the test
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "IPMI raw ABR command check failed with 01 returned. ."
		echo "<br>IPMI raw ABR command check failed with 01 returned. .<br>" >> $status
	        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	echo "done"
	echo "done<br>" >> $status

    # Check the system LEDs on light path
    echo -n "Checking if any LEDs are on. ."
    echo "Checking if any LEDs are on. ." >> $status
    c="ipmitool raw 0x3a 0xc0 0x00 "
    for i in `cat leds.txt | awk -F \' '{print $4}'`
    do
        sensor=`cat leds.txt | grep $i | awk -F \' '{print $2}'`
        echo -n "Checking LED $sensor. . "
        cmd=`$c $i > /dev/null 2>&1 ; echo $?`
        if [ "$cmd" == "1" ]
        then
            echo "$sensor not found. ."
        else
            led_check=`$c $i | awk '{print $2}' | grep 00 > /dev/null 2>&1 ; echo $?`
            if [ "$led_check" -ne "0" ]
            then
                echo "LED $sensor is turned on. Failed!"
            	if [ -f /root/x.sh ]
            	then
            		chvt 7
            	else
            		chvt 1
            	fi
            	echo "LED detected on LPD. Test Failed. ."
            	echo "<br>LED detected on LPD. Test Failed. .<br>" >> $status
                echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
            	echo "TEST COMPLETED -- $test $os $iMM"
                echo "TEST FAILED -- $test $os $iMM"
            	cat $status >> $complete
            	mv -f $status $tcomplete
            	rm -f /root/.bashrc
            	rm -f /root/bash.sh
            	wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
            	wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
            	/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
            	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
            	exit 1
            else
                echo "done"
            fi
        fi
    done
    echo "done"
    echo "done<br>" >> $status

	echo -n "Time to collect our initial DMI info. . "
	echo "Time to collect our initial DMI info. . " >> $status
	dmidecode | grep -i -v table | grep -i -v wake-up | grep -v -i "entry point" > $initial_dmi
	# ipmitool fru > /root/fru.txt
	echo "done"
	echo "done<br>" >> $status


	echo -n "Testing USB over LAN interface. . "
	echo "Testing USB over LAN interface. . " >> $status
	sh /root/cdc_interface.sh > /root/usb0.txt 2>&1
	imm_ip=$(cat /root/usb0.txt | grep "ping 169.254.95" | awk '{print $2}')
	check_ip=`echo $imm_ip | grep 169 > /dev/null 2>&1 ; echo $?`
	if [ "$check_ip" == "1" ]
	then
		imm_ip="169.254.95.118"
	fi

    echo "Found IP $imm_ip" >> $status
	ping_imm=`ping $imm_ip -c 1 > /dev/null 2>&1 ; echo $?`
	if [ "$ping_imm" == "1" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Failed to ping iMM over USB."
		echo "Failed to ping iMM over USB.<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	node2_check=`cat /root/usb0.txt | grep "ping 169.254.96" > /dev/null 2>&1 ; echo $?`
	if [ "$node2_check" == "0" ]
	then
		echo -n "2node detected, checking USB over LAN on node2 . ."
		echo "2node detected, checking USB over LAN on node2 . ." >> $status
		2n_ip=`cat /root/usb0.txt | grep "ping 169.254.96" | awk '{print $2}'`
		check_ip2=`echo $2n_ip | grep 169 > /dev/null 2>&1 ; echo $?`
		if [ "$check_ip2" == "1" ]
		then
			2n_ip="169.254.96.118"
		fi
		2n_ip=`echo $2n_ip | tr -d "\n"`
        echo -n "Found IP $2n_ip"
        echo " Found IP $2n_ip" >> $status
		ping_imm2=`ping $2n_ip -c 1 > /dev/null 2>&1 ; echo $?`
		if [ "$ping_imm2" == "1" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Failed to ping iMM over USB on node2."
			echo "Failed to ping iMM over USB on node2.<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
			echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
			echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
	fi

	# Check that telnet and http are up
	test80=`nmap -p 80 $imm_ip | grep 80 | grep open >/dev/null 2>&1; echo $?`
	if [ "$test80" -ne "0" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Failed. HTTP on $imm_ip isn't available."
		echo "Failed. HTTP on $imm_ip isn't available.<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	test23=`nmap -p 23 $imm_ip | grep 23 | grep open >/dev/null 2>&1; echo $?`
	if [ "$test23" -ne "0" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Failed. Telnet on $imm_ip isn't available."
		echo "Failed. Telnet on $imm_ip isn't available.<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	# End telnet/web check

	echo "done"
	echo "done<br>" >> $status

	echo -n "Checking CEL Log. . "
	echo "Checking CEL Log. . " >> $status
	/root/sel.exp $imm_ip > /root/sel.txt
	cel_check=`cat /root/sel.txt | grep -v "Redundancy Lost" | awk '{print $2}' | grep "E" > /dev/null 2>&1 ; echo $?`
	if [ "$cel_check" == "0" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Error detected in the CEL:"
		echo "Error detected in the CEL:<br>" >> $status
		echo "----------------------------------------"
		echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
		echo "----------------------------------------"
		cat /root/sel.txt
		echo "<br><pre><font color=red>" >> $status
		cat /root/sel.txt >> $status
		echo "</pre></font>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	echo "done"
	echo "done<br>" >> $status

	echo -n "Checking SEL Log. . "
	echo "Checking SEL Log. . " >> $status
	sel_check=`ipmitool sel list | grep -v Power | grep -v "#0xb5" | grep -v "#0xb6" | grep -v "#0x01" | grep -v "0x73" | grep -v "#0x02" | grep -v "#0x90" | grep -v "#0x0b" | grep -v "#0x3c" | grep -v "#0x56" | grep -v "#0x92" | grep -v "#0xe2" | grep -v "#0x3b" | grep -v "#0x21" | grep -v "#0x23" | grep -v "#0x15" | grep -v "#0x16" | grep -v "#0xf1" | grep -v "#0xbb" | grep -v "#0xbe" | grep -v "#0x6d" | grep -i -v memory > /dev/null 2>&1 ; echo $?`
	if [ "$sel_check" == "0" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Error detected in SEL:"
		echo "Error detected in SEL:<br>" >> $status
		echo "----------------------------------------"
		echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
		echo "----------------------------------------"
		ipmitool sel list | grep -v Power | grep -v "#0xb5" | grep -v "#0xb6" | grep -v "#0x01" | grep -v "#0x73" | grep -v "#0x02" | grep -v "#0x90" | grep -v "#0x0b" | grep -v "#0x3c" | grep -v "#0x56" | grep -v "#0x92" | grep -v "#0xe2" | grep -v "#0x3b" | grep -v "#0x21" | grep -v "#0x23" | grep -v "#0x15" | grep -v "#0x16" | grep -v "#0xf1" | grep -v "#0xbb" | grep -v "#0xbe" | grep -v "#0x6d" | grep -i -v memory > /root/sel_error.txt
		cat /root/sel_error.txt
		echo "<br><pre><font color=red>" >> $status
		cat /root/sel_error.txt >> $status
		echo "</pre></font>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST FAILED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
		exit 1
	fi
	echo "done"
	echo "done<br>" >> $status
	rhel6_check=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
	if [ "$rhel6_check" == "0" ]
	then
		echo -n "Pausing for 3m for RHEL6 so SDR's can settle down. . "
		echo -n "Pausing for 3m for RHEL6 so SDR's can settle down. . " >> $status
		sleep 3m
		echo "done"
		echo "done<br>" >> $status
	else
		echo -n "Pausing for 3m so SDR's can settle down. . "
		echo -n "Pausing for 3m so SDR's can settle down. . " >> $status
		sleep 3m
		echo "done"
		echo "done<br>" >> $status
	fi
	echo -n "Storing SDR sensor readings. . "
	echo "Storing SDR sensor readings. . " >> $status
	ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr.txt
	# Check how many lines are in the file
	lines=`cat /root/sdr.txt | wc -l`
	while [ "$lines" -lt "10" ]
	do
		# This part is for re-sending IPMI command
		echo "SDR file not complete. Waiting 15s before re-trying. ."
		echo "SDR file not complete. Waiting 15s before re-trying. .<br>" >> $status
		sleep 15s
		ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr.txt
		lines=`cat /root/sdr.txt | wc -l`
	done
	# Move on now that we know there's something in the file
	retry_check=`cat /root/sdr.txt | grep -i "Not Readable\|no reading" > /dev/null 2>&1 ; echo $?`
	if [ "$retry_check" == "0" ]
	then
		# If this is 0, we need to pause for a few seconds and retry
		echo "IPMI command failed. Waiting 15s before re-trying. ."
		echo "IPMI command failed. Waiting 15s before re-trying. .<br>" >> $status
		sleep 15s
		ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr.txt

	fi
	sleep 10s
	sync
	sleep 10s
	sync
	while [ ! -s /root/sdr.txt ]
	do
		echo "SDR file empty. Re-creating it. ."
		echo "SDR file empty. Re-creating it. .<br>" >> $status
		ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr.txt
	done
	echo "done"
	echo "done<br>" >> $status

	echo "Storing current time . ."
	echo "Storing current time . .<br>" >> $status
	date +%s > /tmp/last_boot.txt

	echo -n "Clearing logs. . "
	echo "Clearing logs. . " >> $status
	/root/sel_clear.exp $imm_ip > /dev/null 2>&1
	/root/amm_sel_clear.exp $amm_ip > /dev/null 2>&1
	ipmitool sel clear > /dev/null 2>&1
	echo "done"
	echo "done<br>" >> $status

	echo "Cycle #$loops starting now. ."
	echo "<font color=green>Cycle #$loops starting now. .</font><br>" >> $status

	echo "TEST STARTED -- $test $os $iMM" >> $loop_file
#	echo "TEST RUNNING -- $test $os $iMM" >> $status
	sleep 2s
	for i in 10 9 8 7 6 5 4 3 2 1; do
		echo "$i seconds until pcycle"
		sleep 1
	done
	snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6


else	# Do this section if pcycle has already been run
	duration=`cat /tmp/pcycle | head -n 1 | awk '{print $2}'`
	start_time=`cat /tmp/pcycle | head -n 2 | tail -n 1 | awk '{print $2}'`
	complete_time=`cat /tmp/pcycle | tail -n 1 | awk '{print $2}'`
	current_time=`date +'%s'`
	loops=`cat $loop_file | wc -l`
	echo "Loop #$loops started at: `date` for duration: $run_length hrs"
	echo "Loop #$loops started at: `date` for duration: $run_length hrs<br>" >> $status
		# Now compare our start time to our current time
	if [ "$current_time" -ge "$complete_time" ]
	then
		if [ -f /root/x.sh ]
		then
			chvt 7
		else
			chvt 1
		fi
		echo "Pcycle duration completed after $loops loops with no issues."
		echo "Pcycle duration completed after $loops loops with no issues.<br>" >> $status
		echo "Changing boot order back to default. ."
		echo "Changing boot order back to default. .<br>" >> $status
		/root/asu64 set BootOrder.BootOrder \"CD/DVD Rom=Floppy Disk=Hard Disk 0=PXE Network\"
		echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
	        echo "TEST PASSED<br>" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST PASSED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
		rm -f /root/bash.sh
		wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
		wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
		/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
		rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
	else
		echo -n "Checking DMI Data. . "
		echo "Checking DMI Data. . " >> $status

		dmidecode | grep -i -v table | grep -i -v wake-up | grep -v -i "entry point" > $current_dmi
		var=`diff $initial_dmi $current_dmi > /dev/null 2>&1; echo $?`
		if [ "$var" == "1" ]; then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Error detected in DMI Data:"
			echo "Error detected in DMI Data:<br>" >> $status
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			diff $initial_dmi $current_dmi > /root/error.txt
			echo "Entire details are in /root/error.txt"
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
			cat /root/error.txt
			echo "<br><pre><font color=red>" >> $status
			cat /root/error.txt >> $status
			echo "</pre></font>" >> $status
		        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

#		echo "Checking FRU Data. . "
#		ipmitool fru > /root/fru2.txt
#		fru_check=`diff /root/fru.txt /root/fru2.txt > /dev/null 2>&1; echo $?`
#		if [ "$fru_check" == "1" ]
#		then
#			echo "Error detected in FRU Data:"
#			echo "----------------------------------------"
#			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
#			echo "----------------------------------------"
#			diff /root/fru.txt /root/fru2.txt > /root/error.txt
#			cat /root/error.txt
#			echo "Entire details are in /root/error.txt"
#			echo "TEST COMPLETED -- $test $os $iMM" >> $status
#			cat /root/error.txt >> $status
#		        echo "TEST FAILED -- After $loops loops $test $os $iMM" >> $status
#			echo "TEST COMPLETED -- $test $os $iMM"
#		        echo "TEST FAILED -- $test $os $iMM"
#			cat $status >> $complete
#			mv -f $status $tcomplete
#			rm -f /root/.bashrc
#			exit 1
#		fi
#		echo "done"
		echo -n "Starting IPMI Drivers. . "
		echo "Starting IPMI Drivers. . " >> $status
		ipmi_check=`/etc/init.d/ipmi start > /dev/null 2>&1 ; echo $?`
		if [ "$ipmi_check" == "1" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			echo "Failed to start IPMI Drivers. Test Failed."
			cat /root/ipmi.txt
			echo "<br><pre><font color=red>" >> $status
			cat /root/ipmi.txt >> $status
			echo "</pre></font>" >> $status
		        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

		# Check that ABR isn't triggered
		echo -n "Checking ABR Status using IPMI ABR raw command. ."
		echo "Checking ABR Status using IPMI ABR raw command. . " >> $status
		abr_var=`ipmitool raw 0x3a 0x1c 0x02 | grep 01 > /dev/null 2>&1 ; echo $?`
		if [ "$abr_var" == "0" ]
		then
			## If this is 0 then ABR has already been triggered and we must fail the test
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "IPMI raw ABR command check failed with 01 returned. ."
			echo "<br>IPMI raw ABR command check failed with 01 returned. .<br>" >> $status
		        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

        # Check the system LEDs on light path
        echo -n "Checking if any LEDs are on. ."
        echo "Checking if any LEDs are on. ." >> $status
        c="ipmitool raw 0x3a 0xc0 0x00 "
        for i in `cat leds.txt | awk -F \' '{print $4}'`
        do
            sensor=`cat leds.txt | grep $i | awk -F \' '{print $2}'`
            echo -n "Checking LED $sensor. . "
            cmd=`$c $i > /dev/null 2>&1 ; echo $?`
            if [ "$cmd" == "1" ]
            then
                echo "$sensor not found. ."
            else
                led_check=`$c $i | awk '{print $2}' | grep 00 > /dev/null 2>&1 ; echo $?`
                if [ "$led_check" -ne "0" ]
                then
                    echo "LED $sensor is turned on. Failed!"
                	if [ -f /root/x.sh ]
                	then
                		chvt 7
                	else
                		chvt 1
                	fi
                	echo "LED detected on LPD. Test Failed. ."
                	echo "<br>LED detected on LPD. Test Failed. .<br>" >> $status
                    echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
                	echo "TEST COMPLETED -- $test $os $iMM"
                    echo "TEST FAILED -- $test $os $iMM"
                	cat $status >> $complete
                	mv -f $status $tcomplete
                	rm -f /root/.bashrc
                	rm -f /root/bash.sh
                	wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
                	wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
                	/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
                	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
                	exit 1
                else
                    echo "done"
                fi
            fi
        done
        echo "done"
        echo "done<br>" >> $status

		echo -n "Checking USB over LAN. . "
		echo "Checking USB over LAN. . " >> $status
		sh /root/cdc_interface.sh > /root/usb0.txt 2>&1
		imm_ip=`cat /root/usb0.txt | grep "ping the IMM at" | awk '{print $7}' | tail -n 1`
		check_ip=`echo $imm_ip | grep 169 > /dev/null 2>&1 ; echo $?`
		if [ "$check_ip" == "1" ]
		then
			imm_ip="169.254.95.118"
		fi
		imm_ip=`echo $imm_ip | tr -d "\n"`
		ping_imm=`ping $imm_ip -c 1 > /dev/null 2>&1 ; echo $?`
		if [ "$ping_imm" == "1" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Cannot ping iMM USB Interface."
			echo "Cannot ping iMM USB Interface.<br>" >> $status
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
		        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		node2_check=`cat /root/usb0.txt | grep "ping 169.254.96" > /dev/null 2>&1 ; echo $?`
		if [ "$node2_check" == "0" ]
		then
			echo -n "2node detected, checking USB over LAN on node2 . ."
			echo "2node detected, checking USB over LAN on node2 . ." >> $status
			2n_ip=`cat /root/usb0.txt | grep "ping 169.254.96" | awk '{print $2}'`
			check_ip2=`echo $2n_ip | grep 169 > /dev/null 2>&1 ; echo $?`
			if [ "$check_ip2" == "1" ]
			then
				2n_ip="169.254.96.118"
			fi
			2n_ip=`echo $2n_ip | tr -d "\n"`
			ping_imm2=`ping $2n_ip -c 1 > /dev/null 2>&1 ; echo $?`
			if [ "$ping_imm2" == "1" ]
			then
				if [ -f /root/x.sh ]
				then
					chvt 7
				else
					chvt 1
				fi
				echo "Failed to ping iMM over USB on node2."
				echo "Failed to ping iMM over USB on node2.<br>" >> $status
				echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
				echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
				echo "TEST COMPLETED -- $test $os $iMM"
				echo "TEST FAILED -- $test $os $iMM"
				cat $status >> $complete
				mv -f $status $tcomplete
				rm -f /root/.bashrc
				rm -f /root/bash.sh
				wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
				wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
				/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
				rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
				exit 1
			fi
		fi

		# Check that telnet and http are up
		test80=`nmap -p 80 $imm_ip | grep 80 | grep open >/dev/null 2>&1; echo $?`
		if [ "$test80" -ne "0" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Failed. HTTP on $imm_ip isn't available."
			echo "Failed. HTTP on $imm_ip isn't available.<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
		        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root
			wget http://10.10.201.110/asu64 --directory-prefix=/root
			/root/asu64 batch /root/pxe_defaults.txt
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		test23=`nmap -p 23 $imm_ip | grep 23 | grep open >/dev/null 2>&1; echo $?`
		if [ "$test23" -ne "0" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Failed. Telnet on $imm_ip isn't available."
			echo "Failed. Telnet on $imm_ip isn't available.<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
		        echo "TEST FAILED -- After 1 loop $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		# End telnet/web check

		echo "done"
		echo "done<br>" >> $status

		echo -n "Checking CEL Log. . "
		echo "Checking CEL Log. . " >> $status
		/root/sel.exp $imm_ip > /root/sel.txt
		cel_check=`cat /root/sel.txt | grep -v "Redundancy Lost" | awk '{print $2}' | grep "E" > /dev/null 2>&1 ; echo $?`
		if [ "$cel_check" == "0" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Error detected in the CEL:"
			echo "Error detected in the CEL:<br>" >> $status
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			cat /root/sel.txt
			echo "<br><pre><font color=red>" >> $status
			cat /root/sel.txt >> $status
			echo "</pre></font>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
			echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
			echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

		echo -n "Checking SEL Log. . "
		echo "Checking SEL Log. . " >> $status
		sel_check=`ipmitool sel list | grep -v Power | grep -v "#0xb5" | grep -v "#0xb6" | grep -v "#0x01" | grep -v "0x73" | grep -v "#0x02" | grep -v "#0x90" | grep -v "#0x0b" | grep -v "#0x3c" | grep -v "#0x56" | grep -v "#0x92" | grep -v "#0xe2" | grep -v "#0x3b" | grep -v "#0x21" | grep -v "#0x23" | grep -v "#0x15" | grep -v "#0x16" | grep -v "#0xf1" | grep -v "#0xbb" | grep -v "#0xbe" | grep -v "#0x6d" | grep -i -v memory > /dev/null 2>&1 ; echo $?`
		if [ "$sel_check" == "0" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Error detected in SEL:"
			echo "Error detected in SEL:<br>" >> $status
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			ipmitool sel list | grep -v Power | grep -v "#0xb5" | grep -v "#0xb6" | grep -v "#0x01" | grep -v "#0x73" | grep -v "#0x02" | grep -v "#0x90" | grep -v "#0x0b" | grep -v "#0x3c" | grep -v "#0x56" | grep -v "#0x92" | grep -v "#0xe2" | grep -v "#0x3b" | grep -v "#0x21" | grep -v "#0x23" | grep -v "#0x15" | grep -v "#0x16" | grep -v "#0xf1" | grep -v "#0xbb" | grep -v "#0xbe" | grep -v "#0x6d" | grep -i -v memory > /root/sel_error.txt
			cat /root/sel_error.txt
			echo "<br><pre><font color=red>" >> $status
			cat /root/sel_error.txt >> $status
			echo "</pre></font>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
			echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
			echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

		rhel6_check=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
		if [ "$rhel6_check" == "0" ]
		then
			echo -n "Pausing for 3m for RHEL6 so SDR's can settle down. . "
			echo -n "Pausing for 3m for RHEL6 so SDR's can settle down. . " >> $status
			sleep 3m
			echo "done"
			echo "done<br>" >> $status
		else
			echo -n "Pausing for 3m so SDR's can settle down. . "
			echo -n "Pausing for 3m so SDR's can settle down. . " >> $status
			sleep 3m
			echo "done"
			echo "done<br>" >> $status
		fi

		echo -n "Checking SDR's. . "
		echo "Checking SDR's. . " >> $status
		ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr2.txt
		lines2=`cat /root/sdr2.txt | wc -l`
		while [ "$lines2" -lt "10" ]
		do
			# This part is for re-sending IPMI command
			echo "SDR file not complete. Waiting 15s before re-trying. ."
			echo "SDR file not complete. Waiting 15s before re-trying. .<br>" >> $status
			sleep 15s
			ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr2.txt
			lines2=`cat /root/sdr2.txt | wc -l`
		done
		retry2_check=`cat /root/sdr2.txt | grep -i "Not Readable\|no reading" > /dev/null 2>&1 ; echo $?`
		while [ "$retry2_check" == "0" ]
		do
			# This means we need to wait and retry the IPMI command
			echo "IPMI command failed. Waiting 15s before re-trying. ."
			echo "IPMI command failed. Waiting 15s before re-trying. .<br>" >> $status
			sleep 15s
			ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr2.txt
			retry2_check=`cat /root/sdr2.txt | grep "Not Readable" > /dev/null 2>&1 ; echo $?`
		done
		sleep 10s
		sync
		sleep 10s
		sync
		while [ ! -s /root/sdr2.txt ]
		do
			echo "SDR file empty. Re-creating it. ."
			echo "SDR file empty. Re-creating it. .<br>" >> $status
			ipmitool sdr | grep -v "Ambient Temp" | grep -v " Tach" | grep -v "SEL Fullness" | grep -v "Avg Power" | grep -i -v "watts" | grep -i -v Volts | grep -v "Not Read" | grep -v "Altitude" | grep -v "Temp" | grep -v "EPOW" | grep -v -i "MemSpareLane" | grep -v "FG [0-9]PS" > /root/sdr2.txt
		done
		sdr_check=`diff /root/sdr.txt /root/sdr2.txt > /dev/null 2>&1 ; echo $?`
		if [ "$sdr_check" == "1" ]
		then
			if [ -f /root/x.sh ]
			then
				chvt 7
			else
				chvt 1
			fi
			echo "Error detected in SDR:"
			echo "Error detected in SDR:<br>" >> $status
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			diff /root/sdr.txt /root/sdr2.txt
			echo "<br><pre><font color=red>" >> $status
			diff /root/sdr.txt /root/sdr2.txt >> $status
			echo "</pre></font>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM<br>" >> $status
			echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
			echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
			rm -f /root/bash.sh
			wget http://10.10.201.110/pxe_defaults.txt --directory-prefix=/root > /dev/null 2>&1
			wget http://10.10.201.110/asu64 --directory-prefix=/root > /dev/null 2>&1
			/root/asu64 batch /root/pxe_defaults.txt > /dev/null 2>&1
			rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power*
			exit 1
		fi
		echo "done"
		echo "done<br>" >> $status

		echo "Storing current time . ."
		echo "Storing current time . .<br>" >> $status
		date +%s > /tmp/last_boot.txt

		echo -n "Clearing logs. . "
		echo "Clearing logs. . " >> $status
		/root/sel_clear.exp $imm_ip > /dev/null 2>&1
		/root/amm_sel_clear.exp $amm_ip > /dev/null 2>&1
		ipmitool sel clear > /dev/null 2>&1
		echo "done"
		echo "done<br>" >> $status

		echo "Cycle #$loops starting now. ."
		echo "Cycle #$loops starting now. .<br>" >> $status
		echo "TEST Started -- $test $os $iMM" >> $loop_file
		for i in 10 9 8 7 6 5 4 3 2 1; do
		echo "$i seconds until Pcycle"
		sleep 1
		done
		echo "A/C Cycle now in progress......"
		echo "<font color=green>Loop #$loops cycling now. .<br></font>" >> $status
                sleep 2
                ac_command=`snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6 > /dev/null 2>&1 ; echo $?`
                while [ "$ac_command" -ne "0" ]
                do
                    echo "Last SNMP command failed. Retrying in infinite loop. ."
                    sleep 5s
                    ac_command=`snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6 > /dev/null 2>&1 ; echo $?`
                done
	fi
fi
