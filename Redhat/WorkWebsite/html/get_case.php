<?php 

$casenumber =  $_GET["casenum"];

echo "You entered case number: $casenumber <br>";

//if the case directory is allready there inform the user that it is already exist. This should be in the table as well.
$filepath="/var/www/crash/".$casenumber;
echo $filepath . "<br>";


if ( file_exists($filepath)){
	echo "This case is already present. Please go home" ;
}else{
	//new case
	//run the getattachment
	$command = "/usr/bin/python /var/www/sitetools/getattachments.py -d $casenumber";
	echo "<br> $command";
	$output = shell_exec($command);
	echo $output;	
	echo "The case has been added. Please go home <br>";
}
?>

<br>
<br>

<a href="http://khelp.usersys.redhat.com">Home</a>
