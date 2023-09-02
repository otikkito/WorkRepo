#!/usr/bin/python

__author__   = "J Marcom, K Joseph"
__date__     = "$Mar 16, 2011 12:04:07 PM$"
__version__  = "$Revision: 597 $"
__ID__       = "$Id: testobject.py 597 2011-04-04 18:24:54Z svn $"


#imports
import platform
import telnetlib
import socket
import sys
import re
from subprocess import PIPE,Popen,call

#from kickstart_script import status_write

class TestObject:
    """Class to get test os enviroment and provide common functions for test"""

    def __init__(self, imm_ip):
        #Set the Imm Ip address
        self.imm_ip = imm_ip
        #empty codeDir which you must get assigned when called mount_code_dir()
        self.codeDir = ''
        #Determine the operating system of system under test and set variables
        if "linux" in sys.platform:
            self.isLinux = True
            self.isWindows2003 = False
            self.root = "/root/"
            self.ipmitool = "ipmitool"
            self.initializeIPMI()
        else:
            self.isLinux = False
            self.root = "c:\\"
            self.ipmitool = "ipmitool -H " + self.imm_ip + ' -U USERID -P PASSW0RD'
            osVersion = platform.platform().lower()
            if "2003" in osVersion and "wind" in osVersion:
                self.isWindows2003 = True
                self.copyTools()
            else:
                self.isWindows2003 = False

        #Determine the the architecture of system under test
        if "64" in platform.architecture()[0]:
            self.is64bit = True
        else:
            self.is64bit = False
    #end __init__

    def dumpDebugInfo(self):
        status_write("\n islinux: %s  is64bit: %s imm address: %s \n" %(self.isLinux,self.is64bit,self.imm_ip))
        status_write("ipmitool: %s isWindows2003: %s \n" %(self.ipmitool,self.isWindows2003))
        status_write("root directory: %s code directory: %s" %(self.root,self.codeDir))

    def clearCEL(self):
        status_write('\nClearing CEL...')
        try:
            cel = telnetlib.Telnet(self.imm_ip)
            cel.read_until('login :')
            cel.write('USERID'+'\r\n')
            cel.read_until('Password:')
            cel.write('PASSW0RD'+'\r\n')
            cel.read_until('system>')
            cel.write('clearlog'+'\r\n')
            text = cel.read_until('system>')
            if "successfully" in text:
                status_write("Done\n")
            else :
                status_write("Error clearing log: %s\n" %(text))
            cel.write('exit'+'\r\n')
        except (socket.error) as e:
            status_write("Seems like telnet seesion has been closed. Used ip: %s" %self.imm_ip)

    def clearSEL(self):
        """Clears all entry in the CEL log"""
        status_write('\nClearing SEL...')
        cmd = self.ipmitool + ' sel clear'
        error,output,returncode = self.runCMD(cmd)
        if returncode !=0:
            status_write("\nfailed to clear SEL...\nCmd: %s \nError: %s \nOutput: %s\n" %(cmd,error,output))
        else :
            status_write("Done\n")

    def getCEL(self):
        info = ''
        try:
            cel = telnetlib.Telnet(self.imm_ip)
            cel.read_until('login :')
            cel.write('USERID'+'\r\n')
            cel.read_until('Password:')
            cel.write('PASSW0RD'+'\r\n')
            #START READ LOOP
            while True:
                cellInfo = cel.read_until('system>')
                cel.write('readlog'+'\r\n')
                if cellInfo not in info:
                    info = info+cellInfo
                else: break
            cel.read_until('system>')
            cel.write('exit'+'\r\n')
            status_write('#'*100)
            status_write('\nCEL:\n%s' % str(info))
            status_write('#'*100)
        except (socket.error) as e:
            status_write("Seems like telnet seesion has been closed. Used ip: %s" %self.imm_ip)
        return info

    def getVPD(self):
        """Gets the Vital Product Data for the firmware versions from the IMM
        return: Multiline string containg imm,dsa,fpga,and uefi versions
        """
        vpd = ''
        vpdlist = []
        status_write("\nGetting firmware VPD...")
        try:
            cel = telnetlib.Telnet(self.imm_ip)
            cel.read_until('login :')
            cel.write('USERID'+'\r\n')
            cel.read_until('Password:')
            cel.write('PASSW0RD'+'\r\n')
            cel.read_until('system>')
            cel.write('vpd fw'+'\r\n')
            vpd = cel.read_until('system>')
            cel.write('exit'+'\r\n')
            status_write("Done\n")
            for items in vpd.split('\n'):
                if "IMM" in items or "UEFI" in items or "DSA" in items or "FPGA" in items:
                    vpdlist.append(items.strip('\r'))
                    status_write("%s \n" %items)
        except (socket.error) as e:
            status_write("Seems like telnet seesion has been closed. Used ip: %s" %self.imm_ip)
        return vpdlist


    def getSEL(self):
        """Prints the current SEL log to the status file
        return: it returns the SEL log as a string
        """
        info = ''
        cmd = self.ipmitool+' sel list'
        error,output,returncode = self.runCMD(cmd)
        if returncode !=0: status_write('\nfailed to get SEL')
        else:
            for line in str(error+output).split():
                if 'Firmware Progress' not in line:
                    info = info+line
        status_write('*'*100)
        status_write('\n\nSEL LOG\n%s' % str(info))
        status_write('*'*100)
        return info

    def checkCEL(self,log):
        """Check the Chasis Event Log for and error
        param: log -> log to be checked as string
        return: returns nothing but will fail test if there is an error
        """
        values = re.search(" [E] ",log)
        if values : status_write("\nThere is an error in the IMM log \n TEST FAILED")

    def checkSEL(self,log):
        """Check the SEL Log for and error
        param: log -> log to be checked as string
        return: returns nothing but will fail test if there is an error
        """
        lowercaseLog = log.lower()
        if ("error" in lowercaseLog) or ("fail" in lowercaseLog):
            status_write("\nThere is an error in the SEL log \n TEST FAILED")

    def check4Multinode(self):
        pass

    def checkABR(self):
        """Check to see if an ABR has occured and if using primary
        or secondary UEFI
        returns: returns nothing but updates the status file and cause test to fail if errrors
        """
        status_write("\nChecking if an ABR has occurred...")
        cmd = self.ipmitool + " raw 0x3a 0x1c 0x02"
        output,error,returncode = self.runCMD(cmd)
        if returncode == 0:
            if '00' in output:
                status_write("Done --> Using primary UEFI\n")
            else :
                status_write("Error --> Using backup UEFI \n output: %s \n error: %s \nTEST FAILED" %(output,error))
        else:
            status_write("Unable to check ABR\n ")


    def checkPort(self,ip,port):
        pass

    def checkUsbOverLan(self):
        pass

    def checkPort(self,ip,port):
        """Checks to see if the port of a givin ip address is open
        param: ip -> ip address  to be checked
        param: port -> port number to be checked
        return: returns True if the port is open otherwhise returns false
        """
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.connect((ip, int(port)))
            s.shutdown(2)
            return True
        except:
            return False

    def checkLED(self):
        status_write('\nChecking SENSOR/LED status...')
        #SENSORS
        LED = {'Fault'            :0x00, \
               'Post OK'          :0x02, 'Info'             :0x03,\
               'CPU Mismatch'     :0x06, 'CPU'              :0x10,\
               'VRM'              :0x11, 'Power Supply'     :0x12,\
               'DASD'             :0x13, 'FAN'              :0x14,\
               'DIMM'             :0x15, 'NMI'              :0x19,\
               'Non Redundant'    :0x1A, 'Over Spec'        :0x1B,\
               'Over Temp'        :0x1C, 'Diagnostic Card'  :0x1D,\
               'Service Processor':0x1E, 'Any PCI'          :0x20,\
               'Activity'         :0x21, 'Non Optimal'      :0x22,\
               'CPU 1'            :0x30, 'CPU 2'            :0x31,\
               'CPU 3'            :0x32, 'CPU 4'            :0x33,\
               'CPU 5'            :0x34, 'CPU 6'            :0x35,\
               'CPU 7'            :0x36, 'CPU 8'            :0x37,\
               'VRM 1'            :0x38, 'VRM 2'            :0x39,\
               'VRM 3'            :0x3A, 'VRM 4'            :0x3B,\
               'VRM 5'            :0x3C, 'VRM 6'            :0x3D,\
               'VRM 7'            :0x3E, 'VRM 8'            :0x3F,\
               'Power Supply 1'   :0x40, 'Power Supply 2'   :0x41,\
               'Power Supply 3'   :0x42, 'Power Supply 4'   :0x43,\
               'DASD 1'           :0x44, 'DASD2'            :0x45,\
               'Fan 1'            :0x50, 'Fan 2'            :0x51,\
               'Fan 3'            :0x52, 'Fan 4'            :0x53,\
               'Fan 5'            :0x54, 'Fan 6'            :0x55,\
               'Fan 7'            :0x56, 'Fan 8'            :0x57,\
               'Fan 9'            :0x58, 'Fan 10'           :0x59,\
               'Fan 11'           :0x5A, 'Fan 12'           :0x5B,\
               'Fan 13'           :0x5C, 'DIMM 1'           :0x60,\
               'DIMM 2'           :0x61, 'DIMM 3'           :0x62,\
               'DIMM 4'           :0x63, 'DIMM 5'           :0x64,\
               'DIMM 6'           :0x65, 'DIMM 7'           :0x66,\
               'DIMM 8'           :0x67, 'DIMM 9'           :0x68,\
               'DIMM 10'          :0x69, 'DIMM 11'          :0x6A,\
               'DIMM 12'          :0x6B, 'DIMM 13'          :0x6C,\
               'DIMM 14'          :0x6D, 'DIMM 15'          :0x6E,\
               'DIMM 16'          :0x6F, 'PCI 1'            :0x70,\
               'PCI 2'            :0x71, 'PCI 3'            :0x72,\
               'PCI 4'            :0x73, 'PCI 5'            :0x74,\
               'PCI 6'            :0x75}

        cmd = self.ipmitool+' raw 0x3a 0xc0 0x00 '
        for key,value in LED.iteritems():
            command = cmd+str(value)
            error,output,returncode = self.runCMD(command)
            if returncode !=0:
                if 'Parameter out of range' not in error+output:
                    status_write('\nfailed to retrieve '\
                    +'sensor data for %s\nREASON:%s' % (key,error+output))
            else:
                if '00' in str(error+output).split()[1].lower() or 'ret = 0' \
                in str(error+output):pass
                else:
                    status_write('LED/SENSOR '\
                    +'ERROR:%s\nRAW OUTPUT:%s\nTEST FAILED' % (key,error+output))
                    sys.exit()
        status_write("Done\n")

    def runCMD(self, cmd,**kwargs):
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

    def initializeIPMI(self):
        cmd = '/etc/init.d/ipmi start'
        status_write("\nStarting IPMI drivers...")
        output,error,returncode = self.runCMD(cmd)
        if returncode != 0:
            status_write('\nfailed to start ipmi...\nREASON:%s' % error)
        else:
            status_write('Done\n')

    def copyTools(self):
        """copy over ipmitool and required dynamic libraries to c:\ """
        cmd1 = "copy /Y c:\\python\\ipmitool.exe c:\\"
        cmd2 = "copy /Y c:\\python\\*.dll c:\\"
        rc1 = self.runCMD(cmd1, rcOnly=True)
        rc2 = self.runCMD(cmd2, rcOnly=True)
        if rc1 or rc2:
            status_write("\nUnable to copy over ipmitools rc1:%s rc2:%s \n Error: %s \nOutput: %s\nTEST FAILED" %(str(rc1),str(p.returncode),error,output))

    def status_write(self):
        pass

def status_write(message):
    open("kito.log","a").write(message)

def main():
    print "Hello kito this is a test"
    wbto = TestObject("10.10.253.71")
    wbto.dumpDebugInfo()

if __name__ == "__main__":
    main()