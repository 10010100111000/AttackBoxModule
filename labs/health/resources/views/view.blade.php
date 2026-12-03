@extends('layouts.app')
@section('title', 'Webhook Details')
@section('content')
<section class="hero">
    <p class="eyebrow">MONITOR CONFIGURATION</p>
    <h1>Webhook Details</h1>
    <p class="lead">Review the settings for this monitoring task.</p>
</section>
<section class="panel">
    <dl class="details">
        <dt>Task ID</dt><dd class="mono">{{ $webhook->id }}</dd>
        <dt>Payload URL</dt><dd>{{ $webhook->webhookUrl }}</dd>
        <dt>Monitored URL</dt><dd>{{ $webhook->monitoredUrl }}</dd>
        <dt>Interval</dt><dd class="mono">{{ $webhook->frequency }}</dd>
        <dt>Notification mode</dt><dd>{{ $webhook->onlyError ? 'Only when unavailable' : 'Always' }}</dd>
        <dt>Created</dt><dd>{{ $webhook->created_at }}</dd>
    </dl>
    <form method="post" action="{{ route('webhook') }}" class="actions">
        @csrf
        <input type="hidden" name="id" value="{{ $webhook->id }}">
        <button class="button button-danger" type="submit" name="action" value="Delete">Delete Webhook</button>
        <a class="button button-secondary" href="/">Back to Home</a>
    </form>
</section>
@endsection
