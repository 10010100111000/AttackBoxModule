<?php

use App\Http\Controllers\EnvironmentController;
use App\Http\Middleware\EnvironmentSessionAuth;
use Illuminate\Support\Facades\Route;
use UniSharp\LaravelFilemanager\Controllers\UploadController;
use UniSharp\LaravelFilemanager\Middlewares\CreateDefaultFolder;
use UniSharp\LaravelFilemanager\Middlewares\MultiUser;

Route::get('/', [EnvironmentController::class, 'home']);
Route::get('/login', [EnvironmentController::class, 'login']);
Route::post('/login', [EnvironmentController::class, 'authenticate']);
Route::post('/mailing', [EnvironmentController::class, 'mailing']);

Route::middleware(EnvironmentSessionAuth::class)->group(function () {
    Route::get('/management/dashboard', [EnvironmentController::class, 'dashboard']);
    Route::get('/management/profile', [EnvironmentController::class, 'profile']);
    Route::post('/management/profile/avatar', [EnvironmentController::class, 'updateAvatar']);
    Route::post('/logout', [EnvironmentController::class, 'logout']);

    // The upload handler is the real UniSharp Laravel Filemanager controller.
    // Keep its native validator, filename parser and storage implementation.
    Route::post('/upload', [UploadController::class, 'upload'])
        ->middleware([CreateDefaultFolder::class, MultiUser::class])
        ->name('unisharp.lfm.upload');
});
