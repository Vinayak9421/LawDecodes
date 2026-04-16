$src = 'd:\FINAL_LAWDECODES\LAWDECODES\LawDecodes\Test_mistral\legal_graph.html'
$lines = [System.IO.File]::ReadAllLines($src, [System.Text.Encoding]::UTF8)
Write-Host "Total lines: $($lines.Count)"
Write-Host "Line 168 length: $($lines[168].Length)"
Write-Host "Line 169 length: $($lines[169].Length)"
Write-Host "Line 168 start: $($lines[168].Substring(0, [Math]::Min(80, $lines[168].Length)))"
Write-Host "Line 169 start: $($lines[169].Substring(0, [Math]::Min(80, $lines[169].Length)))"
