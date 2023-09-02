#!/bin/bash

server="$1"
host="$2"
team="$3"

server=`echo ${server//-/ }`

rm -f /tmp/$3-$2-cue.txt
mysql automated -e "SELECT server_name,host_name,ip,os,test,sship,vars,driver,sol,login INTO OUTFILE '/tmp/$team-$host-cue.txt' FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"' LINES TERMINATED BY '\n' FROM stage WHERE host_name = '$host' AND server_name = '$server' ORDER BY num"
