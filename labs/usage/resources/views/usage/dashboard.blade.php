@extends('layouts.usage')
@section('title', 'My account')
@section('content')
<div class="blog-intro">
  <div><span class="eyebrow">MY DAILY BLOGS</span><h1>Welcome, {{ $user->name }}.</h1>
  <p class="muted">Your membership is active. Catch up on recent articles and see the conversations you have joined.</p></div>
  <a class="button" href="/">Browse articles</a>
</div>
<div class="dashboard-grid">
 <section class="section-card" style="margin:0"><h2>Recent stories</h2>
   @foreach($articles as $article)
     <div class="simple-row"><span class="post-meta">{{ $article->category }}</span>
       <p><a href="{{ route('articles.show', ['slug'=>$article->slug]) }}">{{ $article->title }}</a></p>
     </div>
   @endforeach
 </section>
 <section class="section-card" style="margin:0"><h2>My comments ({{ $comments->count() }} recent)</h2>
   @forelse($comments as $comment)
   <div class="simple-row"><a href="{{ route('articles.show', ['slug'=>$comment->slug]) }}">{{ $comment->title }}</a>
     <p>{{ $comment->body }}</p></div>
   @empty
   <p class="muted">You have not commented yet. Choose an article and join the discussion.</p>
   @endforelse
 </section>
</div>
<section class="section-card"><h2>Account details</h2>
 <p>Signed in as <strong>{{ $user->email }}</strong>.</p>
 <form method="post" action="/logout">@csrf<button type="submit">Sign out</button></form>
</section>
@endsection
