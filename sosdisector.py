#!/usr/bin/python

"""sosdisector.py: This scripts generates a list of common troubleshoting points"""

"""This is a work in progress what I hope to achive witht this is to generate common information
and identify redflags to help in the analysis of a sosreport """


__author__	= "Kito Joseph"
__credits__	= "TBD"
__license__ 	= "GPL"
__email__	= "kjoseph@redhat.com"

def printHeader():
	pass

def printSystemInfo():
	pass

def printFlagsMessages():
	pass

def printFlagsAudit():
	pass

def printFlagsSecure():
	pass


def main():
	printHeader() #prints the script header
	printSystemInfo() #prints system information like the hostname, kernelversion, date of sosreport
	printFlagsMessages() #checks var/log/messages for error keywords and prints flags
	printFlagsAudit() #checks var/log/audit for unusual behavior and prints flags
	printFlagsSecure() #check var/log/audit for unusual behavior and prints flags


if __name__ == "__main__":
	main()
