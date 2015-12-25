#!/usr/bin/python 

print "Ssh"

#www.jessenoller.com/blog/2009/02/05/ssh-programming-with-paramiko-completely-different
# expect for python can be found and the following url https://pexpect.readthedocs.org/en/stable

ipaddr='192.168.122.42'
usern='root'
pwd='ibm'
import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(ipaddr,username=usern,password=pwd)
stdin,stdout,stderr = ssh.exec_command("ls")
print type(stdout)
print stdout.readlines()


