<?php
if (!defined("DIRECTACCESS") || DIRECTACCESS) {
    die("Access Denied");
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Is my Website up? - Developer beta</title>
  <link rel="stylesheet" href="/vendor/bootstrap.min.css">
  <link rel="stylesheet" href="stylesheet.css">
</head>
<body class="bg-light">
  <main class="container py-5">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <header class="mb-4">
          <p class="text-uppercase text-muted small mb-1">SiteIsUp / Internal preview</p>
          <h1 class="h2">Batch website checker</h1>
          <p class="text-muted">Upload a newline-separated list of URLs and check them in one run.</p>
          <a href="?page=admin">Open admin panel</a>
        </header>

        <section class="card">
          <div class="card-body p-4">
            <form method="post" enctype="multipart/form-data">
              <div class="form-group">
                <label for="file">List of websites to check</label>
                <input id="file" class="form-control-file" type="file" name="file" required>
                <small class="form-text text-muted">Text files containing one URL per line.</small>
              </div>
              <button class="btn btn-primary" name="check" type="submit" value="Check">Check websites</button>
            </form>
            <?php
            function isitup($url) {
                $handle = curl_init();
                curl_setopt($handle, CURLOPT_URL, trim($url));
                curl_setopt($handle, CURLOPT_USERAGENT, "siteisup.ttp beta");
                curl_setopt($handle, CURLOPT_HEADER, true);
                curl_setopt($handle, CURLOPT_FOLLOWLOCATION, true);
                curl_setopt($handle, CURLOPT_RETURNTRANSFER, true);
                curl_setopt($handle, CURLOPT_SSL_VERIFYHOST, 0);
                curl_setopt($handle, CURLOPT_SSL_VERIFYPEER, false);
                curl_setopt($handle, CURLOPT_CONNECTTIMEOUT_MS, 250);
                curl_setopt($handle, CURLOPT_TIMEOUT_MS, 500);
                $response = curl_exec($handle);
                $info = curl_getinfo($handle);
                curl_close($handle);
                return ($response && (int)$info['http_code'] === 200);
            }

            function getExtension($file) {
                $position = strrpos($file, ".");
                return ($position === false) ? "" : substr($file, $position + 1);
            }

            if (isset($_POST['check']) && isset($_FILES['file'])) {
                if ($_FILES['file']['size'] > 10000) {
                    die("File too large!");
                }

                $file = basename($_FILES['file']['name']);
                $extension = getExtension($file);
                if (preg_match("/php|php[0-9]|html|py|pl|phtml|zip|rar|gz|gzip|tar/i", $extension)) {
                    die("Extension not allowed!");
                }

                $directory = "uploads/" . md5(time()) . "/";
                if (!is_dir($directory)) {
                    mkdir($directory, 0770, true);
                }

                $finalPath = $directory . $file;
                if (!move_uploaded_file($_FILES['file']['tmp_name'], $finalPath)) {
                    die("Upload failed.");
                }

                $websites = explode("\\n", file_get_contents($finalPath));
                foreach ($websites as $site) {
                    $site = trim($site);
                    if ($site !== "") {
                        if (!preg_match("#file://#i", $site) &&
                            !preg_match("#data://#i", $site) &&
                            !preg_match("#ftp://#i", $site)) {
                            $check = isitup($site);
                            echo $check
                                ? "<p class='result up'>" . htmlspecialchars($site, ENT_QUOTES, 'UTF-8') . " is up.</p>"
                                : "<p class='result down'>" . htmlspecialchars($site, ENT_QUOTES, 'UTF-8') . " seems to be down.</p>";
                        } else {
                            echo "<p class='result down'>Hacking attempt was detected !</p>";
                        }
                    }
                    usleep(250000);
                }

                @unlink($finalPath);
            }
            ?>
          </div>
        </section>
        <footer class="text-muted small mt-4">siteisup.ttp / beta deployment</footer>
      </div>
    </div>
  </main>
</body>
</html>
