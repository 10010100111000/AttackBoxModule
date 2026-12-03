<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="Cronos">
    <title>Cronos</title>
    <style>
        :root {
            color-scheme: light;
            font-family: Arial, Helvetica, sans-serif;
            color: #555;
            background: #fff;
        }
        * { box-sizing: border-box; }
        body {
            min-height: 100vh;
            margin: 0;
            display: grid;
            place-items: center;
            padding: 32px 20px;
            background: #fff;
        }
        main { width: min(900px, 100%); text-align: center; }
        .wordmark {
            display: inline-block;
            color: #b9b9b9;
            font-size: clamp(64px, 12vw, 116px);
            font-weight: 300;
            letter-spacing: .22em;
            line-height: 1;
            text-decoration: none;
            padding-left: .22em;
        }
        nav {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 30px;
            margin-top: 34px;
        }
        nav a {
            color: #777;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: .12em;
            text-decoration: none;
            text-transform: uppercase;
            transition: color .15s ease;
        }
        nav a:hover, nav a:focus-visible { color: #222; }
        @media (max-width: 520px) {
            nav { gap: 18px; }
            nav a { font-size: 10px; }
        }
    </style>
</head>
<body>
    <main>
        <a class="wordmark" href="/" aria-label="Cronos home">CRONOS</a>
        <nav aria-label="Resources">
            <a href="https://laravel.com/docs" target="_blank" rel="noopener noreferrer">Documentation</a>
            <a href="https://laracasts.com" target="_blank" rel="noopener noreferrer">Laracasts</a>
            <a href="https://laravel-news.com" target="_blank" rel="noopener noreferrer">News</a>
            <a href="https://forge.laravel.com" target="_blank" rel="noopener noreferrer">Forge</a>
            <a href="https://github.com/laravel" target="_blank" rel="noopener noreferrer">GitHub</a>
        </nav>
    </main>
</body>
</html>
