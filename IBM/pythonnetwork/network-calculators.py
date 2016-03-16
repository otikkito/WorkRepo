#!/usr/bin/python
#This is a simple application that will do some basic network task
#print network host portion of a ip address and bit mask



def p_mask():
	pass

def ipstringToBinarystring1(ipaddr):
	return '.'.join([bin(int(x) +256)[2:] for x in ipaddr.split('.')])

def ipstringToBinarystring2(ipaddr):
	s=ipaddr.split('.')
	a=bin(int(s[0]))[2:]
	b=bin(int(s[1]))[2:]
	c=bin(int(s[2]))[2:]
	d=bin(int(s[3]))[2:]
	seq=(a,b,c,d)
	return '.'.join(seq)


def main():
	print "Hello, how are you doing"
	ip='192.168.0.10'
	print ipstringToBinarystring1(ip)
	print ipstringToBinarystring2(ip)
	
if __name__ == '__main__':
	main()
