<?php

use App\Http\Controllers\HealthChecker;
use App\Models\Task;
use Cron\CronExpression;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Schedule;

// The original scheduler loads persisted task rows each minute. Keep the DB
// lookup inside the scheduled callback so normal Artisan commands can run
// before the first migration has created the tasks table.
Schedule::call(function () {
    foreach (Task::all() as $task) {
        if (CronExpression::factory($task->frequency)->isDue(now())) {
            HealthChecker::check($task->webhookUrl, $task->monitoredUrl, $task->onlyError);
            Log::info($task->id . ' ' . now());
        }
    }
})->everyMinute();
