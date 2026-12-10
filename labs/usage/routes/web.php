<?php

use App\Http\Controllers\UsageController;
use Illuminate\Support\Facades\Route;

Route::domain('usage.trytopwn.test')->group(function () {
    Route::get('/', [UsageController::class, 'home'])->name('home');
    Route::get('/login', [UsageController::class, 'loginForm'])->name('login');
    Route::get('/articles/{slug}', [UsageController::class, 'article'])->where('slug', '[a-z0-9-]+')->name('articles.show');
    Route::post('/articles/{slug}/comments', [UsageController::class, 'comment'])->where('slug', '[a-z0-9-]+')->name('articles.comment');
    Route::post('/login', [UsageController::class, 'login'])->name('login.submit');
    Route::get('/registration', [UsageController::class, 'registration'])->name('registration');
    Route::post('/registration', [UsageController::class, 'register'])->name('registration.submit');
    Route::get('/forget-password', [UsageController::class, 'forgotForm'])->name('password.request');
    Route::post('/forget-password', [UsageController::class, 'forgot'])->name('password.email');
    Route::get('/dashboard', [UsageController::class, 'dashboard'])->name('dashboard');
    Route::post('/logout', [UsageController::class, 'logout'])->name('logout');
});
