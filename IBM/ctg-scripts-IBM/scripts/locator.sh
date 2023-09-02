#!/bin/bash

### Script to enable blinking of LED. Blade needs it's own portion here, since it actually has a blink command

iMM="$1"
start_time=`date +%s`
end_time=`date -d "+5minutes" +"%s"`

# Check for Blade
blade_var=`echo $iMM | grep "-" > /dev/null 2>&1 ; echo $?`
echo "on" > /var/www/html/queue/$iMM-locator.txt

# Turn on locator LED
if [ "$blade_var" == "0" ]
then
	ip_var=`echo ${iMM//-/|||}`
	amm=`echo ${iMM//-/ } | awk '{print $1}'`
	slot=`echo ${iMM//-/ } | awk '{print $2}'`
	/var/www/html/amm-locator_blink.exp $amm $slot > /dev/null 2>&1
	echo "on" > /var/www/html/queue/$amm-$slot-locator.txt
    exit 0
else
    ## Run this for 5 minutes then turn off LED and exit
    while [ "$end_time" -ge "$start_time" ]
    do
    	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify
        sleep 1s
    	ipmitool -H $iMM -I lanplus -C 3 -U USERID -P PASSW0RD chassis identify off
        sleep 1s
        start_time=`date +%s`
    done
fi
echo "off" > /var/www/html/queue/$iMM-locator.txt
