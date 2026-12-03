<?php

use App\Http\Controllers\TaskController;
use App\Models\Task;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('index');
});

Route::get('/webhook/{id}', function ($id) {
    $webhook = Task::find($id);
    if ($webhook) {
        return view('view', ['webhook' => $webhook]);
    }
    return redirect('/')->with('error', 'Webhook was not found');
})->whereUuid('id');

Route::post('/webhook', [TaskController::class, 'create'])->name('webhook');
