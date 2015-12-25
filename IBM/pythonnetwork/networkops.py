#!/usr/bin/python
#Python Network Programming Cookbook -- Chapter -1
#This program is optimized for python 2.7. It may run on any
#other Python version with/without modifications.



import socket



#print "Welcom to python network programming"
#host_name = socket.gethostname()
#print "Host name: %s" %host_name
#print "IP address: %s" %socket.gethostbyname(host_name)

def print_machine_info():
	host_name = socket.gethostname()
	ip_address = socket.gethostbyname(host_name)
	print "Host name: %s" % host_name
	print "Ip address: %s" % ip_address

def get_remote_machine_info():
	remote_host = 'www.python.org'
	try:
		print "IP address: %s" %socket.gethostbyname(remote_host)
	except socket.error,err_msg:
		print "%s: %s" %(remote_host, err_msg)	


if __name__ == '__main__':
	print_machine_info()
	get_remote_machine_info()
