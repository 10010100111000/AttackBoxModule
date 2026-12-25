<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>UHC March Finals</title>
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
    <script src="{{ asset('js/jquery-3.6.0.min.js') }}"></script>
</head>
<body class="@yield('page_class', 'dashboard-page')">
    <header class="page-title">UHC Player Dashboard</header>
    <main class="page-content">
        @yield('content')
    </main>
</body>
</html>
