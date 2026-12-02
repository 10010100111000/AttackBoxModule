<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Save the Environment | {{ App::environment() }}</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body>
<header class="site-header">
    <a class="brand" href="/">Save the Environment</a>
    <nav><a href="#about">About</a><a href="#mailing">Mailing List</a><a href="/login">Member Login</a></nav>
</header>
<main>
    <section class="hero">
        <div class="hero-copy">
            <p class="eyebrow">A cleaner future begins with us</p>
            <h1>Save the Environment</h1>
            <p>Protecting the natural world through awareness, education and practical action. Small changes today can make a lasting difference tomorrow.</p>
            <a class="primary-link" href="#about">Discover our mission</a>
        </div>
        <div class="hero-image" role="img" aria-label="A green forest landscape"></div>
    </section>
    <section id="about" class="content-section">
        <p class="eyebrow">Our mission</p>
        <h2>A healthier planet for everyone</h2>
        <p>We believe that protecting our environment is a shared responsibility. Learn about local initiatives, sustainable choices and ways to take part in protecting our natural resources.</p>
    </section>
    <section id="mailing" class="mailing-section">
        <div><p class="eyebrow">Stay informed</p><h2>Join our mailing list</h2><p>Receive occasional updates from the Environment Initiative.</p></div>
        <form method="post" action="/mailing">
            @csrf
            <label for="email">Email address</label>
            <div class="form-row"><input id="email" name="email" type="email" maxlength="190" value="{{ old('email') }}" placeholder="name@example.com" required><button type="submit">Subscribe</button></div>
            @if(session('mailing_status'))
                <p class="mailing-notice success" role="status">{{ session('mailing_status') }}</p>
            @endif
            @if($errors->has('email'))
                <p class="mailing-notice error" role="alert">{{ $errors->first('email') }}</p>
            @endif
            <p class="mailing-privacy">Your address is stored in our subscriber list. No external mailing service is connected to this site.</p>
        </form>
    </section>
</main>
<footer><span>© 2025 Save the Environment</span><a href="/login">Member portal</a></footer>
</body>
</html>
