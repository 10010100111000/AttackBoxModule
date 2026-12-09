<?php

use Illuminate\\Support\\Facades\\Route;

Route::get('/', function () {
    return view('welcome');
});

Route::get('/profiles', function () {
    // The missing variable intentionally reproduces the original debug-page
    // disclosure of the profile view path and Laravel log location.
    return view('profile.index');
});
