#!/bin/bash

# This file is used for Persistant Qsync

code_type="$1"
server_name="$2"

if [ "$server_name" == "Destiny" ] || [ "$server_name" == "Victory" ]
then
	server_name="Vict_Destiny"
fi

# First we check to see if there are any FVT exitted codes available

fvt_check=`mysql -h 192.168.0.1 -u root -E prebvt -e "SELECT COUNT(*) FROM bvtfvt WHERE code_type = '$code_type' AND server_name = '$server_name' AND fvt = 'yes'" | tail -n 1 | awk '{print $2}'`

if [ "$fvt_check" == "0" ]
then
	# If this is zero than we have no FVT exitted codes, so we need to pick the last BVT'd code
	query=`mysql -h 192.168.0.1 -u root -E prebvt -e "SELECT * FROM bvtfvt WHERE code_type = '$code_type' AND server_name = '$server_name' AND bvt = 'yes' ORDER BY code_name DESC LIMIT 1" | head -n 2 | tail -n 1 | awk '{print $2}'`
fi

if [ "$fvt_check" -ge "1" ]
then
	# If this is 1 or more than we do have FVT exitted code and we need to pick the latest
	query=`mysql -h 192.168.0.1 -u root -E prebvt -e "SELECT * FROM bvtfvt WHERE code_type = '$code_type' AND server_name = '$server_name' AND fvt = 'yes' ORDER BY code_name DESC LIMIT 1" | head -n 2 | tail -n 1 | awk '{print $2}'`
fi

if [ "$query" == "" ]
then
	echo "failed to get code level"
	exit 3
else
	echo "$query"
	exit 0
fi
