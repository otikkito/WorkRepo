# This script will check a subnet for DNS hostnames. If a hostname is not found, the script will then ping the IP address to make sure it is truly available
import subprocess
import ipaddress
import os
import sys

print('')
print('Free IP Finder Script')
print('')
print('This script will check a subnet for DNS hostnames. If a hostname is not found, the script will then ping the IP address to make sure it is truly available')
print('Note: script should be executed as root user')
print('')
# Prompt the user to input a network address
network = input("Enter a network address (ex.192.168.1.0/24): ")
# Create the network
ip_list = ipaddress.ip_network(network)
# Get all hosts on that network
hosts = list(ip_list.hosts())
# Create lists for pings and DNS entries
no_ping_no_dns = []
no_dns = []
print('')
print('Gathering DNS information...')
# For each IP addres in the subnet run the host command with subprocess.popen
for i in range(len(hosts)):
    output = subprocess.Popen(['host', str(hosts[i])], stdout=subprocess.PIPE).communicate()[0]
    if "domain name pointer" in output.decode('utf-8'):
        output = open('/dev/null', 'w')
        sys.stout = output
    else:
        dirty_out = output.split()[1]
        decoded = dirty_out.decode('utf-8')
        stripped = decoded.rstrip('.in-addr.arpa.')
        first, second, third, fourth = str(stripped).split('.')
        broken = [fourth, third, second, first]
        separator = '.'
        final_output = separator.join(broken)
        no_dns.append(str(final_output))
        num1 = len(no_dns)
print('')
print('Checking IPs for pingability...This may take a few minutes for larger subnets...')
print('')
# For each IP address in the no_dns list, run the ping command with subprocess.popen
for i in range(len(no_dns)):
    output = subprocess.Popen(['ping', '-c', '1', '-w', '2', '-W', '2', str(no_dns[i])], stdout=subprocess.PIPE).communicate()[0]
    if "Destination Host Unreachable" in output.decode('utf-8'):
        dirty_out = output.split()[2]
        decoded = dirty_out.decode('utf-8')
        stripped = decoded.rstrip(')')
        final_output = stripped.lstrip('(')
        no_ping_no_dns.append(str(final_output))
#       print((final_output), "DEAD")
    elif "100% packet loss" in output.decode('utf-8'):
        dirty_out = output.split()[2]
        decoded = dirty_out.decode('utf-8')
        stripped = decoded.rstrip(')')
        final_output = stripped.lstrip('(')
        no_ping_no_dns.append(str(final_output))
#       print((final_output), "DEAD")
    else:
        output = open('/dev/null', 'w')
        sys.stout = output
num2 = len(no_ping_no_dns)
# write the list to a file called free_ips.txt
with open('/root/free_ips.txt', 'w') as f:
    for item in no_ping_no_dns:
        f.write("%s\n" % item)
print('')
print('IPs without hostnames: ', num1)
print('IPs without hostnames that are not pingable, i.e. truly available: ', num2)
print('')
print('List of truly available IP addresses has been written to /root/free_ips.txt')
