#python script to assert/deassert fan1 tach into logs
#REMOTE
import os
import sys
import time
import commands
from remote_start import status_write
time2 = time.ctime()

#this will run with current default values
status_write('this will run with current default values for:\n'+\
	     'fan1 present and fan2 present and will assert/\n'+\
	     'deassert these alerts.  For every de-assetion\n'+\
	     'there will be a corresponding email/snmp alert\n'+\
	     'generated if configured. ')
#ipadd=raw_input(str('Please enter the IP of the system you are testing: '))
#cycles=raw_input('how many cycles (one cycle equals 4 log entries) should this run: ')
args = sys.argv[3].split('@')
ipadd=args[0]
status_write('IP = %s' % str(ipadd))
cycles=args[1]
status_write('Cycles = %s' % str(cycles))


x=1
while x < cycles:
#    try:
		print ipadd
		retval, command_out=commands.getstatusoutput('ipmitool -H %s -U USERID -P PASSW0RD -I lanplus event "Fan1 Present" present deassert'% (ipadd))
		#print 'now on cycle: %s of %s' %(x, cycles)
		status_write('now on cycle: %s of %s' %(x, str(cycles)))
		print '\n'
		print time2
		status_write('waiting.......')
		time.sleep(1)
		if retval == 0:
		    print 'command was a success, here is the output %s' % (command_out)
	    	else:
	            print 'Command failed, here is why: %s' % (command_out)
	            status_write('Command failed, here is why: %s' % (command_out))
	
		retval, command_out=commands.getstatusoutput('ipmitool -H %s -U USERID -P PASSW0RD -I lanplus event "Fan1 Present" present assert'% (ipadd))
		print 'waiting.......'
		time.sleep(1)
		if retval == 0:
		    print 'command was a success, here is the output %s' % (command_out)
		    status_write('command was a success, here is the output %s' % (command_out))
	    	else:
	            print 'Command failed, here is why: %s' % (command_out)
	            status_write('Command failed, here is why: %s' % (command_out))
	
		retval, command_out=commands.getstatusoutput('ipmitool -H %s -U USERID -P PASSW0RD -I lanplus event "Fan2 Present" present deassert'% (ipadd))
		print 'waiting.......'
		time.sleep(1)
		if retval == 0:
		    print 'command was a success, here is the output %s' % (command_out)
		    status_write('command was a success, here is the output %s' % (command_out))
	    	else:
	            print 'Command failed, here is why: %s' % (command_out)
	            status_write('Command failed, here is why: %s' % (command_out))
	
		retval, command_out=commands.getstatusoutput('ipmitool -H %s -U USERID -P PASSW0RD -I lanplus event "Fan2 Present" present assert'% (ipadd))
		print 'waiting.......'
		time.sleep(1)
		if retval == 0:
		    print 'command was a success, here is the output %s' % (command_out)
		    status_write('command was a success, here is the output %s' % (command_out))
	    	else:
	            print 'Command failed, here is why: %s' % (command_out)
	            status_write('Command failed, here is why: %s' % (command_out))
		x +=1
		status_write('Test Running.....')
status_write('TEST PASSED')
print 'TEST FAILED'
sys.exit()
