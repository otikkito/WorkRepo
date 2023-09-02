#!/usr/bin/bash

nmap_check=`nmap -p 623 $1 | grep "host up" > /dev/null 2>&1 ; echo $?`
if [ "$nmap_check" == "1" ]
then
        echo "1"
        exit
else            # Begin main OS Install portion
        echo "0"
fi
