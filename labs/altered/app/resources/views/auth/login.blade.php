@extends('layout')

@section('page_class', 'auth-page')

@section('content')
<section class="panel login-panel">
    <h1>LOGIN</h1>

    @if (session('login_status'))
        <div class="notice" role="status">{{ session('login_status') }}</div>
    @endif

    @if (session('login_error'))
        <div class="form-error" role="alert">{{ session('login_error') }}</div>
    @endif

    @if ($errors->any())
        <div class="form-error" role="alert">Please check the submitted information.</div>
    @endif

    <p class="subtitle">This portal is for UHC Qualified Players</p>

    <form method="POST" action="{{ route('login.submit') }}">
        @csrf
        <input id="name" name="name" type="text" placeholder="name"
               value="{{ old('name') }}" autocomplete="username"
               aria-label="Name" required>
        <input id="password" name="password" type="password" placeholder="password"
               autocomplete="current-password" aria-label="Password" required>
        <button type="submit">Login</button>
    </form>

    @if (session('login_failed'))
        <p class="forgot-link"><a href="{{ route('reset') }}">Forgot Password?</a></p>
    @endif
</section>
@endsection
