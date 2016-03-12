#!/usr/bin/python

import random

def ipgen():
	#ip address format a.b.c.d 
	a=random.randint(0,255)
	b=random.randint(0,255)
	c=random.randint(0,255)
	d=random.randint(0,255)
	
	return "%d.%d.%d.%d" %(a,b,c,d)

def macgen():
	#mac address format ab-cd-ef-gh-ij-kl
	macstringchoice='0123456789ABCDEF'
        a=random.choice(macstringchoice)	
	b=random.choice(macstringchoice)	
	c=random.choice(macstringchoice)
	d=random.choice(macstringchoice)
	e=random.choice(macstringchoice)
	f=random.choice(macstringchoice)
	g=random.choice(macstringchoice)
	h=random.choice(macstringchoice)
	i=random.choice(macstringchoice)
	j=random.choice(macstringchoice)
	k=random.choice(macstringchoice)
	l=random.choice(macstringchoice)

	return "%s%s-%s%s-%s%s-%s%s-%s%s-%s%s" % (a,b,c,d,e,f,g,h,i,j,k,l)

def main():
	print "Welcome to main"
	print ipgen()
	print macgen()

if __name__ == "__main__":
	main()

