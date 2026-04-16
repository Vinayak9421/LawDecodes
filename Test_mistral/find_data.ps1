$src = 'd:\FINAL_LAWDECODES\LAWDECODES\LawDecodes\Test_mistral\legal_graph.html'
$lines = [System.IO.File]::ReadAllLines($src, [System.Text.Encoding]::UTF8)
Write-Host "Total lines: $($lines.Count)"
for ($i = 0; $i -lt $lines.Count; $i++) {
    $l = $lines[$i]
    if ($l.TrimStart().StartsWith('nodes = new vis.DataSet') -or $l.TrimStart().StartsWith('edges = new vis.DataSet')) {
        Write-Host "Found at line $($i+1) (0-index $i): $($l.Substring(0, [Math]::Min(60, $l.Length)))"
    }
}
