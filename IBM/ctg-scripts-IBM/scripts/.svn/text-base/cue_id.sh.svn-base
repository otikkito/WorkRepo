var=`cat /var/www/html/cues/$1-$2-cue.txt | head -n 1`
var=`echo ${var//,/ }`
var=`echo ${var//\"/ }`
server_name=`echo $var | awk '{print $1}'`
host_name=`echo $var | awk '{print $2}'`
echo $server_name $host_name
