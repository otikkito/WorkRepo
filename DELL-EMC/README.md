Hi,

Everything you’ll be troubleshooting regarding Networking is proprietary to the Data Domain and the deeper knowledge you have of TCP/IP, WAN/LAN. 
AD/CIFS/NFS the faster you can work cases and eventually advance straight to the NET Pool. You may ask the customer to have their Network team check their 
switches and router, we’ll troubleshoot up to the switch. We will never touch them. We use a proprietary RPM based OS that’s born off Linux, with all our 
commands for the DD baked in, which you will learn. We do have the ability to drop into BASH and from there it’s Pure Linux. Most of our Senior members 
use BASH for in depth troubleshooting. You will have a need to go in to BASH from time to time.

 

Some Net items you’ll eventually  be Troubleshooting:

Slow transfer speed for backup app to DD

Data Domain replication stuck or not moving

ETH4a showing no link light

Kerberos authentication

Multiple alerts on ETH8d /4a – Something that’s possibly HW related would need to be signed off on by a NET to clear any possibilities of cabling or switches before pushing to HW to troubleshoot the Network Cards/SFP’s and so on.

CIFS share not accessible

Assistance needed creating NFS share

Active directory is for permission for the remote share drive that is being backed up to DD?

View certs in DDOS: adminacces certificate show

Show password requirements in DDOS:  user password strength show

-----------------------------------

There are three interfaces that can be used to administer a PowerProtect DD system:

-Command Line Interface (CLI)

-The DD System Manager (DDSM) user interface (web interface)

-The PowerProtect DD Management Center (DDMC) user interface

-----------------------------------


#net option show

Currently Set Options:

"ethtool.coalesce.tx-usecs.eth2a" is set to "4".

"ethtool.offload.tso.ethMa" is set to "on".

"net.ipv4.tcp_congestion_control" is set to "bic".

"net.ipv4.tcp_keepalive_intvl" is set to "30 ".

"net.ipv4.tcp_keepalive_probes" is set to "9 ".

"net.ipv4.tcp_keepalive_time" is set to "300 ".

"net.ipv4.tcp_rmem" is set to "4096 (min) 1048576 (default) 16777216 (max) ".

"net.ipv4.tcp_wmem" is set to "4096 (min) 1048576 (default) 16777216 (max) ".


-----------------------------------


Dell /EMC data domain: https://en.wikipedia.org/wiki/Dell_EMC_Data_Domain


Lenarning for net pod: https://confluence.cec.lab.emc.com/display/DPSWA/DPD+-+%28++DPSW%2C+DDFS%2C+AppEng%2C+IDPA+%29+Ramp+Up+Sessions+for+new+Joiners++-+ICOE


TCP/IP troubleshooting: https://www.ibm.com/docs/en/aix/7.1?topic=protocol-tcpip-troubleshooting

Network troubleshooting: https://access.redhat.com/solutions/518893

Serial Attached SCSI: https://en.wikipedia.org/wiki/Serial_Attached_SCSI

Data deduplication: https://en.wikipedia.org/wiki/Data_deduplication

Retention lock: https://www.dell.com/support/kbdoc/en-us/000079803/data-domain-retention-lock-frequently-asked-questions-faq
