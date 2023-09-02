#!/usr/bin/env python
#this will attempt to run several asu test's
#written by ken born for hp/sp
import os
import sys
import re
import time
import commands

working_dir = os.popen('cd ~/ ; pwd').read().rstrip("\n")
script_dir = (working_dir +"/script_logs")
log_file = script_dir+ "/asu_logfile.txt"
sys_info1 = os.popen('uname -a').read().rstrip("\n")
system_arch = re.search('x86_64', sys_info1)
global nodes
global output_all
global rsa_hostip 
global rsa_gatewy 
global rsa_hostsb 
global rsa_login1 
global bmc_netipsrc
global bmc_netip 
global bmc_ipsubnet
global bmc_ipdefgtwy
global bmc_user2name
global bmc_user2pass
global bmc_u2lanpriv
global bmc_u2serpriv
time2 = time.ctime()

if system_arch == None:
    print 'x32 system...'
    asu = "./asu"
else:
    print 'x64 system...'
    asu = "./asu64"

###########################
#defining script functions
###########################
#function to perform regex searches
def regex_string(regex_dir):
    global regex_out
    var = os.getcwd()
    var2 = os.popen('ls').read()
    var3 = str(var2)
    var4 = re.findall(regex_dir, var3)
    var4 = str(var4)
    regex_out = var4
    regex_out = str(regex_out)
    regex_out = regex_out.strip('[]')
    regex_out = regex_out[1:-1]
 #end regex


#function to determine multi node with asu
def multi_node():
    nodes = ''
    retval = ''
    while retval != 0:
        print 'determining number of nodes:'
        retval, output = commands.getstatusoutput(asu +' show BMC_NetworkIPAddress -n1')
        if retval == 0:
            retval = 1
            print 'single node'
            nodes = '1'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n2')
        if retval ==0:
            print 'two node'
            retval = 1
            nodes = '2'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n3')
        if retval ==0:
            print 'three node'
            retval = 1
            nodes = '3'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n4')
        if retval ==0:
            print 'four node'
            retval = 1
            nodes = '4'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n5')
        if retval ==0:
            print 'five node'
            retval = 1
            nodes = '5'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n6')
        if retval ==0:
            print 'six node'
            retval = 1
            nodes = '6'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n7')
        if retval ==0:
            print 'seven node'
            retval = 1
            nodes = '7'
            time.sleep(2)
            break
        retval, output = commands.getstatusoutput(asu +'show BMC_NetworkIPAddress -n8')
        if retval == 0:
            print 'eight node'
            retval = 1
            nodes = '8'
            time.sleep(2)
            break
        else:
            retval = 1
            print 'unable to determine number of nodes..'
            break
            exit()



#function to exit script
def exit():
    retval, output = commands.getstatusoutput('umount /media/nfs3')
    if retval == 0:
        print 'unmout success'
    else:
        print 'umount failed, here is why: ' +output
        print 'please unount manually...'
    print 'Script is now exiting.. goodbye.....'
    sys.exit()

#function to setup log(s)
def log_setup():
    #logging var(s)
    global web_name
    global web_name2
    global web_logger
    global web_status
    global web_complete
    global web_log
    global web_log2
    web_name = (sys.argv[1] + sys.argv[2])
    web_name2 = (sys.argv[0] + sys.argv[1] + sys.argv[2] + '.txt')
    web_name2 = web_name2.strip('/root/')
    web_name2 = (web_name2.strip('.py'))
    web_logger = ('/media/nfs3/')
    
    if os.path.exists(web_logger):
        print ' '
    else:
        os.mkdir('/media/nfs3')
    
    print 'web_name is \n' +web_name
    print 'web_name2 is \n' +web_name2
    print 'web_logger is \n' +web_logger
    
    os.system('umount /media/nfs3 >> ' + log_file +' 2>>' + log_file)
    os.system('mount 10.10.201.110:/ /media/nfs3  >>' + log_file +' 2>>' + log_file)
    
    web_status = ('var/www/html/status/')
    web_complete = ('var/www/html/complete/')
    web_log2 = ('var/www/html/logs/')
    web_log = (web_logger +web_status +web_name2)
    
    if os.path.exists(web_logger+web_log2+web_name):
        print(web_logger+ web_log2+ web_name + 'this is already here, continuing')
    else:
        os.mkdir(web_logger+web_log2 +web_name)
    
    return web_name, web_name2, web_logger, web_status, web_complete, web_log, web_log2

#function to write status to log
def log_status(status):

    if status.lower().find("fail") >=0 or status.lower().find("error") >=0 or  status.lower().find("pass") >=0:
        #if fail or error is found then script exits and writes complete
        #log to server
        weblog = open(web_log, 'a')
        weblog.write(time2 + '\n ' +status + '\n')
        weblog.close()
        print 'moving logs to server....'
        time.sleep(2)
        retval, output = commands.getstatusoutput('cp ' +web_log+ ' ' +web_logger+web_complete)
        if retval == 0:
            print 'copy of \n' +web_log+ ' to \n' +web_logger+web_complete+ '\n was a success...'
        else:
            print 'copy of \n' +web_log+ ' to \n' +web_logger+web_complete+ '\n was a fail\nhere is why:...\n'+output
        
        retval, output = commands.getstatusoutput('mv -f ' +web_log+ ' ' + web_logger+web_log2+web_name)
        if retval == 0:
            print 'move of \n' +web_log+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a success...'
        else:
            print 'move of \n' +web_log+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a fail\n here is why:...\n'+output
        
        
        retval, output = commands.getstatusoutput('mv -f ' +log_file+ ' ' +web_logger+web_log2+web_name)
        if retval == 0:
            print 'move of ' +log_file+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a success...'
        else:
            print 'move of ' +log_file+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a fail\nhere is why:...\n'+output

        exit()
    else:
        weblog = open(web_log, 'a')
        weblog.write(time2 + ' ' +status + '\nTEST RUNNING \n')
        weblog.close()

#end define script functions..
########################
########################
#starting asu functions
########################
########################

#asu reboot rsa
def rebootrsa():
    print 'Running asu reboot rsa.....'
    retval, output = commands.getstatusoutput(asu +' rebootrsa 2>> '+log_file)
    if retval == 0:
        print 'Asu rebootrsa was a success...'
        status = ('asu rebootrsa was a success')
        log_status(status)
            
    else:
        print 'Asu rebootrsa was a failure....'
        status = ('\n\n asu reboot rsa bombed \n\n'+outout)
        log_status(status)

#asu reset rsa
def resetrsa():
    print 'Running asu reset rsa.........'
    retval , output = commands.getstatusoutput(asu +' resetrsa 2>> ' +log_file)
    if retval == 0:
        print 'Asu resetrsa was a success...'
        status = ('Asu resetrsa was a success...')
        log_status(status)
        
    else:
        print 'Asu resetrsa was a failure....'
        status = ('\n\n asu resetrsa bombed...\n\n\n'+output)
        log_status(status)

#asu reboot bmc
def rebootbmc():
    print 'Running asu reboot bmc ...........'
    retval , output = commands.getstatusoutput(asu +' rebootbmc 2>> ' +log_file)
    if retval == 0:
        print 'Asu rebootbmc was a success...'
        status = ('Asu rebootbmc was a success...')
        log_status(status)
        
    else:
        print 'Asu rebootbmc was a failure....'
        status = ('\n\n asu reboot bmc bombed... \n\n\n'+output)
        log_status(status)
    
#asusetsp automated
def asutestsp():
    #chnge dir for automated asu
    os.chdir(script_dir)
    os.mkdir('asutestrsa')
    os.chdir('asutestrsa')
    print 'Running asutestsp automated.....'
    retval , output = commands.getstatusoutput('asutestsp')
    if retval == 0:
        print 'asutestsp was a success....'
        status = ('asutestsp was a success....')
        log_status(status)
        os.chdir(working_dir)
        
        
        retval, output = commands.getstatusoutput('cp -rf ' +script_dir+ 'asutestrsa' + ' ' +web_logger+web_complete)
        if retval == 0:
            print 'copy of \n' +script_dir+ 'asutestrsa'+ ' to \n' +web_logger+web_complete+ ' was a success...'
        else:
            print 'copy of \n' +script_dir+ 'asutestrsa'+ ' to \n' +web_logger+web_complete+ ' was a fail\nhere is why:...\n'+output
        
        
        
    else:
        print 'asutestsp was a failure...'
        status = ('\n\n'+output+'\n\n\n')
        log_status(status)

#asutestbmc automated
def asutestbmc():
    #chnge dir for automated asu
    os.chdir(script_dir)
    os.mkdir('asutestbmc')
    os.chdir('asutestbmc')
    print 'Running asutestbmc automated.........'
    retval , output = commands.getstatusoutput('asutestbmc')
    if retval == 0:
        print 'asutestbmc was a success....'
        status = ('asutestbmc was a success....')
        log_status(status)
        
        
        retval, output = commands.getstatusoutput('cp -rf ' +script_dir+ 'asutestbmc' + ' ' +web_logger+web_complete)
        if retval == 0:
            print 'copy of \n' +script_dir+ 'asutestbmc'+ ' to \n' +web_logger+web_complete+ ' was a success...'
        else:
            print 'copy of \n' +script_dir+ 'asutestbmc'+ ' to \n' +web_logger+web_complete+ ' was a fail\nhere is why:...\n'+output

        
        
    else:
        print 'asutestbmc was a failure...'
        status = ('\n\n'+output+'\n\n\n')
        log_status(status)


#function to get current info
def current_info():
    global rsa_hostip 
    global rsa_gatewy 
    global rsa_hostsb 
    global rsa_login1 
    global bmc_netipsrc
    global bmc_netip 
    global bmc_ipsubnet
    global bmc_ipdefgtwy
    global bmc_user2name
    global bmc_user2pass
    global bmc_u2lanpriv
    global bmc_u2serpriv

    ###RSA searches
    #rsa host ip address
    rsa_hostip = re.findall('RSA_HostIPAddress1=.*', output_all)
    rsa_hostip = str(rsa_hostip)
    rsa_hostip =  rsa_hostip.replace('=', ' ')
    rsa_hostip = rsa_hostip[2:-2]
    print rsa_hostip
    
    #rsa default gateway
    rsa_gatewy = re.findall('RSA_GatewayIPAddress1=.*', output_all)
    rsa_gatewy = str(rsa_gatewy)
    rsa_gatewy =  rsa_gatewy.replace('=', ' ')
    rsa_gatewy = rsa_gatewy[2:-2]
    print rsa_gatewy
    
    #rsa host ip subnetmask
    rsa_hostsb = re.findall('RSA_HostIPSubnet1=.*', output_all)
    rsa_hostsb = str(rsa_hostsb)
    rsa_hostsb =  rsa_hostsb.replace('=', ' ')
    rsa_hostsb = rsa_hostsb[2:-2]
    print rsa_hostsb
    
    #rsa login id1
    rsa_login1 = re.findall('RSAString_LoginId1=.*', output_all)
    rsa_login1 = str(rsa_login1)
    rsa_login1 =  rsa_login1.replace('=', ' ')
    rsa_login1 = rsa_login1[2:-2]
    print rsa_login1
    
    
    ###BMC searches
    #bmc network ip source
    bmc_netipsrc = re.findall('BMC_NetworkIPAddrSource=.*', output_all)
    bmc_netipsrc = str(bmc_netipsrc)
    bmc_netipsrc =  bmc_netipsrc.split('Address')[0]
    bmc_netipsrc = bmc_netipsrc[2:-1]
    print bmc_netipsrc
    
    #bmc network ip
    bmc_netip = re.findall('BMC_NetworkIPAddress=.*', output_all)
    bmc_netip = str(bmc_netip)
    bmc_netip =  bmc_netip.replace('=', ' ')
    bmc_netip = bmc_netip[2:-2]
    print bmc_netip
    
    
    #bmc network ip subnetmask
    bmc_ipsubnet = re.findall('BMC_NetworkIPSubnetMask=.*', output_all)
    bmc_ipsubnet = str(bmc_ipsubnet)
    bmc_ipsubnet =  bmc_ipsubnet.replace('=', ' ')
    bmc_ipsubnet = bmc_ipsubnet[2:-2]
    print bmc_ipsubnet
    
    #bmc default gateway
    bmc_ipdefgtwy = re.findall('BMC_NetworkIPDefaultGateway=.*', output_all)
    bmc_ipdefgtwy = str(bmc_ipdefgtwy)
    bmc_ipdefgtwy =  bmc_ipdefgtwy.replace('=', ' ')
    bmc_ipdefgtwy = bmc_ipdefgtwy[2:-2]
    print bmc_ipdefgtwy
    
    #bmc usern02 name
    bmc_user2name = re.findall('BMC_User02Name=.*', output_all)
    bmc_user2name = str(bmc_user2name)
    bmc_user2name =  bmc_user2name.replace('=', ' ')
    bmc_user2name = bmc_user2name[2:-2]
    print bmc_user2name
    
    #bmc user02 password
    bmc_user2pass = re.findall('BMC_User02Passw0rd=.*', output_all)
    bmc_user2pass = str(bmc_user2pass)
    bmc_user2pass =  bmc_user2pass.replace('=', ' ')
    bmc_user2pass = bmc_user2pass[2:-2]
    print bmc_user2pass
    
    #bmc user02 lan priv level
    bmc_u2lanpriv = re.findall('BMC_User02LAN_Priv=.*', output_all)
    bmc_u2lanpriv = str(bmc_u2lanpriv)
    bmc_u2lanpriv =  bmc_u2lanpriv.replace('=', ' ')
    bmc_u2lanpriv = bmc_u2lanpriv[2:-2]
    print bmc_u2lanpriv
    
    #bmc user02 serial priv level
    bmc_u2serpriv = re.findall('BMC_User02Serial_Priv=.*', output_all)
    bmc_u2serpriv = str(bmc_u2serpriv)
    bmc_u2serpriv =  bmc_u2serpriv.replace('=', ' ')
    bmc_u2serpriv = bmc_u2serpriv[2:-2]
    print bmc_u2serpriv

    return rsa_hostip, rsa_gatewy, rsa_hostsb, rsa_login1, bmc_netipsrc, bmc_netip, bmc_ipsubnet,\
    bmc_ipdefgtwy,  bmc_user2name, bmc_user2pass, bmc_u2lanpriv, bmc_u2serpriv

#end asu searches


#set rsa/bmc back to detected values
def set_back_rsa():
    retval, output = commands.getstatusoutput(asu + ' set ' + rsa_hostip)
    if retval == 0:
        print (rsa_hostip + ' \nwrite success\n\n')
        status = (rsa_hostip + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +rsa_hostip + ' write bombed \n\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + rsa_gatewy)
    if retval == 0:
        print (rsa_gatewy + ' \nwrite success\n\n')
        status = (rsa_gatewy + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +rsa_gatewy + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + rsa_hostsb)
    if retval == 0:
        print (rsa_hostsb + ' \nwrite success\n\n')
        status = (rsa_hostsb + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +rsa_hostsb + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + rsa_login1)
    if retval == 0:
        print (rsa_login1 + ' \nwrite success\n\n')
        status = (rsa_login1 + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +rsa_login1 + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' rebootrsa ')
    if retval == 0:
        print ('rebootrsa write success\n\n')
        status = ('rebootrsa write success\n\n')
        log_status(status)
    else:
        status = ('rebootrsa write bombed\n\n'+output)
        log_status(status)
 
 
def set_back_bmc():   
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_netipsrc)
    if retval == 0:
        print (bmc_netipsrc + ' \nwrite success\n\n')
        status = (bmc_netipsrc + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +bmc_netipsrc + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_netip)
    if retval == 0:
        print (bmc_netip + ' \nwrite success\n\n')
        status = (bmc_netip + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +bmc_netip + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_ipsubnet)
    if retval == 0:
        print (bmc_ipsubnet + ' \nwrite success\n\n')
        status = (bmc_ipsubnet + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = ('\n\n' +bmc_ipsubnet + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_ipdefgtwy)
    if retval == 0:
        print (bmc_ipdefgtwy + ' \nwrite success\n\n')
        status = (bmc_ipdefgtwy + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = (bmc_ipdefgtwy + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_user2name)
    if retval == 0:
        print (bmc_user2name + ' \nwrite success\n\n')
        status = (bmc_user2name + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = (bmc_user2name + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_user2pass)
    if retval == 0:
        print (bmc_user2pass + ' \nwrite success\n\n')
        status = (bmc_user2pass + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = (bmc_user2pass + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_u2lanpriv)
    if retval == 0:
        print (bmc_u2lanpriv + ' \nwrite success\n\n')
        status = (bmc_u2lanpriv + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = (bmc_u2lanpriv + ' \nwrite bombed\n\n'+output)
        log_status(status)
    
    retval, output = commands.getstatusoutput(asu + ' set ' + bmc_u2serpriv)
    if retval == 0:
        print (bmc_u2serpriv + ' \nwrite success\n\n')
        status = (bmc_u2serpriv + ' \nwrite success\n\n')
        log_status(status)
    else:
        status = (bmc_u2serpriv + ' \nwrite bombed\n\n'+output)
        log_status(status)
   

    retval, output = commands.getstatusoutput(asu + ' rebootbmc ')
    if retval == 0:
        print ('rebootbmc write success\n\n')
        status = ('rebootbmc write success\n\n')
        log_status(status)
    else:
        status = ('rebootbmc write bombed\n\n'+output)
        log_status(status)

#end set_back

################
#end test functions
################

########################
########################
#continuing script setup
########################
########################
log_setup()
os.chdir(working_dir+'/linux/asu')
print(os.getcwd())
regex_dir = "\d\d."
regex_string(regex_dir)
os.chdir(regex_out)
os.getcwd()
os.system('ls')
os.system('chmod +x asu*')

retval, output_all = commands.getstatusoutput(asu +' show all')
current_info()
multi_node()
if retval ==0:
    print 'Asu information collection a success....'
    #check for rsa, bmc info in var
    rsa = 'rsa'
    bmc = 'bmc'
    if rsa in output_all.lower():
        print 'found rsa in output...'
        print 'continuing....'
	print sys.argv[3]
        #run rsa asu functions
    
        if sys.argv[3] == '1':
            print 'running non-automated asu tests...'
            rebootrsa()
            resetrsa()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_rsa()
            status = ('\nrsa has finished')
            log_status(status)
            x = 1
                
        if sys.argv[3] == '2':
            print 'running only automated asu tests...'
            asutestsp()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_rsa()
            status = ('\nrsa has finished')
            log_status(status)
            x = 1
        
        
        if sys.argv[3] == '3':
            print 'running all asu tests...'
            rebootrsa()
            resetrsa()
            asutestsp()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_rsa()
            status = ('\nrsa has finished')
            log_status(status)
            x = 1
    else:
        print 'did not find rsa continuing...'
        status = ('did not find rsa in output...')
        log_status(status)
    
    if bmc in output_all.lower():
        print 'found bmc in output...'
        print 'continuing..'
        #run bmc functions..
        
        if sys.argv[3] == '1':
            print 'running non-automated asu tests...'
            rebootbmc()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_bmc()
            status = ('\nbmc has finished')
            log_status(status)
            y = 1
        
        
        if sys.argv[3] == '2':
            print 'running only automated asu tests...'
            asutestbmc()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_bmc()
            status = ('\nbmc has finished')
            log_status(status)
            y = 1
        
        if sys.argv[3] == '3':
            print 'running all asu tests...'
            rebootbmc()
            asutestbmc()
            os.chdir(working_dir+'/linux/asu')
            print(os.getcwd())
            regex_dir = "\d\d."
            regex_string(regex_dir)
            os.chdir(regex_out)
            set_back_bmc()
            status = ('\nbmc has finished')
            log_status(status)
            y = 1
    else:
        print 'did not find bmc in output continuing....'
        status = ('did not find bmc in output........')
        log_status(status)

    if rsa not in output_all.lower() and bmc not in output_all.lower():
        print 'bmc and rsa not found in output, information was collected'
        print 'but no info for the bmc and rsa was present...goodbye...'
        status = ('\n\n'+output+'\n\n\nTEST FAILED')
        log_status(status)
        exit()
else:
    print 'Unable to collect asu information....goodbye.....'
    status = ('\n\n'+output_all+'\n\n\nTEST FAILED')
    log_status(status)
    exit()

if x == 1 or y == 1:
    print x
    print y
    status = ('\nTEST PASSED')
    log_status(status)


exit()
