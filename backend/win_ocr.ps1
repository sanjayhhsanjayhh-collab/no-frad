param(
    [Parameter(Mandatory=$true)]
    [string]$ImagePath
)

Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    return $netTask.Result
}

[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null

$fullPath = (Resolve-Path $ImagePath).Path
$fs = [System.IO.File]::OpenRead($fullPath)
try {
    $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($fs)
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])

    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    if ($null -eq $engine) {
        $lang = [Windows.Globalization.Language]::new("en-US")
        $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
    }
    if ($null -ne $engine) {
        $ocrResult = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

        # Reconstruct visual table rows by clustering word BoundingRects by Y-center, then sorting X
        $allWords = @()
        foreach ($line in $ocrResult.Lines) {
            foreach ($w in $line.Words) {
                $rect = $w.BoundingRect
                $allWords += [PSCustomObject]@{
                    Text = $w.Text
                    X = [double]$rect.X
                    Y = [double]($rect.Y + ($rect.Height / 2.0))
                    H = [double]$rect.Height
                }
            }
        }

        if ($allWords.Count -gt 0) {
            $sorted = $allWords | Sort-Object -Property Y, X
            $rows = @()
            $currentRow = @()
            $anchorY = $sorted[0].Y
            $tol = [Math]::Max(12.0, $sorted[0].H * 0.65)

            foreach ($item in $sorted) {
                if ([Math]::Abs($item.Y - $anchorY) -le $tol) {
                    $currentRow += $item
                } else {
                    $rowText = (($currentRow | Sort-Object -Property X) | ForEach-Object { $_.Text }) -join " "
                    $rows += $rowText
                    $currentRow = @($item)
                    $anchorY = $item.Y
                    $tol = [Math]::Max(12.0, $item.H * 0.65)
                }
            }
            if ($currentRow.Count -gt 0) {
                $rowText = (($currentRow | Sort-Object -Property X) | ForEach-Object { $_.Text }) -join " "
                $rows += $rowText
            }
            $rows -join "`n"
        } else {
            $ocrResult.Text
        }
    }
} finally {
    $fs.Dispose()
}
