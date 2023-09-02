#!/bin/bash

for i in `ls /var/log/httpd`
do
	echo -n "Clearing contents of file /var/log/httpd/$i ..."
	cat /dev/null > /var/log/httpd/$i
	echo "done"
done

