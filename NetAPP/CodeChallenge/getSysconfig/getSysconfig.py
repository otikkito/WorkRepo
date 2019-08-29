#!/usr/bin/python

#Apologies on the delay in getting the challenge out. This challenge will be for two weeks due on Tuesday 09/03/2019.
#For this challenge, we will look at failed disk reporting for OnTap Controllers. Here is what we need the script to do:
#•	Connect to a Controller node and obtain a sysconfig
#•	See if there are any failed disks in the sysconfig
#•	If there are, E-Mail the sysconfig to yourself (from seclab this will have to be the body of the E-Mail and not an attachment)
#•	In the E-Mail, ensure the failed disks are also listed at the beginning for easy access
#As a bonus, see if you can also determine the rack location of the disk shelf containing the failed disk and include that in the E-Mail as well.
#Thanks!
#Hey Kito,
#You can use whichever method you like to connect (although I don’t believe anything we have in the labs are hosting a REST api),
# ssh is most common but you can certainly use telnet/expect.
#Expected output is generally (Failed) next to the disk in a sysconfig. If you don’t have any controllers you know you can sign into without 
#impact then you may be able to utilize the sandbox environment to test out the code.
#Thanks!
#telnet: https://docs.python.org/3.7/library/telnetlib.html

