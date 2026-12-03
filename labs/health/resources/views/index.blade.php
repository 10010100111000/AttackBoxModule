@extends('layouts.app')
@section('title', 'HTTP Monitoring Tool')
@section('content')
<section class="hero">
    <p class="eyebrow">SERVICE MONITORING</p>
    <h1>Simple health checks for any URL</h1>
    <p class="lead">Monitor an HTTP service and send a webhook notification when its status changes.</p>
</section>
<section class="panel">
    <div class="panel-heading">Configure Webhook</div>
    <form method="post" action="{{ route('webhook') }}" class="form-grid">
        @csrf
        <label for="webhookUrl">Payload URL</label>
        <input id="webhookUrl" name="webhookUrl" type="url" value="{{ old('webhookUrl') }}" placeholder="http://example.com/postreceive" required>
        <label for="monitoredUrl">Monitored URL</label>
        <input id="monitoredUrl" name="monitoredUrl" type="url" value="{{ old('monitoredUrl') }}" placeholder="http://example.com" required>
        <label for="frequency">Interval</label>
        <input id="frequency" name="frequency" type="text" value="{{ old('frequency') }}" placeholder="*/5 * * * *" required>
        <small class="help">Please use cron syntax to specify the monitoring interval.</small>
        <label for="onlyError">Under what circumstances should the webhook be sent?</label>
        <select id="onlyError" name="onlyError">
            <option value="1" @selected(old('onlyError', '1') === '1')>Only when Service is not available</option>
            <option value="0" @selected(old('onlyError') === '0')>Always</option>
        </select>
        <div class="actions">
            <button class="button button-primary" type="submit" name="action" value="Create">Create</button>
            <button class="button button-secondary" type="submit" name="action" value="Test">Test</button>
        </div>
    </form>
</section>
<section class="content-section">
    <h2>About</h2>
    <p>This is a free utility that allows you to remotely check whether an HTTP service is available. It can help determine whether a service is running correctly or whether a firewall is blocking access.</p>
    <h2>For Developers</h2>
    <p>Once a webhook has been created, the recipient is periodically informed about the monitored application's status by a POST request containing details about the HTTP service.</p>
</section>
@endsection
