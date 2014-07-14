#!/usr/bin/python

"""sosdisector.py: This scripts generates a list of common troubleshoting points"""
#Creation date is July 14,2014

"""This is a work in progress what I hope to achive witht this is to generate common information
and identify redflags to help in the analysis of a sosreport """




__author__	= "Kito Joseph"
__credits__	= "TBD"
__license__ 	= "GPL"
__email__	= "kjoseph@redhat.com"


import sys
import os
import subprocess


# grep -i -E  "error|taint|blocked|segfault|bug|oom|call|killed|failure|shutdown|sigterm" messages* 
# grep -i -H -E -n  "error|taint|blocked|segfault|bug|oom|call|killed|failure|shutdown|sigterm" message* 
# grep -i -H -E -n  "error|taint|blocked|segfault|bug|oom|call|killed|failure|shutdown|sigterm" * 
# grep -i -H -E -n "error|taint|blocked|segfault|bug|oom|call|killed|failure|shutdown|sigterm" message* | grep -v -E -n -i  "task_setrlimit"


sospath = ""

#wrapper for subprocess popen 
#returns tuple of stdout and return code
def runCmd(cmd):
	pass

def printHeader():
	print "------------Sosdisector------------"
	
	

def printSystemInfo():
	pass

def printFlagsMessages():
	pass

def printFlagsAudit():
	pass

def printFlagsSecure():
	pass

def printUsage():
	print "Usage: ./sosdisector <pathofsosreport>"
	sys.exit(0)

def main():
	
	if len(sys.argv) != 2:
		printUsage()
 	
	os.chdir(sys.argv[1])#change to the directory of the sosreport
	printHeader() #prints the script header
	printSystemInfo() #prints system information like the hostname, kernelversion, date of sosreport
	printFlagsMessages() #checks var/log/messages for error keywords and prints flags
	printFlagsAudit() #checks var/log/audit for unusual behavior and prints flags
	printFlagsSecure() #check var/log/audit for unusual behavior and prints flags
	

if __name__ == "__main__":
	main()
