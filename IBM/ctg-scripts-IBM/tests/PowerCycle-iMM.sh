#!/bin/sh

iM="$1"
iMM=`echo ${iM//-/ } | awk '{print $1}'`
num=`echo ${iM//-/ } | awk '{print $2}'`
os="$2"
vars="$3"
test="PowerCycle-iMM"
loops="0"


# Check Qtester Connection
qping=`ping 10.10.201.110 -c 1 > /dev/null 2>&1`
if [ "$qping" == "1" ]
then
	echo "Qtester cannot be pinged!."
	echo "Qtester cannot be pinged!.<br>" >> $status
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

mkdir -p /media/nfs3
mount 10.10.201.110:/ /media/nfs3
## Check that the NFS mount is good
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

#  Define our status files

status="/media/nfs3/var/www/html/status/$test-$iMM-$num-$os.html"		# Current status of the running test
tcomplete="/media/nfs3/var/www/html/complete/$test-$iMM-$num-$os.html"	# Complete status of individual test
complete="/media/nfs3/var/www/html/complete/$iMM-complete.html"		# Complete queue status to view overall log

# Download main script
wget http://10.10.201.110/scripts/bash.sh --directory-prefix=/root
wget http://10.10.201.110/leds.txt --directory-prefix=/root

# Setup our main vars: APC IP, PORT# and duration

IP=`echo ${vars//@/ } | awk '{print $1}' | tr "=" " " | awk '{print $2}'`
PORT=`echo ${vars//@/ } | awk '{print $2}' | tr "=" " " | awk '{print $2}'`
run_length=`echo ${vars//@/ } | awk '{print $3}' | tr "=" " " | awk '{print $2}'`

# Start logging
echo "<html><body><img src=\"/qtesterImages/BANNER.png\"></img><hr color=blue>" > $status
echo "Starting $run_length hour AC Cycle on $iMM. Start time: `date`"
echo "Starting $run_length hour AC Cycle on $iMM. Start time: `date`<br>" >> $status

### Mark system as being used by Qtester
message_file="/root/message.txt"
if [ ! -f "$message_file" ]
then
	echo "Message file missing, unable to display Qtester is running banner!!"
	echo "Message file missing, unable to display Qtester is running banner!!<br>" >> $status
else
	cat $message_file > /dev/tty4
    echo -n "       Test: PowerCycle-iMM" > /dev/tty4
    echo "	Vars: $vars" > /dev/tty4
    echo -e "\n\n\n\n\n\n\n" > /dev/tty4
    echo "################################################################################" > /dev/tty4
	chvt 4
fi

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

# Check that we can ping NFS server
echo -n "Checking Network. . "
echo "Checking Network. . " >> $status
ping_check=`ping 10.10.201.58 -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$ping_check" == "1" ]
then	if [ -f /root/x.sh ]
	then
		chvt 7
	else
		chvt 1
	fi
	echo "----------------------------------------"
	echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
	echo "----------------------------------------"
	echo "Failed to ping NFS server. Test Failed."
        echo "<br>TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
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

# Install needed RPM's
rhel6_check=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
if [ "$rhel6_check" == "0" ]
then
	yum -y install lm_sensors net-snmp net-snmp-utils expect nmap telnet
else
	echo -n "Mounting and installing RPMs needed for SNMP. . "
	echo "Mounting and installing RPMs needed for SNMP. . " >> $status
	mkdir -p /mnt/nfs/
	mount 10.10.201.58:/data /mnt/nfs/
	rhel56check=`echo $os | grep rhel5-u6 > /dev/null 2>&1 ; echo $?`
	if [ "$rhel56check" == "0" ]
	then
		rpm -ivh /mnt/nfs/rhel5-u6-64bit/Server/lm_sensors-2.10.7-9.el5.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u6-64bit/Server/net-snmp-5.3.2.2-9.el5_5.1.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u6-64bit/Server/net-snmp-utils-5.3.2.2-9.el5_5.1.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u6-64bit/Server/expect-5.43.0-5.1.x86_64.rpm > /dev/null 2>&1
	else
		rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/lm_sensors-2.10.7-9.el5.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/net-snmp-5.3.2.2-9.el5.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/net-snmp-utils-5.3.2.2-9.el5.x86_64.rpm > /dev/null 2>&1
		rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/expect-5.43.0-5.1.x86_64.rpm > /dev/null 2>&1
	fi
	umount /mnt/nfs
fi


echo "done"
echo "done<br>" >> $status

echo -n "Setting up Pcycle environment. . "
echo "Setting up Pcycle environment. . " >> $status

# Send our PORT and IP variables over to bash.sh
sed "s/replace_me1/$IP/" /root/bash.sh > /root/new.sh
sed "s/replace_me3/$run_length/" /root/new.sh > /root/new3.sh
#sed "s/replace_me4/$amm_ip/" /root/new2.sh > /root/new3.sh
sed "s/replace_me2/$PORT/" /root/new3.sh > /root/bash.sh

# Setup .bashrc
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
echo "done<br>" >> $status

uefi_check=`echo $os | grep EFI > /dev/null 2>&1 ; echo $?`
if [ "$uefi_check" == "0" ]
then
	echo "Not copying EFI initrd/pcycle for now. ."
	echo "Not copying EFI initrd/pcycle for now. ." >> $status
else
	# Setup PXE boot
	echo -n "Copying kernel/initrd to PXE server. . "
	echo "Copying kernel/initrd to PXE server. . " >> $status
	MAC=`ifconfig | grep HWaddr | head -n1 | awk '{print $5}'`
	MAC2=`echo 01-${MAC//:/-} | tr "[:upper:]" "[:lower:]"`
	mkdir /pxe > /dev/null 2>&1
	mount 10.10.1.1:/tftpboot /pxe > /dev/null 2>&1
	cp /boot/initrd*.img /pxe/pcycle/$MAC2-initrd.img
	cp /boot/vmlinuz-2.6* /pxe/pcycle/$MAC2-vmlinuz
	chmod 644 /pxe/pcycle/$MAC2-initrd.img
	chmod 644 /pxe/pcycle/$MAC2-vmlinuz
	rm -f /pxe/pxelinux.cfg/$MAC2
	echo "default rhel5" > /pxe/pxelinux.cfg/$MAC2
	echo "prompt 1" >> /pxe/pxelinux.cfg/$MAC2
	echo "timeout 1" >> /pxe/pxelinux.cfg/$MAC2
	echo "display pcycle-message" >> /pxe/pxelinux.cfg/$MAC2
	echo "label rhel5" >> /pxe/pxelinux.cfg/$MAC2
	echo "	kernel pcycle/$MAC2-vmlinuz" >> /pxe/pxelinux.cfg/$MAC2
	rhel6_check=`echo $os | grep rhel6 > /dev/null 2>&1 ; echo $?`
	if [ "$rhel6_check" == "0" ]
	then
		number="1"
		bootfile="/boot/grub/grub.conf"
		args=`cat $bootfile | grep "kernel /" | tail -n 1`
		args=`echo $args | sed "s/kernel/append/"`
		old=`cat $bootfile | grep "kernel /" | tail -n 1 | awk '{print $2}'`
		new="initrd=pcycle/$MAC2-initrd.img"
		args=`echo $args | sed "s|$old|$new|"`
		echo "<pre>" >> $status
		echo "Setting PXE options: $args" >> $status
		echo "</pre><br>" >> $status
		echo "	$args" >> /dev/null
		echo "	$args" >> /pxe/pxelinux.cfg/$MAC2
#		echo "	append initrd=pcycle/$MAC2-initrd.img ro root=/dev/mapper/VolGroup-lv_root rd_LVM_LV=VolGroup/lv_root rd_LVM_LV=VolGroup/lv_swap rd_NO_LUKS rd_NO_MD rd_NO_DM LANG=en_US.UTF-8 SYSFONT=latarcyrheb-sun16 KEYBOARDTYPE=pc KEYTABLE=us crashkernel=auto" >> /pxe/pxelinux.cfg/$MAC2
	else
		echo "	append initrd=pcycle/$MAC2-initrd.img ro root=LABEL=/ rhgb quiet" >> /pxe/pxelinux.cfg/$MAC2
	fi
	umount /pxe
	wget --directory-prefix=/root http://10.10.201.110/asu64
	chmod a+x /root/asu64
	wget --directory-prefix=/root http://10.10.201.110/pxe_asu.bat
	/root/asu64 batch /root/pxe_asu.bat
	echo "done"
	echo "done<br>" >> $status
fi
# Clear out our log file/s
echo -n "Cleaning up any old log files. . "
echo "Cleaning up any old log files. . " >> $status

MACHINE="snmp_uefi"
HOST=`ifconfig | grep inet\ addr | head -n1 | awk '{print $2}'`
HOSTNAME=`echo ${HOST:5:13}`
# Check that logs folder exists. If not, create it
if [ ! -d /logs ]
then
	mkdir /logs > /dev/null 2>&1
fi

mount 10.10.1.1:/data/logs /logs > /dev/null 2>&1
rm -f /logs/${MACHINE}-${HOSTNAME}-*
status_file="/logs/$MACHINE-$HOSTNAME-status.txt"
loop_file="/logs/$MACHINE-$HOSTNAME-loops.txt"
dmi_initial="/logs/$MACHINE-$HOSTNAME-initial.dmi"
dmi_current="/logs/$MACHINE-$HOSTNAME-current.dmi"

# Setup our re-start script
echo "rm -f /logs/$MACHINE-$HOSTNAME-*" >> /usr/bin/start
echo "rm -f /tmp/pcycle" >> /usr/bin/start
echo "rm -f /tmp/count" >> /usr/bin/start
echo "sh /root/bash.sh $iMM $num $os $vars" >> /usr/bin/start
chmod a+x /usr/bin/start
echo "done"
echo "done<br>" >> $status

echo -n "Starting IPMI Drivers. . "
echo "Starting IPMI Drivers. . " >> $status
# replace with check ----  service ipmi start > /dev/null 2>&1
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

echo "Storing current time . ."
echo "Storing current time . .<br>" >> $status
date +%s > /tmp/last_boot.txt

echo "Clearing Logs for initial boot. ."
echo "Clearing Logs for initial boot. .<br>"
ipmitool sel clear > /dev/null 2>&1
wget --directory-prefix=/root http://10.10.201.110/sel_clear.exp  > /dev/null 2>&1
chmod a+x /root/*.exp
sleep 3s
/root/sel_clear.exp $iMM > /dev/null 2>&1
sleep 5s

#read -p "Press enter now to cycle.. "
echo "TEST STARTED -- $test $os $iMM" > $loop_file
echo "<font color=blue>Starting initial AC cycle at `date`<br></font>" >> $status
echo "We ran" > /tmp/hasrun
umount /logs
sync
sleep 2s
snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6
