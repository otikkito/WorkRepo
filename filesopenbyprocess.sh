#!/bin/bash

echo "Top files that are open by process"
echo "The max number of files for the system is: "
#Sample output
#COMMAND     PID      USER   FD      TYPE             DEVICE SIZE/OFF       NODE NAME
#init          1      root  cwd       DIR              253,0     4096          2 /
#init          1      root  rtd       DIR              253,0     4096          2 /
#init          1      root  txt       REG              253,0   150352    1053429 /sbin/init
#init          1      root  mem       REG              253,0    65928     131215 /lib64/libnss_files-2.12.so
#init          1      root  DEL       REG              253,0             2490799 /var/lib/sss/mc/passwd


#alogorithm
#1. Get each uniq pid from lsof output(lsof | awk '{print $2}' | uniq)
#2. Get the total number of files open for each process (lsof -p )
#3. Sort the list based on size
#4. List the top 5 process that has the most files open and the filesopen count

pid_array=($(lsof | awk '{print $2}' | uniq))

for i in "${pid_array[@]}"
do	
	echo $i
done

