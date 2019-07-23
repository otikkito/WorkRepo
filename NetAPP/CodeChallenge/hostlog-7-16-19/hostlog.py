#!/cygdrive/c/Users/kito/AppData/Local/Programs/Python/Python37/python
#The topic of this challenge is going to be derived from the DNS Delete idea we received during the last Techboard. What you will need to do is:
#•	Accept a file as input into the script
#•	File will just be a list of hostnames, they can be bogus hostnames that are super generic like host 01, host02, etc…
#•	Loop through the file and for each item, output “Host ______ Deleted” (replacing ______ with each host) to a log file, you can come up with the name and format of the log file
#•	Between each item, you will need to wait for 6 seconds, simulating the ELMS API key restrictions
#Try to make the host list at least about 10 items long so there are a decent number of lines in the log. Bonus points for timestamps in the log.
#elms delete dns -h <FQDN> --delrobin -f -v ; sleep 3
#ex.:elms delete dns -h rtpnpi-kat-12a-12b-cm.gdl.englab.netapp.com --delrobin -f -v ; sleep 3
#This challenge will be due Friday, 7/26 giving around two weeks to complete it.
#time: https://thispointer.com/python-how-to-get-current-date-and-time-or-timestamp/
#time with correct time zone: https://www.w3resource.com/python-exercises/python-basic-exercise-3.php
#cygwin time zone: https://stackoverflow.com/questions/40350812/cygwin-shows-utc-time-instead-of-local-time
#kito@KITO-PC ~/sandbox/WorkRepo/NetAPP/CodeChallenge/hostlog-7-16-19
#$ echo $TZ
#America/New_York
#flush buffer: https://stackoverflow.com/questions/30793296/python-sleep-inhibit-print-with-comma

#TODO fix the timezone issue or wrong time in cygwin , it is 5 hours ahead and can't find out how to fix it.

__author__ = "Kito Joseph"
__copyright__ = "Copyright 2019"
__credits__ = "Kito Joseph"
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "Kito Joseph"
__email__ = "kito.joseph@netapp.com"

import sys
import getopt
import datetime
import time
import os


def usage():
	print("The correct usage is hostlog -f <complete path of hostlist file name>")

def main():
	print("Welcome to the dns delete script.")
	
	if((len(sys.argv) < 2) or (len(sys.argv) > 3)):
		usage()
	
	try:
		opts, args = getopt.getopt(sys.argv[1:], '-f')
		f1 = open(args[0],"r")
		f2 = open("myLogFile.txt","w")
		for line in f1:
			bareLine = line.rstrip('\n')
			now = datetime.datetime.now()
			print("%s Host %s Deleted" %(now.strftime("%Y-%m-%d %H:%M:%S"),bareLine))
			f2.write("%s Host %s Deleted\n" %(now.strftime("%Y-%m-%d %H:%M:%S"),bareLine))
			#elms dns deletion
			os.system("elms delete dns -h " + bareLine + " --delrobin -f -v ; sleep 3")
			sys.stdout.flush()
			time.sleep(6)
		f1.close();
		f2.close();
		
	except getopt.GetoptError:
		print("An getopt error has occurred")
		sys.exit(2)
	print("The program has ended now.")
	
if __name__ == "__main__":
	main()
