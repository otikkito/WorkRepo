#!/bin/bash
amm="$1"
slot="$2"
num="$3"

# Send init command to AMM

init_var=`/var/www/html/amm-init_ffdc.exp $amm $slot | grep OK > /dev/null 2>&1 ; echo $?`
while [ "$init_var" -gt "0" ]
do
	echo "FFDC init command failed. We'll wait 3m and resend"
	sleep 3m
	/var/www/html/amm-init_ffdc.exp $amm $slot
	sleep 3m
	init_var=`/var/www/html/amm-init_ffdc.exp $amm $slot | grep OK > /dev/null 2>&1 ; echo $?`
done
if [ "$init_var" == "0" ]
then
	echo "FFDC init command sent successfully. Pausing 3m"
	sleep 3m
fi
# Send coll command to AMM

coll_var=`/var/www/html/amm-coll_ffdc.exp $amm $slot | grep OK > /dev/null 2>&1 ; echo $?`
while [ "$coll_var" -gt "0" ]
do
	echo "FFDC coll command failed. We'll wait 1m and resend"
	sleep 1m
	/var/www/html/amm-coll_ffdc.exp $amm $slot
	sleep 1m
	coll_var=`/var/www/html/amm-coll_ffdc.exp $amm $slot | grep OK > /dev/null 2>&1 ; echo $?`
done
if [ "$coll_var" == "0" ]
then
	echo "FFDC coll command sent successfully. Pausing 1m"
	sleep 1m
fi

# Now find MM slot

mm_slot=`/var/www/html/amm-find_mm.exp $amm | grep mm\\\[ | tr "[" " " | tr "]" " " | awk '{print $2}' | tr -d "\\015\\010\\007"`
echo "Found MM in slot: $mm_slot"

# Display Audit log to figure out filename

ffdc_file=`/var/www/html/amm-find_file.exp $amm $mm_slot | grep File | head -n 1 | awk '{print $7}' | tr -d "'" | tr -d "\\015\\010\\007"`
echo "Found file: $ffdc_file"

# Now get this file and rename it

tftp $amm -c get service/$ffdc_file /var/www/html/files/ffdc/ffdc-$num.tgz

echo "Finished grabbing FFDC from Blade $slot"
