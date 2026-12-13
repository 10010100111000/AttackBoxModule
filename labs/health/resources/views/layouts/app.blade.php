<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'HTTP Monitoring Tool')</title>
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
</head>
<body>
<header class="site-header"><div class="container header-inner">
    <a class="brand" href="/">HTTP Monitoring Tool</a>
    <span class="header-caption">HTTP Monitoring Tool</span>
</div></header>
<main class="container main-content">
    @if (session('message')) <div class="notice notice-success" role="status">{{ session('message') }}</div> @endif
    @if (session('error')) <div class="notice notice-error" role="alert">{{ session('error') }}</div> @endif
    @if ($errors->any())
        <div class="notice notice-error" role="alert"><strong>Please review the submitted values.</strong>
            <ul>@foreach ($errors->all() as $error)<li>{{ $error }}</li>@endforeach</ul>
        </div>
    @endif
    @yield('content')
</main>
<footer class="site-footer"><div class="container">HTTP Monitoring Tool · Simple health checks for any URL</div></footer>
</body>
</html>
