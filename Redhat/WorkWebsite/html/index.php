<html>
<body>
<center><h1> Sosreport Analyzer © 2014-<?php echo date("Y")?></h1></center>
<br>
<br>
<center><?php
$todaysDate=gettimeofday();
print(Date("l F d, Y")); 

// This is a single line comment
?></center>

<center><form action="get_case.php"> 
	Enter a case#: <input type="text" name="casenum"><input type="submit" value="Submit">
</form></center>

<!-- Print all cases in /var/www/cases  in a table format-->

</body>
</htmml>
