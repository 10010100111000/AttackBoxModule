@extends('layout')

@section('content')
<section class="panel login-panel">
    <h1>LOGIN</h1>
    <p class="subtitle">This portal is for UHC Qualified Players</p>

    @if (session('login_status'))
        <div class="notice">{{ session('login_status') }}</div>
    @endif

    @if (session('login_error'))
        <div class="form-error">{{ session('login_error') }}</div>
    @endif

    @if ($errors->any())
        <div class="form-error">Please check the submitted information.</div>
    @endif

    <form method="POST" action="{{ route('login.submit') }}">
        @csrf
        <label for="name">Name</label>
        <input id="name" name="name" type="text" value="{{ old('name') }}" autocomplete="username" required>

        <label for="password">Password</label>
        <input id="password" name="password" type="password" autocomplete="current-password" required>

        <button type="submit">Login</button>
    </form>

    @if (session('login_failed'))
        <p class="forgot-link"><a href="{{ route('reset') }}">Forgot Password?</a></p>
    @endif
</section>
@endsection
