<?php

use App\Http\Controllers\EnvironmentController;
use App\Http\Middleware\EnvironmentSessionAuth;
use Illuminate\Support\Facades\Route;
use UniSharp\LaravelFilemanager\Lfm;

// The package's real upload/listing routes are registered without the
// default /filemanager prefix to match the reference application's /upload endpoint.
Route::middleware(EnvironmentSessionAuth::class)->group(function () {
    Lfm::routes();

    Route::get('/management/dashboard', [EnvironmentController::class, 'dashboard']);
    Route::get('/management/profile', [EnvironmentController::class, 'profile']);
    Route::post('/logout', [EnvironmentController::class, 'logout']);
});

// Public routes are registered after LFM so the public landing page owns "/".
Route::get('/', [EnvironmentController::class, 'home']);
Route::get('/login', [EnvironmentController::class, 'login']);
Route::post('/login', [EnvironmentController::class, 'authenticate']);
Route::post('/mailing', [EnvironmentController::class, 'mailing']);
