#! /usr/bin/python


__author__="Ken Born"
__date__ ="$Jun 11, 2003 7:38:34 PM$"

import os
import sys
import shutil
import platform
import commands
import time
from subprocess import PIPE,Popen
from kickstart_script import status_write
global wrking_dir
passed = 'TEST PASSED'
failed = 'TEST FAILED'

immToSet = sys.argv[1].split('-')[0]


class Grab_asu():

    def mount(s):
        global code_dir
        if 'linux' in sys.platform:
            code_dir = '/mnt/server/tools'
            if os.path.isdir('/mnt/server/tools'): pass
            else:
                try: os.mkdir('/mnt/server/')
                except OSError: print 'directory exists'
                try: os.mkdir('/mnt/server/tools')
                except OSError: print 'directory exists'
                try: os.popen('mount 10.10.201.136:/mnt/backup/tools /mnt/server/tools')
                except OSError: status = 'Could not mount code dir\nTEST FAILED'
                
        else:
            code_dir = 'M:\\'
            try:  os.popen(r'net use m: \\10.10.201.136\tools')
            except OSError: status = 'Could not mount code dir\nTEST FAILED'
        return code_dir
    #end

    def copyAsu(s):

        global FileToCopy
        global wrking_dir
        
        if sysType == 'Linux':
            wrking_dir = '/root/tools/'
            asu_var = '/asu/'
        else:
            wrking_dir = 'c:\\tools\\'
            asu_var = '\\asu\\'

        if os.path.isdir (wrking_dir):
            pass
        else:
            os.mkdir(wrking_dir)
    
        var = os.listdir(code_dir+asu_var)
        var.sort()
        print var
        var = var[len(var)-1]
        print var
        FileCopy = os.listdir(code_dir+asu_var+var)
        for i in FileCopy:
            print 'this is it', i
            if sysType.lower() in i:
                if sysArch in i:
                    if 'ibm' in i:
                        if sysType == 'Linux':
                            FiletoCopy = code_dir+asu_var+var+'/'+i
                        else: 
                            FiletoCopy = code_dir+asu_var+var+'\\'+i
                        print FiletoCopy
                        try:shutil.copy(FiletoCopy, wrking_dir)
                        except Exception as e: print e
   #end

    def copyAsuAuto(s):

        global FileToCopy
        global wrking_dir

        if sysType == 'Linux':
            wrking_dir = '/root/tools/'
            asu_var = '/asu_automated/'
        else:
            wrking_dir = 'c:\\tools\\'
            asu_var = '\\asu\\asu_automated\\'

        if os.path.isdir (wrking_dir):
            pass
        else:
            os.mkdir(wrking_dir)

        var = os.listdir(code_dir+asu_var)
        var.sort()
        print var
        var = var[len(var)-1]
        print var
        FileCopy = os.listdir(code_dir+asu_var+var)
        for i in FileCopy:
            print 'this is it', i
            if sysType.lower() in i:
                if sysArch in i:
                    if 'ibm' in i:
                        if sysType == 'Linux':
                            FiletoCopy = code_dir+asu_var+var+'/'+i
                        else:
                            FiletoCopy = code_dir+asu_var+var+'\\'+i
                        print FiletoCopy
                        try:shutil.copy(FiletoCopy, wrking_dir)
                        except Exception as e: print e
   #end

    def Linstaller(s):
        
        os.chdir(wrking_dir)


        if sysType == 'i686':
            status_write( 'x32 system...')
            status_write('Untarring asu...')
            status_write('#############starting asu untar############### \n')
            #untar file
            retval, output = commands.getstatusoutput('tar zxvf ibm*_i*.tgz')
            if retval == 0:
                status_write('untar was a success\n%s' %output)
            else: pass
                #status_write('untar failed\n%s\nTEST FAILED' %output)

            #chmod files
            retval, output = commands.getstatusoutput('chmod +x *')
            if retval == 0:
                status_write('chmod was a success\n%s' %output)
            else:
                status_write('chmod failed\n%s\nTEST FAILED' %output)

            #copy into path
            retval, output = commands.getstatusoutput('cp asu* /usr/local/bin/')
            if retval == 0:
                status_write('untar was a success\n%s' %output)
            else:
                status_write('untar failed\n%s\nTEST FAILED' %output)
        else:
            status_write('x64 system...')
            status_write('Untarring asu...')
            #untar x64 asu
            retval, output = commands.getstatusoutput('tar zxvf ibm*_x*.tgz')
            if retval == 0:
                status_write('untar was a success\n%s' %output)
            else: pass
                #status_write('untar failed\n%s\nTEST FAILED' %output)

            #chmod files
            retval, output = commands.getstatusoutput('chmod +x *')
            if retval == 0:
                status_write('chmod was a success\n%s' %output)
            else:
                status_write('chmod failed\n%s\nTEST FAILED' %output)

            #copy into path
            retval, output = commands.getstatusoutput('cp asu* /usr/local/bin/')
            if retval == 0:
                status_write('untar was a success\n%s' %output)
            else:
                status_write('untar failed\n%s\nTEST FAILED' %output)


#            os.chdir(working_dir+'/asu_automated')
#            status_write('Starting rpmbuild on .src.rpm for ASU_automated')
#            #start asu rpm build
#            retval, asu1 = commands.getstatusoutput('rpmbuild --rebuild asu*.rpm')
#            if retval == 0:
#                status_write('Finished building .src.rpm starting rpm install')
#            else:
#                status_write('Build of src rpm has failed!!!\n%s\nTEST FAILED'%output)
#
#            asu2 = re.findall('.usr.*asutest-\d..*rpm', asu1)
#            asu2 = str(asu2)
#            asu2 = asu2[2:-2]
#            #rpm install of asu automated
#            retval2, other = commands.getstatusoutput('rpm -ivh %s' %asu2)
#            if retval2 == 0:
#                status_write('Finished installing rpm\n%s' %other)
#
#            else:
#                status_write('rpm installation has failed:\n%\nTEST FAILED' %other)
#
#            status_write('finished installing ASU tool(s)')
#            #finished installing ASU tool(s)
#        #end
    
    def winstaller(s):

        
        os.chdir(wrking_dir)

        if sysArch == 'i686':
            for i in os.listdir(wrking_dir):
                if '.exe' in i and sysType.lower() in i:
                    cmd = i+' /o'
                    p = Popen(cmd,stdin=PIPE,stdout=PIPE,stderr=PIPE,shell=True)
                    p.wait()
                    error = p.stderr.read()
                    output = p.stdout.read()
                    if error == '':
                        status_write ('command was a sucess\n%s' %output)
                    else: status_write ('command was a fail\n%s' %output)
            os.chdir('\\asu_automated\\')
        else:
            for i in os.listdir(wrking_dir):
                if '.exe' in i and sysType.lower() in i:
                    print i
                    cmd = i+' /o'
                    p = Popen(cmd,stdin=PIPE,stdout=PIPE,stderr=PIPE,shell=True)
                    p.wait()
                    error = p.stderr.read()
                    output = p.stdout.read()
                    if error == '':
                        status_write('command was a sucess\n%s' %output)
                    else: status_write('command was a fail\n%s' %output)


    #end

#end

class Asu_run():

    def asuRunner(s, cmd):
        status_write('running command\n%s' %cmd)

        p = Popen(cmd,stdin=PIPE,stdout=PIPE,stderr=PIPE,shell=True)
        p.wait()
        error = p.stderr.read()
        output = p.stdout.read()
        p.wait()        
        if error != '':
            status_write('command failed\n%s' %error)
        else: status_write('command was a success!!\n%s' %output)
    #end

    def setBack(s, cmd):

        status_write('\n****************\nthis is the command to run\n%s' %(cmd))
        
        imm_hostip = (' set IMM.HostIPAddress1 %s' %immToSet)
        imm_gatewy = (' set IMM.GatewayIPAddress1 10.10.1.1')
        imm_ipsubnet = (' set IMM.HostIPSubnet1 255.255.0.0')
        imm_netipsrc = (' set IMM.DHCP1 Disabled')

        s.asuRunner(cmd+' loaddefault imm')
        time.sleep(60*10)
        s.asuRunner(cmd+imm_netipsrc)
        s.asuRunner(cmd+imm_hostip)
        s.asuRunner(cmd+imm_gatewy)
        s.asuRunner(cmd+imm_ipsubnet)
        s.asuRunner(cmd+ ' rebootimm')
        time.sleep(60*10)
        
        


def main():
    global sysArch
    global sysType
    grabber = Grab_asu()
    runner = Asu_run()
    commandList = []
    commandList = ['IMM.PowerRestorePolicy "Always Off"',
    'IMM.ThermalModePolicy Performance',
    'IMM.PowerOnAtSpecifiedTime 01:01:2010:01:01',
    'IMM.ShutdownAndPowerOff 1:1:1',\
    'IMM.PowerOnServer 1:1:1',
    'IMM.ShutdownAndRestart 1:1:1',
    'IMM.PXE_NextBootEnabled Enabled',
    'IMM.NodeUUID.1 0123456789012345',
    'IMM.NodeSerialNumber.1 1111111',
    'IMM.NodeChecksum.1 97FERestore',
    'IMM.NodePowerState.1 Stopped',
    'IMM.NodeLogicalID.1 0000000111234567',
    'IMM.NodePartitionFlags.1 01',
    'IMM.NodeStandaloneMode.1 EnabledRestore',
    'IMM.TimeZone GMT+0:00',
    'IMM.DST Yes',
    'IMM.IMMInfo_Name SN#asdfl',
    'IMM.IMMInfo_Contact None',
    'IMM.IMMInfo_Location ibm',
    'IMM.OSWatchdog 02:30',
    'IMM.LoaderWatchdog 02:30',
    'IMM.NTPAutoSynchronization Disabled',
    'IMM.NTPHost 10.10.1.2',
    'IMM.NTPFrequency 79',
    'IMM.LoginId.2 USERID2',
    'IMM.AuthorityLevel.2 "Custom"',
    'IMM.UserAccountManagementPriv.2 Yes',
    'IMM.RemoteConsolePriv.2 Yes',
    'IMM.RemoteConsoleDiskPriv.2 Yes',
    'IMM.RemotePowerPriv.2 Yes',
    'IMM.ClearEventLogPriv.2 Yes',
    'IMM.BasicAdapterConfigPriv.2 Yes',
    'IMM.AdapterConfigNetworkSecurityPriv.2 Yes',
    'IMM.AdvancedAdapterConfigPriv.2 Yes',
    'IMM.SNMPv3_AuthenticationProtocol.1 HMAC-MD5',
    'IMM.SNMPv3_PrivacyProtocol.1 CBC-DES',
    'IMM.SNMPv3_AccessType.1 Get',
    'IMM.SNMPv3_TrapHostname.1 Public',
    'IMM.User_Authentication_Method "LDAP first, then Local"',
    'IMM.LockoutPeriod 5',
    'IMM.WebTimeout "no timeout"',
    'IMM.AccountSecurity "Custom security settings"',
    'IMM.LoginPassword Enabled',
    'IMM.PasswordReuse "5 passwords"',
    'IMM.PasswordAge 90',
    'IMM.RetryLimit "4 times"',
    'IMM.EntriesDelay "2.5 minutes"',
    'IMM.RetryDelay "2.5 minutes"',
    'IMM.SNMPAlerts_CriticalAlert Enabled',
    'IMM.SNMPAlerts_WarningAlert Enabled',
    'IMM.SNMPAlerts_SystemAlert Enabled',
    'IMM.SerialRedirectionCLIMode1 "CLI disabled"',
    'IMM.SerialExitCLIKeySequence ^[Q',
    'IMM.SerialBaudRate 19200',
    'IMM.CIMOverHTTPPort 1111',
    'IMM.CIMOverHTTPSPort 1234',
    'IMM.HTTPPort 53',
    'IMM.SSLPort 26',
    'IMM.TelnetPort 234',
    'IMM.SSHPort 55',
    'IMM.SNMP_AgentPort 166',
    'IMM.SNMP_TrapPort 666',
    'IMM.RemoteConsolePort 2000',
    'IMM.LanOverUsb Disabled',
    'IMM.Network1 Disabled',
    'IMM.DHCP1 Enabled',
    'IMM.HostName1 IMM-00215E1198DD',
    'IMM.HostIPAddress1 10.10.69.253',
    'IMM.HostIPSubnet1 255.255.0.0',
    'IMM.GatewayIPAddress1 10.10.1.1',
    'IMM.SharedNicMode Shared',
    'IMM.DHCPAssignedHostname IMM-00215E1198DD',
    'IMM.DHCPAssignedHostIP1 0.0.0.0',
    'IMM.DHCPAssignedGateway1 0.0.0.0',
    'IMM.DHCPAssignedNetMask1 0.0.0.0',
    'IMM.DHCPAssignedDomainName 0.0.0.0',
    'IMM.DHCPAssignedPrimaryDNS1 0.0.0.0',
    'IMM.DHCPAssignedSecondaryDNS1 0.0.0.0',
    'IMM.DHCPAssignedTertiaryDNS1 0.0.0.0',
    'IMM.AutoNegotiate1 No',
    'IMM.LANDataRate1 "10M Ethernet"',
    'IMM.Duplex1 Half',
    'IMM.MTU1 1496',
    'IMM.MACAddress1 00:00:00:00:00:00',
    'IMM.BurnedInMacAddress 00:21:5E:11:98:DD',
    'IMM.SNMPv1Agent Enabled',
    'IMM.SNMPv3Agent Enabled',
    'IMM.SNMPTraps Enabled',
    'IMM.Community_AccessType.1 Set',
    'IMM.Community_AccessType.2 Set',
    'IMM.Community_AccessType.3 Set',
    'IMM.Community_Name.1 Public',
    'IMM.Community_Name.2 Public',
    'IMM.Community_Name.3 Public',
    'IMM.Community_HostIPAddress1.1 10.10.10.10',
    'IMM.Community_HostIPAddress1.2 10.10.10.10',
    'IMM.Community_HostIPAddress1.3 10.10.10.10',
    'IMM.Community_HostIPAddress2.1 10.10.10.10',
    'IMM.Community_HostIPAddress2.2 0.0.0.0',
    'IMM.Community_HostIPAddress2.3 0.0.0.0',
    'IMM.Community_HostIPAddress3.1 0.0.0.0',
    'IMM.Community_HostIPAddress3.2 0.0.0.0',
    'IMM.Community_HostIPAddress3.3 0.0.0.0',
    'IMM.DNS_Enable Disabled',
    'IMM.DNS_IP_Address1 0.0.0.0',
    'IMM.DNS_IP_Address2 0.0.0.0',
    'IMM.DNS_IP_Address3 10.10.10.10',
    'IMM.TelnetSessions 1',
    'IMM.SMTP_ServerName 10.10.1.7',
    'IMM.Select_LDAP_Servers "Use DNS to Find LDAP Servers"',
    'IMM.Domain_Source "Extract search domain from login ID"',
    'IMM.Search_Domain memberUid',
    'IMM.Service_Name ldap',
    'IMM.LDAP_Server1_HostName_IPAddress openldap.openldap.com:389',
    'IMM.LDAP_Server2_HostName_IPAddress openldap.openldap.com:389',
    'IMM.LDAP_Server3_HostName_IPAddress openldap.openldap.com:389',
    'IMM.Root_DN dc=openldap,dc=com',
    'IMM.UID_Search uid',
    'IMM.BindingMethod "Anonymous Bind"',
    'IMM.ClientDN cn=ldaptest1,ou=people,dc=openldap,dc=com',
    'IMM.RoleBasedSecurity Enabled',
    'IMM.ServerTargetName "not defined"',
    'IMM.GroupFilter Group1',
    'IMM.Group_Search_Attribute memberUid',
    'IMM.Login_Permission_Attribute userAuthorityLevel']


    if 'linux' in sys.platform:
        sysType = 'Linux'
    else: sysType = 'Win'
    if '32' in platform.architecture()[0]:
       sysArch = 'i686'
       grabber.mount()
       grabber.copyAsu()
    else:
        sysArch = 'x86-64'
        grabber.mount()
        grabber.copyAsu()

    if sysType == 'Linux':
        grabber.Linstaller()
    else:
        grabber.winstaller()

    if sysType == 'Linux':
        if sysArch == 'i686':
            cmd = './asu'
        else: cmd = './asu64'
    else:
        if sysArch == 'i686':
            cmd = 'asu.exe'
        else: cmd = 'asu64.exe'

    runner.setBack(cmd)
    for entry in commandList:
        runningcmd = cmd+' set '+entry
        runner.asuRunner(runningcmd)
    runner.setBack(cmd)
    status_write('TEST PASSED')
    


if __name__ == "__main__":
    main();

