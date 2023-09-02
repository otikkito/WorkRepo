#!/bin/bash

# This file will load a teams' saved queue into Qtester when their specified code drops.

# Define variables

team="$1"
cue="$2"

# Check to make sure our variables are not empty

if [ "$team" == "" ]
then
	echo "Team is empty"
	exit
fi

if [ "$cue" == "" ]
then
	echo "Cue is empty"
	exit
fi

# Remove any existing files so we will start the queue with a clean plate

# First we need to get the iMM/AMM/BMC IP Address from the queue

cue_var=`cat /var/www/html/cues/$team-$cue-cue.txt | tail -n 1`
cue_var=`echo ${cue_var//\"/ } | awk '{print $5}'`
cue_var=`echo ${cue_var//\n/ }`

# Check for AMM

amm_var=`echo $cue_var | grep \|\|\| > /dev/null 2>&1 ; echo $?`
if [ "$amm_var" == "0" ]
then
	# Do this for AMM
	cue_var=`echo -n ${cue_var//|||/-}`
else
	#Do this for iMM/BMC
	cue_var=`echo -n $cue_var`
fi

# Check for empty variable

if [ "$cue_var" == "" ]
then
	echo "Fail. Somehow cue_var is empty. ."
	exit
fi

# Remove files

rm -f /var/www/html/queue/$cue_var-queue.txt
rm -f /var/www/html/complete/*cue_var*.txt
rm -rf /var/www/html/logs/$cue_var

# Last we import the queue

# Need to make a temporary file to add the @ symbols back into the queue

cat /var/www/html/cues/$team-$cue-cue.txt | sed 's/ /@/g' > /tmp/$team-$cue-cue.txt

mysql automated -e "LOAD DATA INFILE '/tmp/$team-$cue-cue.txt' INTO TABLE queue FIELDS TERMINATED BY ',' ENCLOSED BY '\"' LINES TERMINATED BY '\n' SET date = '`date '+%m/%d/%Y_%H:%M:%S'`'"

rm -f /tmp$team-$cue-cue.txt

echo "Ran"

# Now we sleep 5 seconds. . we don't want to run too fast ;-)

sleep 5s
# Now setup the queue viewer file

links -source http://10.10.201.110/quelist.php?ip=$cue_var > /var/www/html/queue/$cue_var-queue.txt


