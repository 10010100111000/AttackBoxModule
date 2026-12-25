<?php

use App\Http\Controllers\AuthController;
use App\Http\Controllers\DashboardController;
use App\Http\Controllers\ProfileController;
use Illuminate\Support\Facades\Route;

Route::redirect('/', '/login');

Route::get('/login', [AuthController::class, 'showLogin'])
    ->middleware('guest')
    ->name('login');

Route::post('/login', [AuthController::class, 'login'])
    ->middleware('guest')
    ->name('login.submit');

Route::get('/reset', [AuthController::class, 'showReset'])
    ->name('reset');

Route::post('/reset', [AuthController::class, 'requestReset'])
    ->name('reset.request');

Route::post('/api/resettoken', [AuthController::class, 'validatePin'])
    ->middleware('throttle:60,1')
    ->name('api.resettoken');

Route::post('/changepw', [AuthController::class, 'changePassword'])
    ->name('password.change');

Route::get('/test', function () {
    return view('test');
})->name('test');

Route::middleware('auth')->group(function () {
    Route::get('/dashboard', [DashboardController::class, 'index'])
        ->name('dashboard');

    Route::get('/api/getprofile', [ProfileController::class, 'show'])
        ->name('api.getprofile');

    Route::post('/logout', [AuthController::class, 'logout'])
        ->name('logout');
});
