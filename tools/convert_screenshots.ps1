Add-Type -AssemblyName System.Drawing
$src = 'C:\Users\mithu\.claude\projects\M--Medical-APP-SehatMsg--claude-worktrees-great-clarke-367ba3\dedf254d-7f26-4a6b-8a0c-95f79a6d2695\tool-results'
$dst = 'M:\Medical APP\SehatMsg\.claude\worktrees\great-clarke-367ba3\apps\smsport-web\public\docs\screenshots'
$map = [ordered]@{
  '1796172531472-ur53o8' = '02-whatsapp-setup-status'
  '1796172558608-ics3n8' = '03-live-chat-inbox'
  '1796172624225-or1325' = '04-live-chat-thread'
  '1796172655164-flguj6' = '05-live-chat-attachments'
  '1796172689846-jmlvy7' = '06-live-chat-template'
  '1796172713968-quwhmu' = '07-live-chat-assign'
  '1796172747008-sfsv4e' = '08-live-chat-ai-summary'
}
foreach ($k in $map.Keys) {
  $in = Join-Path $src "mcp-claude-in-chrome-blob-$k.jpg"
  $out = Join-Path $dst ($map[$k] + '.png')
  $img = [System.Drawing.Image]::FromFile($in)
  $img.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  Write-Output ("{0} {1}x{2}" -f $map[$k], $img.Width, $img.Height)
  $img.Dispose()
}
