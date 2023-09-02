#! /usr/bin/env python

__author__="J. Marcom"
__date__ ="$Aug 5, 2009 12:25:37 PM$"

from sets import pop
import shutil, os, platform, sys, time, commands
from xml.etree import ElementTree as ET


global IP
global run
global asu
global value_list
global test_type
x = 0

#IBM ASU IMM User/Auth Utility
#Created by J. Marcom
#set variables based on system arguements

for i in sys.argv[i]:
    sys.argv[i] = sys.argv[i].replace('@','') #strip '@' from all sys.args

run_type        = sys.argv[3].lower().replace('run=','')  #specified type of test SNMP, CLI, or ASU
run_test        = sys.argv[4].replace('test=','')          #UEFI/IMM/specifed test to run
specified_value = sys.argv[5].lower().replace('value=','')
change_back     = sys.argv[6].lower().replace('changeback=','')  #whether the value needs to be changed back to previous

#get version of asu to use based on OS

if '32bit' in platform.architecture()[0]:
    asu = './asu'
    arch = 'i686'
else:
    asu = './asu64'
    arch = 'x86-64'


def __grab_latest_asu():
    if os.path.ismount('/mnt/server'): #check to see if it is mounted
        print "determining latest asu..."
        file_list = os.popen('ls /mnt/server/codes | grep - i ibm | grep -i asut| grep -i linux | grep -i '+arch).read()
        file_ver = file_list[len(file_list)-1]
        retval, output = commands.getstatusoutput('cp /mnt/server/codes/'+file_ver)
        if retval == 0: status = "\nUsing asu file %s for test\nCode grab was successful" % file_ver
        __log_file_write(retval,output,status)
    else:
        os.mkdir('/mnt/server')
        os.popen('mount 10.10.201.110:/data/ /mnt/server/')
        __grab_latest_asu()
#end

def __log_file_write(retval, output, status):
    #redifine 
    #this check for logging path and writes to txt file
    global log_path
    global text_log
    log_path = os.getcwd()+'/IMM-UEFI-ValueChange-'+time.strftime("%b:%a:%b:%Y:%H")+'/'
    text_log = sys.argv[0].replace('.py','-')+sys.argv[1]+'-'+sys.argv[2]
    test_status = 'ReturnCode: %s\nOutput:\n%s\nStatus:\n%s\n' % (str(retval),output,status)
    if os.path.exists(log_path): pass
    else:
        os.mkdir(log_path)
    open(log_path+text_log,'a').writelines(test_status)

#end

def __config_value(i):
    #this function uses asu to view the current powercycle conditions
    if 'yes' in spec_val:
        retval, output = commands.getstatusoutput(asu+' set '+test_type+ ' '+str(specified_value))
    else:
        retval, output = commands.getstatusoutput(asu+' set '+test_type+ ' '+value_list[i])
    print output
    time.sleep(2)
    if retval == 0: status = "Passed"
    else: status = "Failed"
    __log_file_write(retval,output,status)
    print status
    __view_change(i) # view user authentication
    
#end
        
def __view_change(i):
    print "checking %s..." % test_type
    #this function uses asu to view the current powercycle conditions
    retval, output = commands.getstatusoutput(asu+' show '+test_type)
    print output
    time.sleep(2)
    if retval == 0: status = "Command Passed"
    else: status = "Command Failed"
    if str(value_list[i]) in output: status.append('\nRun PASSED')
    else: status.append('Run Failed')
    print status
    __log_file_write(retval,output,status)
    
#end

def __run_test(i):
    if 'y' in change_back:
        current_value = os.popen(asu+' show '+test_type).read() #get value before test
        value_list.append(current_value)
    __change_value(i)
    if 'Run Failed' in open(log_path+log_text).read(): print "ERROR FOUND!" #check status
    else: open(log_path+log_text,'a').write("\nTEST PASSED")
    os.popen('mount 10.10.201.110:web/ /mnt/')
    shutil.copy(log_path+log_text,'/mnt/complete')

#end

def __get_xml_data():
    shutil.copy('/mnt/server/Jeff/test_values.xml',os.getcwd())
    try:
        xml_doc = str(open('test_values.xml').read())
    except IOError:
        retval = 1
        output="Couldn't grab required xml file"
        status="TEST FAILED"
        log_file_write(retval, output, status)
    xml_data = ET.fromstring(xml_doc) #convert string to tree
    #build variables
    imm_run   = xml_data.find('.//IMM.'+str(sys.argv[4]))
    values    = xml_data.find('.//Value')
    value_list= []
    for values in imm_run:
        value_list.append(values.text)
    test_type = value_list[0]
    value_list = value_list[0].pop()
    str(test_type)
    return value_list, test_type

#end

global spec_val

if 'asu' in run_type:
    __grab_latest_asu()
    if 'none' in specified_value:
        __get_xml_data() #parse xml file for value changes
        for i in value_list:  #run test for every available change
            spec_val = ''
            __run_test(i)
    else: #just change to that specified value
        i = 0
        __get_xml_data()
        spec_val = 'yes'
        __run_test(i)
    

