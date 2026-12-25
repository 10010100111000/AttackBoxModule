<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Hash;

class AuthController extends Controller
{
    public function showLogin()
    {
        return view('auth.login');
    }

    public function login(Request $request)
    {
        $name = trim((string) $request->input('name', ''));
        $password = (string) $request->input('password', '');

        if (! User::where('name', $name)->exists()) {
            return redirect()->route('login')
                ->withInput($request->only('name'))
                ->with('login_failed', true)
                ->with('login_error', 'Invalid Username');
        }

        if (Auth::attempt(['name' => $name, 'password' => $password])) {
            $request->session()->regenerate();

            return redirect()->intended(route('dashboard'));
        }

        return redirect()->route('login')
            ->withInput($request->only('name'))
            ->with('login_failed', true)
            ->with('login_error', 'Invalid Password');
    }

    public function showReset(Request $request)
    {
        if ($request->session()->get('reset_valid')) {
            $step = 'password';
        } elseif ($request->session()->has('reset_name')) {
            $step = 'pin';
        } else {
            $step = 'lookup';
        }

        return view('auth.reset', compact('step'));
    }

    public function requestReset(Request $request)
    {
        $name = trim((string) $request->input('name', ''));

        if (! User::where('name', $name)->exists()) {
            return redirect()->route('reset')
                ->withInput()
                ->with('reset_error', 'Invalid Username');
        }

        $request->session()->put('reset_name', $name);
        $pin = config('altered.reset_pin');
        if ($pin === null || $pin === '') {
            $pin = str_pad((string) random_int(0, 9999), 4, '0', STR_PAD_LEFT);
        } else {
            $pin = str_pad((string) $pin, 4, '0', STR_PAD_LEFT);
        }
        $request->session()->put('reset_pin', $pin);
        $request->session()->forget('reset_valid');

        return redirect()->route('reset')
            ->with('reset_notice', 'A four-digit PIN has been sent to your registered email address.');
    }

    public function validatePin(Request $request)
    {
        $name = (string) $request->input('name', '');
        $pin = (string) $request->input('pin', '');
        $sessionName = (string) $request->session()->get('reset_name', '');
        $sessionPin = (string) $request->session()->get('reset_pin', '');

        if ($sessionName === '' || $sessionPin === '' || ! hash_equals($sessionName, $name) || ! hash_equals($sessionPin, $pin)) {
            return response(
                'Invalid Pincode. Be sure to use the same browser you requested from.',
                200
            );
        }

        $request->session()->put('reset_valid', true);

        return response('Pincode accepted', 200);
    }

    public function changePassword(Request $request)
    {
        if (! $request->session()->get('reset_valid') || ! $request->session()->get('reset_name')) {
            abort(403);
        }

        $validated = $request->validate([
            'password' => 'required|string|min:8|confirmed',
        ]);

        User::where('name', $request->session()->get('reset_name'))
            ->update(['password' => Hash::make($validated['password'])]);

        $request->session()->forget(['reset_name', 'reset_pin', 'reset_valid']);

        return redirect()->route('login')
            ->with('login_status', 'Password changed. Sign in with your new password.');
    }

    public function logout(Request $request)
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('login');
    }
}
