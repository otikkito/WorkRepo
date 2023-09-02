#!/bin/sh

iM="$1"
iMM=`echo ${iM//-/ } | awk '{print $1}'`
num=`echo ${iM//-/ } | awk '{print $2}'`
os="$2"
vars="$3"
test="PowerCycle_fpga_flash"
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
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power* 
	exit 1
fi

mkdir -p /media/nfs3
mount 10.10.201.110:/ /media/nfs3

#  Define our status files

status="/media/nfs3/var/www/html/status/$test-$iMM-$num-$os.html"		# Current status of the running test
tcomplete="/media/nfs3/var/www/html/complete/$test-$iMM-$num-$os.html"	# Complete status of individual test
complete="/media/nfs3/var/www/html/complete/$iMM-complete.html"		# Complete queue status to view overall log

# Download main script
wget http://10.10.201.110/scripts/bash-flash.sh --directory-prefix=/root
mv /root/bash-flash.sh /root/bash.sh

# Setup our main vars: APC IP, PORT# and duration

IP=`echo ${vars//@/ } | awk '{print $1}' | tr "=" " " | awk '{print $2}'`
PORT=`echo ${vars//@/ } | awk '{print $2}' | tr "=" " " | awk '{print $2}'`
run_length=`echo ${vars//@/ } | awk '{print $3}' | tr "=" " " | awk '{print $2}'`
code=`echo ${vars//@/ } | awk '{print $4}' | tr "=" " " | awk '{print $2}'`

# Start logging
echo "<html><body><img src=\"/qtesterImages/BANNER.png\"></img><hr color=blue>" > $status
echo "Starting $run_length hour AC Cycle on $iMM. Start time: `date`"
echo "Starting $run_length hour AC Cycle on $iMM. Start time: `date`<br>" >> $status

# Check that our IP Addresses entered above can be pinged
echo -n "Checking that APC $IP can be pinged. . "
echo "Checking that APC $IP can be pinged. . " >> $status
apc_check=`ping $IP -c 1 > /dev/null 2>&1 ; echo $?`
if [ "$apc_check" == "1" ]
then
	echo "APC IP $IP cannot be pinged! Please re-start this script and ensure the IP entered is correct and up."
	echo "APC IP $IP cannot be pinged! Please re-start this script and ensure the IP entered is correct and up.<br>" >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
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
then
	echo "----------------------------------------"
	echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
	echo "----------------------------------------"
	echo "Failed to ping NFS server. Test Failed."
	echo "Failed to ping NFS server. Test Failed." >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power* 
	exit 1
fi
echo "done"
echo "done<br>" >> $status

# Mount and install needed RPM's
echo -n "Mounting and installing RPMs needed for SNMP. . "
echo "Mounting and installing RPMs needed for SNMP. . " >> $status
mkdir -p /mnt/nfs/
mount 10.10.201.58:/data /mnt/nfs/
rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/lm_sensors-2.10.7-9.el5.x86_64.rpm > /dev/null 2>&1
rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/net-snmp-5.3.2.2-9.el5.x86_64.rpm > /dev/null 2>&1
rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/net-snmp-utils-5.3.2.2-9.el5.x86_64.rpm > /dev/null 2>&1
rpm -ivh /mnt/nfs/rhel5-u5-64bit/Server/expect-5.43.0-5.1.x86_64.rpm > /dev/null 2>&1
umount /mnt/nfs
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
echo -n "Writing: sh /root/bash.sh $iMM $num $os $vars to .bashrc. ."
echo "Writing: sh /root/bash.sh $iMM $num $os $vars to .bashrc. ." >> $status
echo "sh /root/bash.sh $iMM $num $os $vars" >> /root/.bashrc
echo "else" >> /root/.bashrc
echo "echo \"Not running commands on \`tty\`\"" >> /root/.bashrc
echo "fi" >> /root/.bashrc
echo "done"
echo "done<br>" >> $status

# Setup PXE boot
echo -n "Copying kernel/initrd to PXE server. . "
echo "Copying kernel/initrd to PXE server. . " >> $status
MAC=`ifconfig | grep HWaddr | head -n1 | awk '{print $5}'`
MAC2=`echo 01-${MAC//:/-} | tr "[:upper:]" "[:lower:]"`
mkdir /pxe > /dev/null 2>&1
mount 10.10.1.1:/tftpboot /pxe > /dev/null 2>&1
cp /boot/init*.img /pxe/pcycle/$MAC2-initrd.img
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
echo "	append initrd=pcycle/$MAC2-initrd.img ro root=LABEL=/ rhgb quiet" >> /pxe/pxelinux.cfg/$MAC2
umount /pxe
echo "done"
echo "done<br>" >> $status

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
	echo "----------------------------------------"
	echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
	echo "----------------------------------------"
	echo "Failed to start IPMI Drivers. Test Failed."
	echo "Failed to start IPMI Drivers. Test Failed." >> $status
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
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power* 
	exit 1
fi
echo "done"
echo "done<br>" >> $status
ipmitool sel clear > /dev/null 2>&1

### Flash code

echo -n "Checking if $code is available on sever. ."
echo "Checking if $code is available on sever. .<br>" >> $status
mkdir /mnt/code
mount 10.10.201.110:/data/codes /mnt/code
file_exists=`ls /mnt/code/$code | grep $code > /dev/null 2>&1 ; echo $?`
if [ "$file_exists" == "1" ]
then
	echo "----------------------------------------"
	echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
	echo "----------------------------------------"
	echo "Failed to find $code on Server. Test Failed."
	echo "Failed to find $code on Server. Test Failed." >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power* 
	exit 1
fi

echo "$code found. Starting flash. ."
echo "$code found. Starting flash. .<br>" >> $status

cp /mnt/code/$code /root
chmod a+x /root/$code
cd /root
./$code -s 2>&1 | tee /tmp/output.txt
result=`cat /tmp/output.txt | grep -i "flashed successfully" > /dev/null 2>&1 ; echo $?`
if [ "$result" == "1" ]
then
	echo "----------------------------------------"
	echo "ERROR DETECTED!!!!!! POWERCYCLE HALTED!!"
	echo "----------------------------------------"
	echo "Failed to flash $code. Test Failed."
	echo "Failed to flash $code. Test Failed." >> $status
	cat /tmp/output.txt
	echo "<br><pre><font color=red>" >> $status
	cat /tmp/output.txt >> $status
	echo "</pre></font>" >> $status
        echo "TEST FAILED -- After $loops loops $test $os $iMM<br>" >> $status
	echo "TEST COMPLETED -- $test $os $iMM"
        echo "TEST FAILED -- $test $os $iMM"
	cat $status >> $complete
	mv -f $status $tcomplete
	rm -f /root/.bashrc
	rm -f /root/bash.sh
	rm -f /tmp/pcycle /tmp/hasrun /root/new* /root/cdc* /root/sdr* /root/sel* /root/usb* /root/Power* 
	exit 1
else
	echo "$code flash completed successfully. ."
	echo "$code flash completed successfully. .<br>" >> $status
fi


### End flash code


#read -p "Press enter now to cycle.. "
echo "TEST STARTED -- $test $os $iMM" > $loop_file
echo "<font color=blue>Starting initial AC cycle at `date`<br></font>" >> $status
echo "We ran" > /tmp/hasrun
umount /logs
sync
sleep 2s
snmpset -v1 -c private $IP .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$PORT i 6
