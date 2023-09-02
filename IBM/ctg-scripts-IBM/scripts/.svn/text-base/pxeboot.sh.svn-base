#!/bin/bash

# This script will PXE boot a machine

ip="$1"

ipmitool -I lan -H $ip -C 3 -U USERID -P PASSW0RD chassis bootdev pxe

# Last we check the power state and reset/power on accordingly
power=`ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis status | grep "System Power" | awk '{print $4}'`
if [ "$power" == "on" ]
then
	ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power reset
else
	ipmitool -I lan -H $ip -U USERID -P PASSW0RD chassis power on
fi
exit 0
