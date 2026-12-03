<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@yield('title', 'Daily Blogs') · Daily Blogs</title>
  <style>
  :root{--ink:#253344;--muted:#738091;--line:#e5e9ef;--blue:#286fa5;--bg:#f7f8fa}
  *{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
  a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
  .site-header{background:#fff;border-bottom:1px solid var(--line)}
  .inner,.content{width:min(1080px,calc(100% - 40px));margin:auto}
  .header-inner{display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:78px;flex-wrap:wrap;padding:16px 0}
  .brand{font-size:24px;font-weight:800;color:#23394c;letter-spacing:-1px}
  .brand span{color:#2f82ad}
  .nav{display:flex;align-items:center;flex-wrap:wrap;gap:21px}
  .nav a{color:#4a6073;font-size:14px;font-weight:600}
  .nav .nav-join{padding:9px 15px;background:#eaf3f8;border-radius:6px;color:#287ba6}
  .nav form{margin:0}.nav button{background:none;color:#4a6073;margin:0;padding:0;width:auto;font-size:14px}
  .content{padding:50px 0 75px;min-height:75vh}
  .site-footer{padding:26px 0;border-top:1px solid var(--line);color:#8794a3;background:white;font-size:12px;text-align:center}
  .eyebrow{font-size:11px;font-weight:800;letter-spacing:.15em;text-transform:uppercase;color:var(--blue)}
  h1{font-size:clamp(29px,5vw,42px);line-height:1.19;letter-spacing:-.04em;margin:12px 0 16px}
  h2{font-size:22px;letter-spacing:-.025em;line-height:1.3}
  .muted{color:var(--muted);line-height:1.7}
  .card,.post-card,.article-body,.section-card{background:white;border:1px solid var(--line);border-radius:10px;box-shadow:0 7px 30px #18233209}
  .card{max-width:470px;margin:12px auto;padding:32px}
  .card h1{font-size:26px;margin:0 0 9px}
  label{display:block;font-weight:650;margin:17px 0 7px;font-size:14px}
  input,textarea{width:100%;padding:11px 13px;border:1px solid #cfd7e0;border-radius:6px;background:white;font:inherit;color:var(--ink)}
  textarea{resize:vertical;min-height:110px}
  button,.button{display:inline-block;margin-top:16px;padding:11px 18px;border:0;border-radius:6px;background:var(--blue);color:#fff;font-size:14px;font-weight:700;cursor:pointer;text-decoration:none}
  .card button{width:100%}.button:hover{background:#14527f;color:#fff;text-decoration:none}
  .links{display:flex;justify-content:space-between;gap:16px;margin-top:20px;font-size:13px}
  .notice{padding:12px 16px;border-radius:6px;margin:15px 0;background:#e9f3fa;color:#24516e}
  .notice.error,.error{background:#fff0ee;color:#913933}
  .blog-intro{display:flex;align-items:end;justify-content:space-between;gap:25px;flex-wrap:wrap;margin-bottom:29px}
  .blog-intro h1{margin:8px 0}.blog-intro p{max-width:640px;margin:0}
  .article-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
  .post-card{padding:27px;display:flex;flex-direction:column;min-height:240px}
  .post-card h2{margin:12px 0}.post-card p{color:var(--muted);margin:0 0 20px}.post-card a{margin-top:auto;font-weight:700}
  .post-meta{font-size:11px;font-weight:800;letter-spacing:.075em;text-transform:uppercase;color:#377da2}
  .search-form{display:flex;gap:10px;align-items:center;max-width:420px}
  .search-form input{min-width:220px}.search-form button{margin:0}
  .article-layout{max-width:820px;margin:auto}
  .article-body{padding:38px 43px;margin:22px 0}
  .article-body .byline{color:var(--muted);font-size:13px;margin-bottom:22px}
  .article-content{white-space:pre-line;line-height:1.9;font-size:16px;color:#394555}
  .section-card{padding:27px 34px;margin-top:23px}
  .comment{padding:18px 0;border-top:1px solid var(--line)}
  .comment strong{display:block;font-size:14px}.comment small{color:var(--muted);display:block}
  .comment p{white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0}
  .dashboard-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:24px 0}
  .section-card h2{margin:0 0 13px}.simple-row{padding:14px 0;border-top:1px solid var(--line)}
  .simple-row p{color:var(--muted);margin:5px 0 0;white-space:pre-wrap;overflow-wrap:anywhere}
  .empty-state{background:#fff;border:1px dashed #c7d2dd;padding:27px;border-radius:8px;color:var(--muted)}
  @media(max-width:740px){.article-grid,.dashboard-grid{grid-template-columns:1fr}.article-body{padding:26px 23px}.header-inner{align-items:start}.nav{gap:13px}.content{padding-top:32px}}
  </style>
</head>
<body>
<header class="site-header"><div class="inner header-inner">
<a class="brand" href="/">Daily<span>Blogs</span></a>
<nav class="nav" aria-label="Main navigation">
  <a href="/">Articles</a>
  @auth
  <a href="/dashboard">My account</a>
  <form method="post" action="/logout">@csrf<button type="submit">Sign out</button></form>
  @else
  <a href="/login">Sign in</a>
  <a class="nav-join" href="/registration">Create account</a>
  @endauth
</nav></div></header>
<main class="content">@yield('content')</main>
<footer class="site-footer">Daily Blogs · Community stories and ideas</footer>
</body></html>
