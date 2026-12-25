@extends('layout')

@section('content')
<section class="panel reset-panel">
    <h1>FORGOT PASSWORD</h1>

    @if (session('reset_error'))
        <div class="form-error">{{ session('reset_error') }}</div>
    @endif

    @if (session('reset_notice'))
        <div class="notice">{{ session('reset_notice') }}</div>
    @endif

    @if ($step === 'lookup')
        <p class="subtitle">Enter your username to request a password reset.</p>
        <form method="POST" action="{{ route('reset.request') }}">
            @csrf
            <label for="name">Name</label>
            <input id="name" name="name" type="text" value="{{ old('name') }}" autocomplete="username" required>
            <button type="submit">Continue</button>
        </form>
    @elseif ($step === 'pin')
        <p class="subtitle">Enter the four-digit PIN sent to your registered email address.</p>
        <form id="pin-form">
            <input type="hidden" name="name" value="{{ session('reset_name') }}">
            <label for="pin">PIN</label>
            <input id="pin" name="pin" type="text" inputmode="numeric" maxlength="4" placeholder="1234" required>
            <button type="submit">Verify PIN</button>
            <div id="pin-error" class="form-error" hidden></div>
        </form>
    @else
        <p class="subtitle">Choose a new password for {{ session('reset_name') }}.</p>
        <form method="POST" action="{{ route('password.change') }}">
            @csrf
            <label for="password">New Password</label>
            <input id="password" name="password" type="password" autocomplete="new-password" required>
            <label for="password_confirmation">Confirm Password</label>
            <input id="password_confirmation" name="password_confirmation" type="password" autocomplete="new-password" required>
            @error('password')
                <div class="form-error">{{ $message }}</div>
            @enderror
            <button type="submit">Change Password</button>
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
