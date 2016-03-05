#!/usr/bin/python

import random

def ipgen():
	#ip address format a.b.c.d 
	a=random.randint(0,255)
	b=random.randint(0,255)
	c=random.randint(0,255)
	d=random.randint(0,255)
	
	print "%d.%d.%d.%d" %(a,b,c,d)

def main():
	print "Welcome to main"
	for i in range(100):
		ipgen()

if __name__ == "__main__":
	main()

