#!/bin/bash

# ASU rdumount script

token="$1"

rdumount=`/var/www/html/rdumount $token`

inv_check=`echo $rdumount | grep -i "invalid token" > /dev/null 2>&1 ; echo $?`
if [ "$inv_check" == "0" ]
then
	echo "Invalid token number. Failing"
	exit 1
fi

check=`echo $rdumount | grep -i "successful" > /dev/null 2>&1 ; echo $?`
if [ "$check" == "0" ]
then
	echo "Unmount successful. Done."
	exit 0
else
	echo "Something may have failed, here's the log: $check"
	exit 1
fi
