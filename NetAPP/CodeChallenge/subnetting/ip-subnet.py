#!/bin/python3
#IP Address module documentation: https://docs.python.org/3/library/ipaddress.html#module-ipaddress
#need to refresh on subnetting, network portion, netmask, ip address
#socket module: https://docs.python.org/3/library/socket.html#socket.gethostbyaddr
#iterate over ip address: https://docs.python.org/3/howto/ipaddress.html#ipaddress-howto
#requirments:
#This challenge will be about finding truly available IP Addresses in a subnet entered by the user.
#Essentially what we are looking for (requirements):
#•	Script accepts a subnet as a parameter
#•	loop through all IP’s in subnet and check for DNS reservations
#•	Keep a running list of IPs not assigned in DNS
#•	Try and Ping IPs that are “not in use” to make sure they really aren’t in use
#•	Provide user a list of IPs that are not reserved in DNS AND do not ping (truly available)
#•	IPs scanned should be dynamic based upon size of subnet provided
#Kevin Beckwith
#ESIS AUTO
#Mon-Fri: First Shift (Eastern)
#NetApp – RTP, NC
#definitions: subnet- is a logical subdivision of an IP network

#elms find dns -a 10.228.250.6

import ipaddress

def main():
	print("Welcome to IP address availability")
	
	subnet = input("Please enter a netword (in the form of XXX.XXX.XXX.XXX/YY): ")
	network = ipaddress.ip_network(subnet)
	#192.168.256.0/24
	for i in network.hosts():
		print(i)
	print("The program has terminated.")
	

if __name__ == "__main__":
	main()

