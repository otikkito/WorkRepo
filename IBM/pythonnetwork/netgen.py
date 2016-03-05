#!/usr/bin/python

import random

def ipgen():
	#ip address format a.b.c.d 
	a=random.randint(0,255)
	b=random.randint(0,255)
	c=random.randint(0,255)
	d=random.randint(0,255)
	
	return "%d.%d.%d.%d" %(a,b,c,d)

def main():
	print "Welcome to main"
	print ipgen()

if __name__ == "__main__":
	main()

