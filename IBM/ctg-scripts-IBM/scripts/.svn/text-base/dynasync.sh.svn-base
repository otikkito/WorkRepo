#!/bin/bash

# This file is used to setup the Dynasync Cues with their appropriate code levels
# ssh 192.168.0.1 "cat /var/www/html/builds/queue4.txt | uniq | grep -v oem_"
# Setup our variables
# Test update from svn - ignore or delete

team="$1"
cue="$2"

# First thing is to check what we need to setup(uEFI, iMM and/or pDA)

uefi_up=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i uefi=up > /dev/null 2>&1 ; echo $?`
uefi_down=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i uefi=down > /dev/null 2>&1 ; echo $?`
imm_up=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i imm=up > /dev/null 2>&1 ; echo $?`
imm_down=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i imm=down > /dev/null 2>&1 ; echo $?`
dsa_up=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i dsa=up > /dev/null 2>&1 ; echo $?`
dsa_down=`cat /var/www/html/cues/$team-$cue-cue.txt | grep -i dsa=down > /dev/null 2>&1 ; echo $?`

# Now we just have to update the cue with the correct values
