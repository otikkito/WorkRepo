'''
Created on Dec 28, 2009

@author: Administrator
'''
#REMOTE
#SSH

from remote_start import status_write
import sys, os, time, subprocess, telnetlib, re, paramiko, socket

class IMMFlashUpRemote():
    '''
    Performs an out-of-band IMM flash Up
    '''

    def __init__(self):
        '''
        Constructor
        '''
    def parseInputs(self, queueName, inputs):
        inputs={"Current Code": "", "New Code": "", "AMM IP": "", "10.10": "", "password": "", "slot": ""}
        
        inputs["AMM IP"]=queueName.split('-')[0]
        status_write(inputs["AMM IP"])
        inputs["slot"]=queueName.split('-')[1]
        inputs["Current Code"]=self.findCurrentCode(inputs["AMM IP"], inputs["slot"])
        
        status_write(inputs["Current Code"])
        return
                                                      
    def findCurrentCode(self, ammIP, slotNum):
        amm=paramiko.SSHClient()
        amm.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        #amm.load_system_host_keys()
        try:
            amm.connect(ammIP,username="USERID", password="PASSW0RD")
        except (parmiko.SSHException, socket.error) as e:
            status_write(str(e))
            
        (stdin, stdout, stderr)=amm.exec_command("env -T blade["+slotNum+"]")
        command=str(stdout.read())
        status_write(command)
        status_write("running next command")
        (stdin, stdout, stderr)=amm.exec_command("info")
        bladeInfo=stdout.read()
        status_write(str(stderr.read()))
        status_write(bladeInfo)
        amm.exec_command("exit")
        match=re.findall("\S*YUOO.*", bladeInfo)
        
        status_write(str(match))
        amm.close()
        '''for e in match:
            status_write(e)'''
        if match==None or match=="":
            status_write("TEST FAILED")
        currentCode="YUOO" + str(match)
        return currentCode
        
        
        
def main(argv):
    IMMFlash=IMMFlashUpRemote()
    inputs=IMMFlash.parseInputs(sys.argv[1],sys.argv[3])
    
    status_write("TEST PASSED")
    
if __name__=="__main__":
    main(sys.argv[1:])

    
        