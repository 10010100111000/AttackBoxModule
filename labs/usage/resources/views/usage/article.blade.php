@extends('layouts.usage')
@section('title', $article->title)
@section('content')
<div class="article-layout">
  <p><a href="/">← All articles</a></p>
  <article class="article-body">
    <span class="eyebrow">{{ $article->category }}</span>
    <h1>{{ $article->title }}</h1>
    <p class="byline">By {{ $article->author_name }} · {{ \Illuminate\Support\Carbon::parse($article->published_at)->format('F j, Y') }}</p>
    <p class="article-content">{{ $article->body }}</p>
  </article>
  <section class="section-card" id="discussion">
    <h2>Community discussion</h2><p class="muted">Share your thoughts about this article.</p>
    @if(session('status'))<p class="notice" role="status">{{ session('status') }}</p>@endif
    @if($errors->any())<p class="notice error" role="alert">{{ $errors->first() }}</p>@endif
    @auth
    <form method="post" action="{{ route('articles.comment', ['slug' => $article->slug]) }}">
      @csrf
      <label for="body">Your comment</label>
      <textarea id="body" name="body" maxlength="1200" minlength="5" required placeholder="Join the conversation...">{{ old('body') }}</textarea>
      <button type="submit">Publish comment</button>
    </form>
    @else
    <p class="notice"><a href="/login">Sign in</a> or <a href="/registration">create an account</a> to comment.</p>
    @endauth
    <h2 style="margin-top:32px">Recent comments ({{ $comments->count() }})</h2>
    @forelse($comments as $comment)
      <div class="comment">
        <strong>{{ $comment->name }}</strong><small>{{ \Illuminate\Support\Carbon::parse($comment->created_at)->format('M j, Y') }}</small>
        <p>{{ $comment->body }}</p>
      </div>
    @empty
      <p class="muted">No comments yet. Be the first to share a thought.</p>
    @endforelse
  </section>
</div>
@endsection
