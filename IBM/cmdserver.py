#!/usr/bin/python

__author__   = "K Joseph"
__date__     = "$Date: 2011-04-27 15:40:00 -0400 (Wed, 27 Apr 2011) $"
__version__  = "$Revision: 740 $"
__ID__       = "$Id: cmdserver.py 740 2011-04-27 19:40:00Z kito $"

#imports
import SocketServer
import sys
import exceptions

from subprocess import PIPE,Popen,call

#TODO Implement logging

#classes
class InValidParameter(exceptions.Exception):
    """This Execption is used if the command given does note have valid parameters"""
    def __init__(self):
        return

    def __str__(self):
        print "Invalid command parameter was pass"

class  UDPCMDHandler(SocketServer.BaseRequestHandler):
    """Handler for all incoming commands. This basicly gets the command
       and executes the command.
    """

    """Overide handle method in derived BaseRequestHandler"""
    def handle(self):
        data = self.request[0].strip()
        socket = self.request[1]
        print "%s sent: %s" %( self.client_address[0],data)
        parseAndExecuteCMD(data,socket,self.client_address)
        
#end classes

#global functions
def parseAndExecuteCMD(cmdline,socket,clientaddress):
    """Determine what command was sent and execute it"""
    args = cmdline.split(' ')
    cmd = args[0].lower()
    try:
        if cmd == 'accycle':
            try:args[1]
            except IndexError: raise InValidParameter
            isSuccess = cycleAC(args[1])
            if not isSuccess: socket.sendto("Error: unable to perform AC cycle", clientaddress)
        elif cmd =='dccycle':
            try:args[1]
            except IndexError: raise InValidParameter
            isSuccess = cycleDC(args[1])
        else:
            socket.sendto("Invalid Command", clientaddress)
    except InValidParameter:
        socket.sendto("Invalid Parameters", clientaddress)

def cycleAC(immip):
    print "About to cycle AC. System %s" %immip
    apcip_cmd   = "mysql -h 10.10.201.110 -E automated -e \"SELECT * from info WHERE ip ='%s' LIMIT 1\" | grep apc_ip | awk '{print $2}'" %immip
    apcport_cmd = "mysql -h 10.10.201.110 -E automated -e \"SELECT * from info WHERE ip ='%s' LIMIT 1\" |grep apc_port| awk '{print $2}'" %immip
    apcip,err1,rc1   = runCMD(apcip_cmd)
    apcport,err2,rc2 = runCMD(apcport_cmd)
    #remove whitespace and newlines
    apcip   = apcip.rstrip().lstrip()
    apcport = apcport.rstrip().lstrip()
    if rc1 != 0 or rc2 != 0 : print "Error1: %s \nError2: %s" %(err1,err2)
    snmp_cmd = "snmpset -v1 -c private %s .1.3.6.1.4.1.318.1.1.12.3.3.1.1.4.%s i 6" %(apcip,apcport)
    out,err,rc = runCMD(snmp_cmd)
    if rc != 0:
        print "Unable to do ac cycle apcip: %s apcport: %s \nError: %s" %(apcip,apcport,err)
        return False
    else:
        print "Ac cycle succesfull apcip: %s apcport: %s" %(apcip,apcport)
        return True

def cycleDC(immip):
    print "About to cycle DC. System %s" %immip
    #TODO implement DC Cycle

def runCMD(cmd,**kwargs):
        """This is a wrapper function for the subprocess
        Popen function that waits till the process terminates and gets return code
        param: cmd -> command to be executed as a string
        param: **kwargs variable argument dictonary. Currently
                the only supported entry is rcOnly.
        return: if a single argument is passed returns a tuple (output,error,returncode)
        return: if rcOnly=True just the return code is returned
        """
        p = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        output,error = p.communicate()
        p.wait()
        rc = p.returncode
        if ((len(kwargs) ==1) and ('rcOnly' in kwargs) and (kwargs['rcOnly'])):
            return rc
        else:
            return output,error,rc

def main():
    global server
    HOST, PORT = "10.10.201.110", 50001
    server = SocketServer.UDPServer((HOST, PORT), UDPCMDHandler)
    server.allow_reuse_address = True

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)

if __name__ == "__main__":
    main()

