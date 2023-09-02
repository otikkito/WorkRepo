	lock="/tmp/lock"
	if [ -f $lock ]
	then
		echo "Lock file exists. Wait until it's gone to proceed. ."
		while [ -f $lock ]
		do
			echo "Waiting for lockfile to be removed. ."
			sleep 1s
		done
		echo "Now creating lock file"
		echo "locked" > /tmp/lock
	else
		echo "No lock file found. Creating it. ."
		echo "locked" > /tmp/lock
	fi
