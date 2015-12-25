#!/usr/bin/python

import socket
print "Welcome to the network tutorial."

if socket.has_ipv6:
	print "Ipv6 is available on this system"
else:
	print "Ipv6 is not available on this system"

print "The fqdn for this system is: %s" % socket.getfqdn()
hostname=socket.getfqdn()

print "The ip address for this host name is: %s" %(socket.gethostbyname(socket.getfqdn()))
print "Now printing the hostname\t aliaslist\t and ipaddress list"
print socket.gethostbyname_ex(socket.getfqdn())

print socket.getservbyport(4)

for i in range(1,1024):
	try:
		print socket.getservbyport(i)
	except:
		print "using port %d there was an error" %i
