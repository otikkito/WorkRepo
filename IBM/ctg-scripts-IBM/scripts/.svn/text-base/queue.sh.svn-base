#!/bin/bash

# This script is the heart of qtester. It handles all queue management.

number="1"

# wget -r -nd --delete-after http://127.0.0.1/qmail.php

while [ "$number" == "1" ]
do
	echo "Now grabbing Qmanager2. ."
	wget -r -nd --delete-after http://10.10.201.110/qmanager2.php
	echo "Sleeping 5s. ."
	sleep 3s
	echo "Now grabbing Qmanager3. ."
	wget -r -nd --delete-after http://10.10.201.110/qmanager3.php
	echo "Sleeping 5s. ."
	sleep 3s
	echo "Now grabbing email list. ."
	#wget -r -nd --delete-after http://10.10.201.110/qmail.php
	echo "Sleeping 5s. ."
	sleep 5s
	
done
