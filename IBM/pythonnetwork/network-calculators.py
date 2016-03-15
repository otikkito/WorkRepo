#!/usr/bin/python
#This is a simple application that will do some basic network task
#print network host portion of a ip address and bit mask



def p_mask():
	pass

def main():
	print "Hello, how are you doing"
	ip='192.168.1.1'
	#print '.'.join([bin(int(x) +256)[3:] for x in ip.split('.')])
	print '.'.join([bin(int(x) +256)[2:] for x in ip.split('.')])

if __name__ == '__main__':
	main()
