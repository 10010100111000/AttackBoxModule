<?php

use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

Route::get('/profiles', function () {
    throw new RuntimeException('Profile data could not be loaded.');
});
