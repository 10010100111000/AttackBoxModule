<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Save the Environment</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="public-page">
<header class="site-header">
    <a class="brand" href="/">ENVIRONMENT<span>.</span></a>
    <nav><a href="#mission">Our mission</a><a href="#newsletter">Stay informed</a><a class="nav-login" href="/login">Member login</a></nav>
</header>
<main>
    <section class="hero">
        <div class="hero-copy">
            <p class="eyebrow">A better future starts today</p>
            <h1>Small choices.<br><em>Lasting change.</em></h1>
            <p class="lead">A community working together to protect the places, people and wildlife that make our planet home.</p>
            <a class="primary-link" href="#newsletter">Join the movement <span>↗</span></a>
        </div>
        <div class="hero-art" aria-hidden="true"><div class="sun"></div><div class="hill hill-back"></div><div class="hill hill-front"></div><div class="tree tree-one"></div><div class="tree tree-two"></div></div>
    </section>
    <section id="mission" class="mission">
        <p class="eyebrow">Why it matters</p>
        <h2>There is no planet B.</h2>
        <p>From the air we breathe to the water we share, a healthy environment is the foundation of every thriving community. Learn what is changing and discover practical ways to make a difference.</p>
    </section>
    <section id="newsletter" class="newsletter">
        <div><p class="eyebrow">The monthly fieldnote</p><h2>Good news grows<br>when we share it.</h2></div>
        <form method="post" action="/mailing">
            @csrf
            <label for="email">Your email address</label>
            <div class="email-row"><input id="email" name="email" type="email" placeholder="you@example.com" required><button type="submit">Subscribe</button></div>
            <p class="form-note">Occasional updates. No noise, just useful ideas.</p>
        </form>
    </section>
</main>
<footer><span>© 2025 Environment Initiative</span><span>Leave the world better than you found it.</span></footer>
</body>
</html>
