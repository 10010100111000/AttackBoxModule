@extends('layout')

@section('page_class', 'auth-page')

@section('content')
<section class="panel reset-panel">
    @if ($step === 'password')
        <h1>CHANGE PASSWORD</h1>
    @else
        <h1>FORGOT PASSWORD</h1>
    @endif

    @if (session('reset_error'))
        <div class="form-error" role="alert">{{ session('reset_error') }}</div>
    @endif

    @if (session('reset_notice'))
        <div class="notice" role="status">{{ session('reset_notice') }}</div>
    @endif

    @if ($step === 'lookup')
        <form method="POST" action="{{ route('reset.request') }}">
            @csrf
            <input id="name" name="name" type="text" placeholder="username"
                   value="{{ old('name') }}" autocomplete="username"
                   aria-label="Username" required>
            <button type="submit">Submit</button>
        </form>
    @elseif ($step === 'pin')
        <p class="subtitle">Enter the four-digit PIN sent to your registered email address.</p>
        <form id="pin-form">
            <input type="hidden" name="name" value="{{ session('reset_name') }}">
            <input id="pin" name="pin" type="text" inputmode="numeric"
                   maxlength="4" placeholder="1234" aria-label="PIN" required>
            <button type="submit">Submit</button>
            <div id="pin-error" class="form-error" role="alert" aria-live="polite" hidden></div>
        </form>
    @else
        <p class="subtitle">Choose a new password for {{ session('reset_name') }}.</p>
        <form method="POST" action="{{ route('password.change') }}">
            @csrf
            <input id="password" name="password" type="password"
                   placeholder="new password" autocomplete="new-password"
                   aria-label="New password" required>
            @error('password')
                <div class="form-error" role="alert">{{ $message }}</div>
            @enderror
            <button type="submit">Submit</button>
        </form>
    @endif
</section>

@if ($step === 'pin')
<script>
(function () {
    var form = document.getElementById('pin-form');
    if (!form) return;

    form.addEventListener('submit', function (event) {
        event.preventDefault();

        fetch('{{ route('api.resettoken') }}', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: new URLSearchParams(new FormData(form)).toString()
        }).then(function (response) {
            return response.text();
        }).then(function (body) {
            if (body.indexOf('Invalid') !== -1) {
                var error = document.getElementById('pin-error');
                error.textContent = body;
                error.hidden = false;
                return;
            }
            window.location = '{{ route('reset') }}';
        });
    });
}());
</script>
@endif
@endsection
