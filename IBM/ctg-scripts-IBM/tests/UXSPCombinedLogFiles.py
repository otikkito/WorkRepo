#!/usr/bin/python

# Script to gather log files into a single shared drive for ease of use
# by UXSP group.
#
# Log run should be stored in the following directory structure
#
# <remote_log_share/log_files/<tester>/<date>/<machine codename>/<log run>
#
# <remote_log_share> = share drive mount point
# <tester> = name of tester running this instance
# <date> = date of run in YYYYMMDD format
# <machine codename> = type of machine test is run on (e.g. Hammerhead, Piranha,
#     Ghidora, etc)
#
# <log run> = the IBM_support folder with a number incremented for each run
#             e.g. IBM_support-1, IBM_support-2, IBM_support-n
#
# Assumptions:
#     machine and IP are stored in Qtester database
#     if script is run through Qtester (default) then
#        argv[3] is where my options are with options separated by ','
#        do NOT used spaces
#
# Command line arguments accepted:
#    tester =  tester name with no spaces e.g. wilc
#    type = machine type with no spaces e.g. Hammerhead
#
#  example:   tester=wilc,type=Hammerhead
#

__author__="Wil Coulbourn"
__date__ ="$May 18, 2010 1:25:19 PM$"

import commands
import os
import shutil
#import socket
import sys
import time
from kickstart_script import status_write
# Set current date for log run
log_date = time.strftime('%Y%m%d')

#-----------
# this section commented out for now due to inconsistencies obtaining
# machine type from MySQL between windows and linux
#-----------
#
# Set machine type to machine codename
# example SQL query to get machine type:
# mysql -h 10.10.201.110 -u root -E automated -e "SELECT * FROM info WHERE
# ip = '10.10.253.72' LIMIT 1"

#system_ip = socket.gethostbyname(socket.gethostname())
#sql_query = 'mysql -h 10.10.201.110 -u root -E automated -e \
# "select server_name from info where ip = \'' + system_ip + '\'"'
#machine_info = commands.getstatusoutput(sql_query)
#machine_type = machine_info[1].split(':')
#machine_type = machine_type[1].strip()
#-----------
# end MySQL section
#-----------

# Evaluate command line options and assign to dictionary
scriptargs = sys.argv[3].split(',')
scriptoptions = dict()
for elem in scriptargs:
    x = elem.split('=')
    scriptoptions[x[0]] = x[1]

# Check if system is Linux/VMware or Windows

if 'linux' in sys.platform:
    ostype = 'linux'
elif 'win' in sys.platform:
    ostype = 'windows'
    
# mount remote log directory to appropriate location
# checking each directory level to ensure it exists and attempt creation
# if it does not.
# Finally set complete_log_path
if ostype == 'linux':
    # Linux based system 
    # Set directories and mount remote logs share
    log_dir = '/var/log/IBM_Support/'
    mountpoint = '/opt/uxsp/'
    remote_basepath = mountpoint + 'log_files'
    if os.path.isdir(mountpoint): pass
    else:
        try: os.mkdir(mountpoint)
        except OSError: print 'Cannot create directory'
    if os.path.ismount(mountpoint): pass
    else:
        try: os.popen("mount //10.10.1.8/uxsp /opt/uxsp -o \
        user=uxsp,pass=uxsp")
        except OSError: status = 'Could not mount remote log directory'
    if os.path.isdir(remote_basepath): pass
    else:
        try: os.mkdir(remote_basepath)
        except OSError: print 'Cannot create directory: ' + remote_basepath
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester']):
        pass
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'])
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester']
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
    os.path.sep + log_date): pass
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
        os.path.sep + log_date)
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester'] + os.path.sep + log_date
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
    os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']):
        complete_log_path = remote_basepath + os.path.sep + scriptoptions['tester'] +\
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type'])
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester'] + os.path.sep + log_date + \
        os.path.sep + scriptoptions['machine_type']
        complete_log_path = remote_basepath + os.path.sep + scriptoptions['tester'] +\
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']

elif ostype == 'windows':
    # Set directories and mount remote logs share
    log_dir = 'c:\\IBM_Support'
    mountpoint = 'U:'
    remote_basepath = mountpoint + os.path.sep + 'log_files'

    if os.path.ismount(mountpoint): pass
    else:
        status_write("\nMounting uxsp drive")
        try: os.system('net use U: \\\\10.10.1.8\\uxsp uxsp /USER:uxsp')
        except OSError: status_write('Could not mount UXSP share drive. \nTEST FAILED')
        
    if os.path.isdir(remote_basepath): pass
    else:
        try: os.mkdir(remote_basepath)
        except OSError: print 'Cannot create directory: ' + remote_basepath
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester']): pass
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'])
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester']
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
    os.path.sep + log_date): pass
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'] +\
        os.path.sep + log_date)
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester'] + os.path.sep + log_date
    if os.path.isdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
    os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']):
        complete_log_path = remote_basepath + os.path.sep + scriptoptions['tester'] + \
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']
    else:
        try: os.mkdir(remote_basepath + os.path.sep + scriptoptions['tester'] + \
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type'])
        except OSError: print 'Cannot create directory: ' + remote_basepath + \
        os.path.sep + scriptoptions['tester'] + os.path.sep + log_date + \
        os.path.sep + scriptoptions['machine_type']
        complete_log_path = remote_basepath + os.path.sep + scriptoptions['tester'] + \
        os.path.sep + log_date + os.path.sep + scriptoptions['machine_type']

# Do the log file copy and unmount share
if ostype == 'linux':
    # Linux based system file copy
    if os.path.isdir(log_dir):
        # Find last log run for day
        # Increase directory number by 1 then copy local log directory
        # to new remote log directory
        log_dir_last = commands.getstatusoutput('ls -r ' + complete_log_path + \
        '| head -1')
        if log_dir_last[1].startswith('IBM'):
            log_number = log_dir_last[1].split('-')
            log_number[1] = int(log_number[1]) + 1
            log_dir_new = complete_log_path + os.path.sep + 'IBM_support-' + \
            str(log_number[1])
            try: os.mkdir(log_dir_new)
            except OSError: print 'Cannot create directory'
        else:
            log_dir_new = complete_log_path + os.path.sep + 'IBM_support-1'
            try: os.mkdir(log_dir_new)
            except OSError: print 'Cannot create directory'
        command = 'mv ' + str(log_dir) + '* ' + str(log_dir_new)
        if not os.system(command):
            status_write('\nTEST PASSED')
        else:
    	    print "Copy of log files failed"
            status_write('\nTEST FAILED')
    else:
        print "Local log directory does not exist"
        status_write('\nTEST FAILED')
elif ostype == 'windows':
    # Windows based system file copy

    if os.path.isdir(log_dir):
        # Find last log run for this day
        # increase the directory number and then copy local files
        # to new remote log directory
        #directory_list = sorted([d for d in os.listdir(complete_log_path) if \
        #os.path.isdir(complete_log_path + os.path.sep + d)], reverse=True)
        directory_list = [d for d in os.listdir(complete_log_path) if \
        os.path.isdir(complete_log_path + os.path.sep + d)] 
        if (len(directory_list) > 0):
            if directory_list[-1].startswith('IBM'):
                log_number = directory_list[-1].split('-')
                log_number[1] = int(log_number[1]) + 1
                log_dir_new = complete_log_path + os.path.sep + \
                'IBM_Support-' + str(log_number[1])
            else:
                log_dir_new = complete_log_path + os.path.sep + 'IBM_support-1'
        else:
            log_dir_new = complete_log_path + os.path.sep + 'IBM_support-1'
        if not shutil.move(str(log_dir), str(log_dir_new)):
            status_write('\nTEST PASSED')
        else:
            print "Copy of log files failed"
            status_write('\nTEST FAILED')
    else:
        print "Local log directory does not exist"
        status_write('\nTEST FAILED')