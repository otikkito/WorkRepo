#!/bin/bash

# Define our variable arguments

apc_ip="$1"
apc_port="$2"
time_off="$3"
duration="$4"

# Set our stop time
start_time=`date +'%s'`
current_time=`date +'%s'`
complete_time=`date -d "+$duration hours" +"%s"`


while [ "$complete_time" -ge "$current_time" ]
do
	snmpset -v1 -c private $apc_ip .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$apc_port i 2
	sleep $time_off
	snmpset -v1 -c private $apc_ip .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.$apc_port i 1
	sleep 10m
	current_time=`date +'%s'`
done
echo "done!"
