#!/usr/bin/python3

#I have attached a generic log file I generated that has logging levels of DEBUG, INFO, WARNING, ERROR, and CRITICAL. 
#What I need your program to do is to parse through this log file and pick out the ERROR and CRITICAL messages. 
#All of the ERROR and CRITICAL lines should then be E-Mailed as an alert to your own NetApp E-Mail address.
#This can be done from the Seclab environment, as the cycl servers and also our GEC-SCS templates that you can 
#deploy include the ‘mail’ and ‘sendmail’ commands that can be used to send an E-Mail (no attachments!). 
#For some help with using mail or sendmail, this article can be very helpful: https://tecadmin.net/ways-to-send-email-from-linux-command-line/ 
#mail example:  mail -s "This is the subject" somebody@example.com <<< 'This is the message'
#convert end of line characters to unix use "dos2unix"

__author__ = "Kito Joseph"
__copyright__ = "Copyright 2019"
__credits__ = "Kito Joseph"
__license__ = "GPL"
__version__ = "1.0.1"
__maintainer__ = "Kito Joseph"
__email__ = "kito.joseph@netapp.com"

import os

def emailAlert(message):
	commandline = "mail -s \"Alert\" kito.joseph@netapp.com <<< " + "'" + message + "'"
	print(commandline)
	os.system(commandline)
	#function to email alert


def main():
	print("Welcome to the event mailer")
	fh = open("service.log","r")
	for line in fh:
		if ("ERROR" in line) or ("CRITICAL" in line):
			bareLine = line.rstrip('\n')
			print(bareLine)
			emailAlert(bareLine)
	fh.close()
	
if __name__ == "__main__":
	main()

