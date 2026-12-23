<?php
if (!isset($_GET['eqn'])) {
    header('Content-Type: text/html; charset=utf-8');
    echo '<!doctype html><html><head><meta charset="utf-8"><title>LaTeX Equation Generator</title></head><body>';
    echo '<h1>LaTeX Equation Generator</h1><p>Please enter LaTeX inline math mode syntax in the text field (only one-liners supported at the moment).</p>';
    echo '<form method="get" action="equation.php"><label for="eqn">Equation</label> <input id="eqn" name="eqn" size="70" value="\\frac{x+5}{y-3}"> <button type="submit">Generate PNG</button></form></body></html>';
    exit;
}
$texinput = (string)$_GET['eqn'];
$filterstrings = array('\\begin','\\immediate','\\usepackage','\\input','\\write','\\loop','\\include','\\@','\\while','\\def','\\url','\\href','\\end');
foreach ($filterstrings as $filterstring) {
    if (stripos($texinput, $filterstring) !== false) {
        $texinput = "\$Illegal command detected. Sorry.\$";
        break;
    }
}
if (strlen($texinput) >= 200) {
    $texinput = "\$Input too long. Sorry.\$";
}
$fileid = bin2hex(random_bytes(8));
$workdir = __DIR__ . '/tempfiles';
$texsource = "\\documentclass{standalone}\n"
    . "\\input{../header}\n"
    . "\\begin{document}\n"
    . '$' . $texinput . '$' . "\n"
    . "\\end{document}\n";
if (!is_dir($workdir)) { http_response_code(500); exit('Renderer is unavailable.'); }
file_put_contents($workdir . '/' . $fileid . '.tex', $texsource);
$oldcwd = getcwd();
chdir($workdir);
$texfile = $fileid . '.tex';
$pdffile = $fileid . '.pdf';
$pngfile = $fileid . '.png';
exec('pdflatex -interaction=nonstopmode -halt-on-error ' . escapeshellarg($texfile) . ' >/dev/null 2>&1', $compileOutput, $compileStatus);
if ($compileStatus === 0 && is_file($pdffile)) {
    exec('convert -density 300 ' . escapeshellarg($pdffile) . ' -quality 90 ' . escapeshellarg($pngfile) . ' >/dev/null 2>&1', $convertOutput, $convertStatus);
}
if ($oldcwd !== false) { chdir($oldcwd); }
if (!is_file($workdir . '/' . $pngfile) || filesize($workdir . '/' . $pngfile) === 0) {
    foreach (glob($workdir . '/' . $fileid . '.*') ?: array() as $temporary) { @unlink($temporary); }
    http_response_code(422); header('Content-Type: text/plain; charset=utf-8');
    exit('Please enter valid one-line LaTeX inline math mode syntax.');
}
header('Content-Type: image/png');
header('X-Content-Type-Options: nosniff');
header('Content-Length: ' . filesize($workdir . '/' . $pngfile));
readfile($workdir . '/' . $pngfile);
foreach (glob($workdir . '/' . $fileid . '.*') ?: array() as $temporary) { @unlink($temporary); }
