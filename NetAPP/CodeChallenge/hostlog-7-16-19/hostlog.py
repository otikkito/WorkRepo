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

__author__ = "Kito Joseph"
__copyright__ = "Copyright 2019"
__credits__ = "Kito Joseph"
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "Kito Joseph"
__email__ = "kito.joseph@netapp.com"

import sys
import getopt

def usage():
	print("The correct usage is hostlog -f <complete path of hostlist file name>")

def main():
	print("Welcome to the dns delete script.")
	
	if((len(sys.argv) < 2) or (len(sys.argv) > 3)):
		usage()
	
	try:
		opts, args = getopt.getopt(sys.argv[1:], '-f')
		print(opts)
		print(str(args))
		f = open(args[0],"r")
		for line in f:
			print(line)
	except getopt.GetoptError:
		print("An getopt error has occurred")
		sys.exit(2)
	print("The program has ended now.")
	
if __name__ == "__main__":
	main()
