$src = 'd:\FINAL_LAWDECODES\LAWDECODES\LawDecodes\Test_mistral\legal_graph.html'
$out = 'd:\FINAL_LAWDECODES\LAWDECODES\LawDecodes\Test_mistral\graph_data.js'

$lines = [System.IO.File]::ReadAllLines($src, [System.Text.Encoding]::UTF8)

# 0-indexed: 238 = nodes line, 239 = edges line
$nodesLine = $lines[238].Trim()
$edgesLine  = $lines[239].Trim()

Write-Host "Nodes line length: $($nodesLine.Length)"
Write-Host "Edges line length: $($edgesLine.Length)"

# Write as standalone JS variable declarations
$content = $nodesLine + "`n" + $edgesLine
[System.IO.File]::WriteAllText($out, $content, [System.Text.Encoding]::UTF8)
Write-Host "Done. Output: $((Get-Item $out).Length) bytes"
