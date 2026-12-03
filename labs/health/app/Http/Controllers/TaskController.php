<?php

namespace App\Http\Controllers;

use App\Models\Task;
use App\Rules\SafeUrlRule;
use Illuminate\Http\Request;
use Cron\CronExpression;

class TaskController extends Controller
{
    public function create(Request $request)
    {
        $action = $request->input('action');

        if ($action === 'Delete') {
            Task::destroy($request->input('id'));
            return redirect('/')->with('message', 'The webhook was deleted!');
        }

        $validatedData = $request->validate([
            'webhookUrl' => ['required', 'url', new SafeUrlRule()],
            'monitoredUrl' => ['required', 'url', new SafeUrlRule()],
            'frequency' => [
                'required',
                'string',
                'max:100',
                function ($attribute, $value, $fail) {
                    if (!CronExpression::isValidExpression($value)) {
                        $fail('The frequency must be a valid cron expression.');
                    }
                },
            ],
            'onlyError' => ['required', 'boolean'],
        ]);

        if ($action === 'Test') {
            $result = HealthChecker::check(
                $request->input('webhookUrl'),
                $request->input('monitoredUrl'),
                $request->input('onlyError')
            );

            if (isset($result['health']) && $result['health'] === 'up') {
                return redirect('/')->with('message', 'The host is healthy!');
            }
            return redirect('/')->with('error', 'The host is not healthy!');
        }

        $show = Task::create($validatedData);
        return redirect('/webhook/' . $show->id)
            ->with('message', 'Webhook is successfully created');
    }
}
