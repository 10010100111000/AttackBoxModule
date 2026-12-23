<?php
$query = trim((string) ($_GET['q'] ?? $_POST['q'] ?? ''));
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Mango | Search Base</title>
    <link rel="stylesheet" href="/assets/searchbase.css">
</head>
<body class="search-page">
    <nav class="top-nav">
        <a href="#">Mail</a>
        <a href="/analytics.php">Analytics</a>
        <a href="#" class="apps" aria-label="Applications">▦</a>
        <a href="#" class="bell" aria-label="Notifications">♟</a>
        <span>MrR3boot (Signedin)</span>
    </nav>
    <main class="search-main">
        <div class="logo" aria-label="Mango">
            <span class="blue">M</span><span class="red">a</span><span class="yellow">n</span><span class="blue">g</span><span class="green">o</span>
        </div>
        <form method="get" action="/">
            <label class="sr-only" for="q">Search</label>
            <input id="q" name="q" type="text" value="<?php echo htmlspecialchars($query, ENT_QUOTES, 'UTF-8'); ?>">
            <div class="search-actions">
                <button type="submit">Mango Search</button>
                <button type="submit" name="lucky" value="1">I'm Mango</button>
            </div>
        </form>
        <p class="result-count">Search Results: 0 results found</p>
    </main>
</body>
</html>
