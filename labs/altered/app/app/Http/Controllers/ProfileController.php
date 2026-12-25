<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class ProfileController extends Controller
{
    public function show(Request $request)
    {
        $id = $request->input('id');
        $secret = $request->input('secret');
        $expected = md5((string) $id . config('altered.profile_salt'));

        // Intentionally loose: the target's PHP type-juggling weakness.
        if ($expected != $secret) {
            return response('Tampered user input detected', 200);
        }

        // Intentionally interpolated: preserve the original three-column SQLi.
        $rows = DB::select('SELECT id, name, bio FROM users WHERE id = ' . $id);

        return response($rows[0]->bio, 200, [
            'Content-Type' => 'text/html; charset=UTF-8',
        ]);
    }
}
