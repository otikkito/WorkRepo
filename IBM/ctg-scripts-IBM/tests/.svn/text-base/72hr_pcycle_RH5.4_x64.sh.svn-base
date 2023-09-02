#!/bin/bash

# Linux Power Cycle, takes one argument: duration

iMM="$1"
iMM=`echo ${iMM//-/ } | awk '{print $1}'`
num=`echo ${iMM//-/ } | awk '{print $2}'`
os="$2"
vars="$3"
test="72hr_pcycle_RH5.4_x64"

mkdir -p /media/nfs3
mount 10.10.201.110:/ /media/nfs3

#  Define our status files

status="/media/nfs3/var/www/html/status/$test-$iMM-$num-$os.txt"		# Current status of the running test
tcomplete="/media/nfs3/var/www/html/complete/$test-$iMM-$num-$os.txt"	# Complete status of individual test
complete="/media/nfs3/var/www/html/complete/$iMM-complete.txt"		# Complete queue status to view overall log

# Distro check
rhel_check=`cat /etc/issue | grep "Red Hat" > /dev/null 2>&1 ; echo $?`

		# Check to see if pcycle has been started or not
if [ ! -e /tmp/pcycle ]
then		# If pcycle has not been started, do this

	if [ ! -e /tmp/hasrun ]
		# This checks to see if the first A/C cycle has occured or not
	then
		# Begin A/C cycle setup
			echo "source /etc/bashrc" > /root/.bashrc
			echo "bash /root/$test.sh $1 $2 $3" >> /root/.bashrc
			echo "A/C cycle now so we can setup DMI data. ."
			echo "TEST STARTED -- $test $os $iMM" > $status
			echo "TEST STARTED -- $test $os $iMM" > /tmp/count
			echo "We ran" > /tmp/hasrun

				# Get mysql data for APC 
			dmicheck=`dmidecode | grep -i uefi > /dev/null 2>&1 ; echo $?`
			if [ "$dmicheck" == "0" ]
			then
				mysql -h 10.10.201.110 -u root -E automated -e "SELECT * FROM info WHERE ip = '$iMM' LIMIT 1" > /tmp/info.txt
			else
				mysql -h 10.10.201.110 -u root -E automated -e "SELECT * FROM info2 WHERE bmc_ip = '$iMM' LIMIT 1" > /tmp/info.txt
			fi
			IP=`cat /tmp/info.txt | grep apc_ip | awk '{print $2}'`
			PORT=`cat /tmp/info.txt | grep apc_port | awk '{print $2}'`
			MAC=`ifconfig | grep HWaddr | head -n1 | awk '{print $5}'`
			MAC2=`echo 01-${MAC//:/-} | tr "[:upper:]" "[:lower:]"`
			BIOS=`dmidecode | grep Version | head -n 1 | tr [A-Z] [a-z]`
			MT_STRING=`echo ${BIOS#*-[}`
			MACHINE=`echo ${MT_STRING:0:2}`
			HOST=`ifconfig | grep inet\ addr | head -n1 | awk '{print $2}'`
			HOSTNAME=`echo ${HOST:5:13}`
			mkdir /pxe
			mount 10.10.1.1:/tftpboot /pxe
			cp /boot/initrd-2.6.18-164.el5.img /pxe/pcycle/$MAC2-initrd.img
			cp /boot/vmlinuz-2.6.18-164.el5 /pxe/pcycle/$MAC2-vmlinuz
			chmod 644 /pxe/pcycle/$MAC2-initrd.img
			chmod 644 /pxe/pcycle/$MAC2-vmlinuz
			rm -f /pxe/pxelinux.cfg/$MAC2
			echo "default rhel5" > /pxe/pxelinux.cfg/$MAC2
			echo "prompt 1" >> /pxe/pxelinux.cfg/$MAC2
			echo "timeout 1" >> /pxe/pxelinux.cfg/$MAC2
			echo "display pcycle-message" >> /pxe/pxelinux.cfg/$MAC2
			echo "label rhel5" >> /pxe/pxelinux.cfg/$MAC2
			echo "	kernel pcycle/$MAC2-vmlinuz" >> /pxe/pxelinux.cfg/$MAC2
			echo "	append initrd=pcycle/$MAC2-initrd.img ro root=LABEL=/ rhgb quiet" >> /pxe/pxelinux.cfg/$MAC2
			umount /pxe
				# Install SNMP utils
			mkdir -p /mnt/nfs/
			mount 10.10.201.58:/data /mnt/nfs/
			rpm -ivh /mnt/nfs/rhel5-u4-64bit/Server/net-snmp-5.3.2.2-7.el5.x86_64.rpm
			rpm -ivh /mnt/nfs/rhel5-u4-64bit/Server/net-snmp-utils-5.3.2.2-7.el5.x86_64.rpm
			umount /mnt/nfs
				# Run ASU To set PXE up
			/root/asu64 set BootOrder.BootOrder "PXE Network=CD/DVD Rom=Floppy Disk"
			echo "Sleeping for 15s so ASU can save its' values properly. ."
			sleep 15s
			snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6
	fi
	start_time=`date +'%s'`
	complete_time=`date -d "+72 hours" +"%s"`
	echo "A/C Cycle has not been run yet, lets start it. ."
	echo "A/C Cycle started at: $start_time for duration: 72 hrs"
	echo "duration: $vars" > /tmp/pcycle
	echo "start_time $start_time" >> /tmp/pcycle
	echo "complete_time $complete_time" >> /tmp/pcycle
	echo "Time to collect our dmi info. ."
	dmidecode | grep -i -v table | grep -i -v wake-up > /root/initial-dmi.txt
	for i in 10 9 8 7 6 5 4 3 2 1; do
		echo "$i seconds until pcycle"
		sleep 1
		done
	echo "Cycle #2...."
	echo "TEST STARTED -- $test $os $iMM" >> /tmp/count
	echo "TEST RUNNING -- $test $os $iMM" >> $status
	IP=`cat /tmp/info.txt | grep apc_ip | awk '{print $2}'`
	PORT=`cat /tmp/info.txt | grep apc_port | awk '{print $2}'`
	sleep 2
	snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6
	else	# Do this section if pcycle has already been run 
		clear
	echo "Pcycle has been run, lets check things out. ."
	duration=`cat /tmp/pcycle | head -n 1 | awk '{print $2}'`
	start_time=`cat /tmp/pcycle | head -n 2 | tail -n 1 | awk '{print $2}'`
	complete_time=`cat /tmp/pcycle | tail -n 1 | awk '{print $2}'`
	current_time=`date +'%s'`
		# Now compare our start time to our current time
	if [ "$current_time" -ge "$complete_time" ]
	then
		echo "Pcycle duration completed with no issues."
		echo "Check the system logs for any system errors."
		echo "TEST COMPLETED -- $test $os $iMM" >> $status
	        echo "TEST PASSED -- $test $os $iMM" >> $status
		echo "TEST COMPLETED -- $test $os $iMM"
	        echo "TEST PASSED -- $test $os $iMM"
		cat $status >> $complete
		mv -f $status $tcomplete
		rm -f /root/.bashrc
	else
		dmidecode | grep -i -v table | grep -i -v wake-up > /root/current-dmi.txt
			# Now compare for any difference
		var=`diff /root/initial-dmi.txt /root/current-dmi.txt > /dev/null 2>&1; echo $?`
		echo "TEST STARTED -- $test $os $iMM" >> /tmp/count
		loops=`cat /tmp/count | wc -l`
		if [ "$var" == "0" ]; then
			for i in 10 9 8 7 6 5 4 3 2 1; do
			echo "$i seconds until Pcycle"
			sleep 1
			done
			echo "A/C Cycle now in progress......"
			echo "TEST RUNNING -- Loops: $loops $test $os $iMM" >> $status
	                IP=`cat /tmp/info.txt | grep apc_ip | awk '{print $2}'`
	                PORT=`cat /tmp/info.txt | grep apc_port | awk '{print $2}'`
	                sleep 2
	                snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6
		else
			clear
			echo "----------------------------------------"
			echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
			echo "----------------------------------------"
			diff /root/initial-dmi.txt /root/current-dmi.txt > /root/error.txt
			cat /root/error.txt
			echo "Entire details are in /root/error.txt"
			echo "TEST COMPLETED -- $test $os $iMM" >> $status
			cat /root/error.txt >> $status
		        echo "TEST FAILED -- After $loops loops $test $os $iMM" >> $status
			echo "TEST COMPLETED -- $test $os $iMM"
		        echo "TEST FAILED -- $test $os $iMM"
			cat $status >> $complete
			mv -f $status $tcomplete
			rm -f /root/.bashrc
		fi
	fi
fi
