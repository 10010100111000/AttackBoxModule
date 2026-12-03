@extends('layouts.usage')
@section('title', 'Stories and ideas')
@section('content')
<section class="blog-intro">
  <div><span class="eyebrow">THE DAILY BLOGS COMMUNITY</span><h1>Stories worth reading.</h1>
    <p class="muted">Ideas about work, life and technology. Read what our editors are sharing, or join the conversation.</p></div>
  @guest<a class="button" href="/registration">Join our community</a>@endguest
</section>
<section class="section-card" style="margin:0 0 28px;padding:20px 26px">
 <form class="search-form" method="get" action="/" role="search">
  <label for="q" style="position:absolute;left:-9999px">Search articles</label>
  <input id="q" type="search" name="q" maxlength="80" placeholder="Search stories or topics" value="{{ $search }}">
  <button type="submit">Search</button>
 </form>
</section>
<h2 style="margin:0 0 20px">{{ $search !== '' ? 'Search results' : 'Latest articles' }}</h2>
@if($articles->isEmpty())
<div class="empty-state">No articles found. <a href="/">Browse all stories</a>.</div>
@else
<div class="article-grid">
@foreach($articles as $article)
<article class="post-card">
 <span class="post-meta">{{ $article->category }} · {{ \Illuminate\Support\Carbon::parse($article->published_at)->format('M j, Y') }}</span>
 <h2><a href="{{ route('articles.show', ['slug' => $article->slug]) }}" style="color:inherit">{{ $article->title }}</a></h2>
 <p>{{ $article->excerpt }}</p>
 <a href="{{ route('articles.show', ['slug' => $article->slug]) }}">Read the article →</a>
</article>
@endforeach
</div>
@endif
@endsection
