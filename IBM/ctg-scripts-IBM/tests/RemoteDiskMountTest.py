#! /usr/bin/python

__author__="J. Marcom"
__date__ ="$Mar 30, 2010 12:23:40 PM$"


#IMPORTS
import os
import shutil
import re
import sys
import commands
import urllib
import platform
import time
import threading
from subprocess import Popen, PIPE
from kickstart_script import status_write, mount_code_dir


class Asu():
    
    def searchString(s,lvl):
        return 'ls '+mount_code_dir()+' | grep ibm '\
        +'| grep asu | grep '+lvl+' | grep linux | grep '\
        +platform.dist()[2].replace('_','-')\
        .replace('Tikanga','64').replace('Nahant Update 8','64')+' | grep .tgz'
    #end
    
    def asuFile(s,lvl):
        status_write('\nSearching for asu level:%s...' % lvl)
        string  = s.searchString(lvl)
        asuFile = os.popen(string).read()
        
        if asuFile != '': return asuFile
        else: status_write('\nCould not find code on server. '\
        +'Seach String used:%s\nTEST FAILED' % string)
    #end

    def grab(s,lvl):
        file = s.asuFile(lvl).strip('\n')
        status_write('\nGrabbing %s' % file)
        try: shutil.copy(mount_code_dir()+file,os.getcwd())
        except Exception as e:
            status_write('\nERROR:%s\nTEST FAILED' % str(e))
        return file
    #end

    def extract(s,file):
        status_write('\nExtracting %s...' % file)
        cmd = 'tar -zxvf '+file
        returnCode, output = commands.getstatusoutput(cmd)
        if returnCode is not 0:
            status_write('\nERROR:%s\nTEST FAILED' % output)
        else: status_write('\n'+output)
    #end

    def check4RdMountCommands(s):
        status_write('\nCheck for mount commands in extracted directory...')
        rdDirectory = re.findall('\S*rdcli..',str(os.listdir(os.getcwd())))[0]
        rdDirectory = str(rdDirectory).strip("'")
        status_write('\nFound Asu Remote Directory: %s' % str(rdDirectory))
        if rdDirectory is '':
            status_write('\nCould not find '\
            +'rdcli directory\nTEST FAILED')
        else:
            if 'rdmount' and 'rdumount' \
            in os.listdir(str(rdDirectory)):
                status_write('\nFound rdcli commands '\
                +'from extracted directory')
                return rdDirectory
            else:
                status_write('\nno rdcli commands in '\
                +'%s\nTEST FAILED' % str(rdDirectory))
    #end

#end

class Disk():

    def downloadISO(s):
        status_write('\nDowloading ISO image to use...please be patient')
        status_write('\nCopying ISO over to local Directory...')
        url = 'http://10.10.201.136/tools/legacy/dsl-4.4.10.iso'
        try: 
            urllib.urlretrieve(url, os.getcwd()+'/dsl-4.4.10.iso')
            status_write('\nDone!')
        except Exception as e:
            status_write('\nCopying ISO ERROR:%s\nTEST FAILED' % str(e))
    #end

    def mountRemoteISO(s):
        global mountCmd
        status_write('\nMounting remote ISO Please be patient...')
        mountCmd = './'+rdDir+'/rdmount -s '\
        +sys.argv[1].split('-')[0]+' -d dsl-4.4.10.iso -l USERID -p PASSW0RD > mount.txt'
        mounter.start()
        status_write('\nwaiting...')
        time.sleep(60)
        status_write('\nGetting output..')
        output = open('mount.txt').read()
        if 'Mapping success' not in output:
            status_write('\nRemote Mount failed. '\
            +'ERROR:%s\nCommand sent:%s\nTEST FAILED' %(output,mountCmd))
        else: 
            status_write('\nOutput:\n%s' % (output))
        
    #end
    
    def getCurrentMediaPaths(s):
        status_write('\nGetting list of connected devices...')
        return os.listdir('/media/')
    #end

    def setupDVDMountPoint(s):
        if os.path.isdir('/mnt/LocalDVD/') == False:
            try:os.mkdir('/mnt/LocalDVD/')
            except Exception as e:
                status_write('\nERROR:%s\nTEST FAILED' % str(e))
        #cdInfo = os.popen('cd-info').read()
        #device = re.findall('\S*location.*',\
        #str(cdInfo))[0].split(':')[1].strip(' ')
        if 'rhel' in sys.argv[2]: return '/dev/dvd-hda'
        else:
            info = os.popen('ls -la /dev/ | grep cd').readlines()[0].split()
            return '/dev/'+info[len(info)-1] 
    #end

    def mountDVD(s):
        device = s.setupDVDMountPoint()
        status_write('\nMounting DVD/CD on '\
        +'%s to separate mount point %s' % (device,'/mnt/LocalDVD/'))
        cmd = 'mount '+device+' /mnt/LocalDVD/'
        returnCode,output = commands.getstatusoutput(cmd)
        if returnCode is not 0:
            if 'is mounted' not in output:
                status_write('\nERROR:%s\nTEST FAILED' % output)
            else: status_write('\nDevice already mounted...')
        else: status_write('\nMounted Local disk...\noutput:%s' % output)
        return device
    #end
            
    def mountLocalDVD2Remote(s,device):
        global mountCmd
        status_write('\nMounting DVD to IMM Please be patient...')
        isoFile = device
        mountCmd = './'+rdDir+'/rdmount -s '\
        +sys.argv[1].split('-')[0]+' -d '+isoFile+' -l USERID -p PASSW0RD > mount.txt'
        status_write('\nMounting local device:%s to IMM' % isoFile)
        mounter.start()
        status_write('\nwaiting...')
        time.sleep(40)
        status_write('\nGetting output..')
        output = open('mount.txt').read()
        if 'Mapping success' not in output:
            status_write('\nRemote Mount failed. '\
            +'ERROR:%s\nCommand sent:%s\nTEST FAILED' %(output,mountCmd))
        else:
            status_write('\nOutput:\n%s' % (output))
        
    #end

    def umount(s,token):
        status_write('\nUmounting remote disk using token:%s' % token)
        cmd = './'+rdDir+'/rdumount '+token
        returnCode, output = commands.getstatusoutput(cmd)
        if returnCode is not 0:
            status_write('\nfailed to umount ISO. ERROR:%s\nTEST FAILED' %output)
        else:
            status_write('\nUmount Successful')
            return 'pass'
    #end

    def copyFileFromRemoteISO(s):
        status_write('\nCopying file from remote location..')
        path = '/media/KNOPPIX/boot/isolinux/'
        if 'rhel' in sys.argv[2]:
            try:
                os.mkdir('/media/KNOPPIX')
                os.system('mount /dev/dvd /media/KNOPPIX/')
            except Exception as e: status_write('\n'+str(e))
        try:
            shutil.copy(path+'linux24',os.getcwd())
            status_write('\nDone!..')
        except Exception as e:
            status_write('ERROR: copying from remote disk\n'\
            +'output:%s\nTEST FAILED' % str(e))
        return path+'linux24'
    #end
    
    def copyFileFromRemoteDVD(s,file,media,media2):
        status_write('\nCopying file from remote DVD mount...')
        try:remoteDisk = [device for device in \
        media2 if device.endswith('-1') or device.endswith('_')][0]
        except Exception as e: 
            status_write('\nCould not find local DVD or CD, '\
            +'ERROR:%s\nTEST FAILED' % str(e))

        path = '/media/'+remoteDisk+'/'
        status_write('\nCopying %s from %s' % (file,path))
        try: 
            shutil.copy(path+file,os.getcwd())
            return os.popen('md5sum '+file).read().split()[0]
        except Exception as e: status_write('\nfailed to copy file from '\
        +'remote disk. ERROR:%s\nTEST FAILED' % str(e))
    #end

    def getFileInfoFromLocalDVD(s):
        status_write('\nGetting file info from Local DVD...')
        fileList = os.listdir('/mnt/LocalDVD/')
        file = [item for item in fileList if \
        os.path.isfile('/mnt/LocalDVD/'+item)][0]
        status_write('\nUsing filename %s for comparison' % str(file))
        return file ,os.popen('md5sum /mnt/LocalDVD/'+file).read().split()[0]
    #end

    def checkMounts(s):
        status_write('\nGetting mount token...')
        cmd = './'+rdDir+'/rdmount -q'
        output = os.popen(cmd).read()
        if 'Token' in output:
            status_write('\n'+output)
            out = [word.split(':')[0].replace('Token ','') \
            for word in output.split('\n') if 'Token' in word][0]
            return out
        else: status_write('\nFailed to grab token '\
        +'data: Output:%s\nTEST FAILED' % output)
    #end

#end

class Validator():

    def fileRemote(s,file):
        checkNum  = '7c3498e3efe8cb93638331151d528fab'
        checkNum2 = os.popen('md5sum '+file).read().split()[0]

        if checkNum == checkNum2:
            status_write('\nCopied file matches checksum')
        else:
            status_write('\nCopied file checksum is different.\n'\
            +'Default Checksum:%s\nCopied File '% checkNum \
            +'Checksum:%s\n\nTEST FAILED' % checkNum2)
    #end

    def fileLocal(s,checkNum,checkNum2):
        if checkNum == checkNum2:
            status_write('\nCopied file matches checksum')
        else:
            status_write('\nCopied file checksum is different.\n'\
            +'Default Checksum:%s\nCopied File '% checkNum \
            +'Checksum:%s\n\nTEST FAILED' % checkNum2)
    #end

    def __init__(s):
        status_write('\nChecking file info...')

#end

class Mounter(threading.Thread):
    def run(s):
        status_write('\nRunning cmd:%s' % mountCmd)
        os.system(mountCmd)
    #end

    def __init__(s):
        threading.Thread.__init__(s)
#end
        

class Test:

    def runRemoteISOTest(s):
        status_write('\n'+('-')*100)
        disk.downloadISO()                           #DOWNLOAD ISO TO USE
        disk.mountRemoteISO()                        #MOUNT REMOTE ISO FILE
        status_write('\n'+('-')*100)
        token        = disk.checkMounts()            #GRAB ASU TOKEN DATA
        file2Check   = disk.copyFileFromRemoteISO()  #GET fIRST FILE IN ISO
        status_write('\n'+('-')*100)                 #FOR COMPARISON
        validate.fileRemote(file2Check)              #CHECK FOR DIFFERENCES
        status_write('\n'+('-')*100)
        return disk.umount(token)                    #UNMOUNT THE ISO FROM IMM
    #end

    def runLocalDVDTest(s):
        currentMedia = disk.getCurrentMediaPaths()   #GET LIST OF CONNECTED MEDIA
        status_write('\n'+('-')*100)
        device       = disk.mountDVD()               #MOUNT DVD TO /MNT POINT
        status_write('\n'+('-')*100)
        disk.mountLocalDVD2Remote(device)            #MOUNT LOCAL DVD TO IMM
        status_write('\n'+('-')*100)
        token        = disk.checkMounts()            #GRAB ASU TOKEN DATA
        newMediaList = disk.getCurrentMediaPaths()   #GET LIST OF NEW MEDIA
        file ,checkNum1    = disk.getFileInfoFromLocalDVD()#GET MD5SUM FOR
        status_write('\n'+('-')*100)
        checkNum2 = disk.copyFileFromRemoteDVD(file,currentMedia,newMediaList)
        validate.fileLocal(checkNum1, checkNum2)    #CHECK FOR DIFFERENCES
        status_write('\n'+('-')*100)
        return disk.umount(token)                    #UNMOUNT THE ISO FROM IMM
    #end

 


#end

def setup(lvl):
    global rdDir
    #GRAB AND SETUP ASU
    asuFile = asu.grab(lvl)
    asu.extract(asuFile)
    rdDir = asu.check4RdMountCommands()
    
#end

def testType(type):
    #RUNS DESIRED TEST BASED ON USER
    if   type is '1':
        state = test.runRemoteISOTest()
        if 'pass' in state:status_write('\nTEST PASSED')
    elif type is '2':
        state = test.runLocalDVDTest()
        if 'pass' in state:status_write('\nTEST PASSED')
    else:
        #state = test.runRemoteISOTest()
        #if 'pass' in state:status_write('\nRemote disk test passed...moving on')
        #state2 = test.runLocalDVDTest()
        #if 'pass' in state2:status_write('\nTEST PASSED')
        status_write('\n%s in not a valid selection.\nTEST FAILED' % type)
    sys.exit()
#end


def main():

    global asu
    global disk
    global validate
    global test
    global mounter


    #Define objects
    asu      = Asu()
    disk     = Disk()
    validate = Validator()
    test     = Test()
    mounter  = Mounter()

    #VARIABLES
    #EXAMPLE : asu=69f 1
    asuLvl = sys.argv[3].split('@')[0].split('=')[1]
    arg    = sys.argv[3].split('@')[1]

    setup(asuLvl)
    testType(arg)

#end


if __name__ == "__main__":
    main();
