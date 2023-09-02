#! /usr/bin/python

__author__="Jeff M."

#REMOTE

#THIS SCRIPT REPORTS BACK THE AMBIENT TEMP OF THE SYSTEM EVERY 5 MINUTES
#SCRIPT HAS NO ACTUAL TEST PASSED TEST FAILED STATUS...SCRIPT WILL RUN INDEFINATLY


import os
import sys
import commands
import time
import re
from remote_start import status_write

class TempCycle():
 
    def compareReadings(s,temp):
        if os.path.exists('maxtemp.txt'):
            status_write('\nComparing temp readings...')
            maxtemp = open('maxtemp.txt').read()
            if int(temp) > int(maxtemp):
                status_write('\nNew Max temp reached: %s' % str(maxtemp))
                open('maxtime.txt','w').write(str(time.ctime()))
            else:
                if os.path.exists('maxtime.txt'):
                    tempTime = str(open('maxtime.txt').read())
                else:
                    tempTime = str(time.ctime())
                status_write('\nMax Temp: '\
                +'%s was reached at:%s' % (str(maxtemp),tempTime))
            
        else:
            open('maxtemp.txt','w').write(str(temp))
    #end
    
    def getMaxValue(s,reading):
        if 'Ambient Temp' in reading:
            try:
                currentTemp = re.findall('\S*Ambient.*',\
                reading)[0].split('|')[1].split(' ')[1]
                if currentTemp != '': 
                    s.compareReadings(currentTemp)
            except Exception as e: 
                status_write('\n'+str(e)+'\n')

    #end
            
    def getAmbientTemp(s):
        cmd = 'ipmitool -H '+s.IMMIP+' -U USERID -P PASSW0RD sdr | grep -i temp'
        status_write('-'*100)
        status_write('\nTEMP STATUS TIME:%s\n' % str(time.ctime()))
        returnCode,output = commands.getstatusoutput(cmd)
        status_write('\n'+str(output)+'\n')
        s.getMaxValue(output)
    #end

    def startIPMI(s):
        returnCode,output = commands.getstatusoutput('/etc/init.d/ipmi start')
        if returnCode != 0:
            status_write('\nfailed to start '\
            +'IPMI Reason: %s\nTEST FAILED' % output)
        else:
            status_write(output)
    #end

    
    def __init__(s,IMMIP):
        s.IMMIP = IMMIP
    #end

#end

def main():
    tempCycle = TempCycle(sys.argv[1].split('-')[0])
    status_write('\nSTARTNG TEMP TEST...')
    tempCycle.startIPMI()

    while True:
        tempCycle.getAmbientTemp()
        status_write('-'*100)
        status_write('\nsleeping...')
        time.sleep(5*60)


if __name__ == "__main__":
    main();
