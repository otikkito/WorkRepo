#!/usr/bin/python 

#In order to run this program you must install paramiko
#There seems to be an issues that it puts in a newline instead of a carriage return. I need to find 
#away around this or make sure that I am using it properly.
#ssh vyatta
import sys
import paramiko

ipaddr= None
password= None

print "Welcome to the Vyatta ssh cli interface"

def usage():
	print "The correct usage is:"
	print "/.sshvyatta.py <ip address of router> <password of the router>"
	sys.exit()

def main():
	global ipaddr,password
	if (len(sys.argv) < 2) or (len(sys.argv) > 3):
		usage()
	else:
		if sys.argv[1] == '?':
			usage()
	
	ipaddr= sys.argv[1]
	password= sys.argv[2]

	print "The ip address is : %s and the password is: %s" % (ipaddr,password)

	ssh = paramiko.SSHClient()
	ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
	ssh.connect(ipaddr,username="vyos",password=password)
	stdin,stdout,stderr = ssh.exec_command('vbash -c -i "show interfaces"')
	print type(stdout)
	print "stdout: ",stdout.readlines()
	print "stderr: ",stderr.readlines()

if __name__ == '__main__':
	main()
