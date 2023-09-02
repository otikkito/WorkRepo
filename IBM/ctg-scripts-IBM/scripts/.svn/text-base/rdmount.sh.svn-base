#!/bin/bash

# ASU rdmount script

# This script will test mounting either an ISO image or a CD/DVD device

# Setup our variables

command="/var/www/html/rdmount"	# Need this so that we can change things easily once rdmount is packaged inside asu
imm="$1"
user="$2"
pass="$3"
file="$4"

# Now we run

$command -s $imm -d $file -l $user -p $pass > $imm-log.txt 2>&1 

link_check=`cat $imm-log.txt | grep "There is already a link" > /dev/null 2>&1 ; echo $?`
if [ "$link_check" == "0" ]
then
	echo "Failed. There is already 1 mount present on iMM $imm"
	token=`cat $imm-log.txt | tail -n 2 | head -n 1 | awk '{print $2}' | tr -d ":"`
	exit 1
else
	connect_check=`$command -q | grep $imm | grep $file > /dev/null 2>&1 ; echo $?`
	if [ "$connect_check" == "0" ]
	then
		#echo "Command completed."
		token_num=`$command -q | grep $imm | grep $file | awk '{print $2}' | tr -d ":"`
		echo "Token number: $token_num"
		exit 0
	else
		echo "Something failed. . Here is the log:"
		cat $imm-log.txt
		exit 1
	fi
fi
exit 1
