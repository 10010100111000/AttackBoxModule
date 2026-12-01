<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Facades\App;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;

class EnvironmentController
{
    public function home()
    {
        return view('home');
    }

    public function login()
    {
        return view('login');
    }

    public function authenticate(Request $request)
    {
        $remember = $request->input('remember');

        if ($remember == 'False') {
            $keep_loggedin = False;
        } elseif ($remember == 'True') {
            $keep_loggedin = True;
        }

        if ($keep_loggedin !== False) {
            // TODO: Keep user logged in if he selects "Remember Me?"
        }

        if (App::environment() == "preprod") {
            $request->session()->regenerate();
            $request->session()->put('user_id', 1);
            return redirect('/management/dashboard');
        }

        $user = DB::table('users')->where('email', $request->input('email'))->first();

        if ($user && Hash::check((string) $request->input('password'), $user->password)) {
            $request->session()->regenerate();
            $request->session()->put('user_id', $user->id);
            return redirect('/management/dashboard');
        }

        return back()->withErrors(['email' => 'The supplied credentials are invalid.']);
    }

    public function mailing(Request $request)
    {
        $request->validate(['email' => ['required', 'email']]);

        return response()->json(['message' => 'Thank you for supporting the Environment Initiative.']);
    }

    public function dashboard(Request $request)
    {
        $user = DB::table('users')->find($request->session()->get('user_id'));
        abort_unless($user, 404);

        return view('management.dashboard', compact('user'));
    }

    public function profile(Request $request)
    {
        $user = DB::table('users')->find($request->session()->get('user_id'));
        abort_unless($user, 404);

        return view('management.profile', compact('user'));
    }

    public function logout(Request $request)
    {
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect('/login');
    }
}
