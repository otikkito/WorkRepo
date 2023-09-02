var=`cat /var/www/html/cues/$1-$2-cue.txt`
var=`echo ${var//,/ }`
var=`echo ${var//\"/ }`
echo $var
