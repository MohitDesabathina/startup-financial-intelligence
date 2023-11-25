$ErrorActionPreference='Stop'
$queries=@(foreach($line in Get-Content requirements.lock){
 $name,$version=$line.Split(' ')[0] -split '=='
 @{package=@{ecosystem='PyPI';name=$name};version=$version}
})
foreach($name in 'react','react-dom'){$queries+=@{package=@{ecosystem='npm';name=$name};version='18.3.1'}}
$body=@{queries=$queries} | ConvertTo-Json -Depth 6 -Compress
$result=Invoke-RestMethod -Method Post -Uri https://api.osv.dev/v1/querybatch -ContentType application/json -Body $body -TimeoutSec 40
if($result.results.Count -ne $queries.Count){throw "Incomplete response"}
$rows=for($i=0;$i -lt $queries.Count;$i++){
 [pscustomobject]@{coordinate=$queries[$i].package.name;version=$queries[$i].version;findings=($result.results[$i].vulns.id -join ',');next=$result.results[$i].next_page_token}
}
$rows | Export-Csv evidence/osv.csv -NoTypeInformation
$rows.Count
$rows | Where-Object findings | Select-Object -First 12
