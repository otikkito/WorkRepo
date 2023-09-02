#! /usr/bin/env python

__author__="R. Cottle"
__date__ ="$Nov 09, 2009 14:50:39 PM$"
__version__ = "1.0.0"
"""
This script will clear or dump the IPMI EVENT log.
It can be run on either Linux or Windows.
"""

#IMPORTS
import os
import sys
import shutil
import time
import platform
import string
import commands
import socket
from subprocess import Popen, PIPE
from kickstart_script import status_write

class IPMIeventLog():
    ''' classdocs '''
    def __init__(self):
        ''' Constructor '''         
    #end

    def getArgs(self):
        '''Tests for valid options.'''              
        global OptionL
        global OptionW
        OptionL = ''
        OptionW = ''
        option = ''
        option = sys.argv[3]
        #check for clear option        
        if option == 'clr':
            OptionL = "sel clear"
            OptionW = "sel -c"  
        #check for show option    
        elif option =='sel':
            OptionL = "sel list"
            OptionW = "sel"
        #Anything else is invalid    
        else:
            status_write("\nInvalid input: "+option+"\n")
            status_write( " Correct input:\n  Display the IPMI log:  sel \n  Clear the IPMI log:  clr \n")
            status_write("TEST FAILED")
        #end    
    #end
    
    
    def DoIPMI(self):
        ''' Executes the appropriate IPMI tool to read or clear the IPMI Event log. '''
        retval = ''
        cmd_out = ''
        if 'linux' in sys.platform:
            #start linux IPMI driver if needed
            retval, cmd_out=commands.getstatusoutput('/etc/init.d/ipmi start')
            status_write("\n"+cmd_out+"\n")
            #send IPMI command
            retval, cmd_out=commands.getstatusoutput("ipmitool "+OptionL)        
        else: #windows
            cmd_out = os.popen("c:\ipmiutil "+OptionW).read()
        if cmd_out != '':
            status_write('\nCommand Passed:, here is the output:\n%s  \n' % (cmd_out))
            status_write('TEST PASSED')
        else:
            status_write('\nCommand Failed:, here is why:\n%s  \n' % (cmd_out))
            status_write('TEST FAILED')
        #end
    #end

def main():
    getIPMI=IPMIeventLog() 
    getIPMI.getArgs()
    getIPMI.DoIPMI()
#end

if  __name__  == "__main__":
    main()
