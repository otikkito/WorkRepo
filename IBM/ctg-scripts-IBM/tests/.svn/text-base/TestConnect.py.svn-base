#REMOTE
#SSH

import paramiko, sys
from remote_start import status_write

def remoteConnect(address):
    ssh=paramiko.SSHClient()
    ssh.load_system_host_keys()
    ssh.connect(address, username="Administrator", password="Passw0rd" , look_for_keys=False)
    return ssh

def createFile(ssh):
    (stdin, stdout, stderr)=ssh.exec_command("cd /cygdrive/c")
    status_write(stdout.read())
    (stdin,stdout,stderr)=ssh.exec_command("pwd")
    status_write(stdout.read())
    (stdin,stdout,stderr)=ssh.exec_command("touch test.txt")
       
    (stdin, stdout, stderr)=ssh.exec_command('ls | grep test')
    
        
    if 'test' in stdout.read():
        
        
        status="TEST PASSED"
        ssh.exec_command('rm test.txt')
        ssh.exec_command('exit')
        status_write(status)
    else:
        ssh.exec_command('exit')
        status_write("TEST FAILED")
        
OS_IP=sys.argv[3]

child=remoteConnect(OS_IP)
createFile(child)
    
    