# Windows' built-in OCR (Windows.Media.Ocr) over images: prints "file<TAB>x<TAB>y<TAB>w<TAB>h<TAB>text" per line found.
# Runs in Windows PowerShell 5.1 (powershell.exe), which can load WinRT types; pwsh 7 cannot. Used by tools/maps.py.
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools/ocr.ps1 <image> [<image> ...]
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, [type]$t) {
    $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result
}
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new("en-US"))
foreach ($Path in $args) {
    $file = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Resolve-Path $Path).Path)) ([Windows.Storage.StorageFile])
    $stream = Wait-Op ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $dec = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bmp = Wait-Op ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Wait-Op ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
    $name = (Split-Path $Path -Leaf) + "|" + $res.TextAngle
    foreach ($line in $res.Lines) {
        $x1 = 1e9; $y1 = 1e9; $x2 = 0; $y2 = 0
        foreach ($w in $line.Words) {
            $r = $w.BoundingRect
            $x1 = [Math]::Min($x1, $r.X); $y1 = [Math]::Min($y1, $r.Y)
            $x2 = [Math]::Max($x2, $r.X + $r.Width); $y2 = [Math]::Max($y2, $r.Y + $r.Height)
        }
        "{0}`t{1}`t{2}`t{3}`t{4}`t{5}" -f $name, [int]$x1, [int]$y1, [int]($x2 - $x1), [int]($y2 - $y1), $line.Text
    }
    $stream.Dispose()
}
