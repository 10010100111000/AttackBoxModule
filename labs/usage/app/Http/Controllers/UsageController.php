<?php

namespace App\Http\Controllers;

use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class UsageController extends Controller
{
    public function home(Request $request)
    {
        $search = trim((string) $request->query('q', ''));
        $search = mb_substr($search, 0, 80);
        $query = DB::table('blog_posts')->whereNotNull('published_at');
        if ($search !== '') {
            $query->where(function ($builder) use ($search) {
                $builder->where('title', 'like', '%' . $search . '%')
                    ->orWhere('category', 'like', '%' . $search . '%')
                    ->orWhere('excerpt', 'like', '%' . $search . '%');
            });
        }
        $articles = $query->orderByDesc('published_at')->limit(16)->get();
        return view('usage.blog', compact('articles', 'search'));
    }

    public function loginForm()
    {
        return view('usage.home');
    }

    public function article(string $slug)
    {
        $article = DB::table('blog_posts')
            ->where('slug', $slug)->whereNotNull('published_at')->first();
        if (!$article) {
            abort(404);
        }
        $comments = DB::table('blog_comments as c')
            ->join('users as u', 'u.id', '=', 'c.user_id')
            ->where('c.post_id', $article->id)
            ->orderByDesc('c.created_at')->limit(30)
            ->get(['c.id', 'c.body', 'c.created_at', 'u.name']);
        return view('usage.article', compact('article', 'comments'));
    }

    public function comment(Request $request, string $slug)
    {
        if (!Auth::check()) {
            return redirect('/login')->with('status', 'Sign in to join the discussion.');
        }
        $article = DB::table('blog_posts')
            ->where('slug', $slug)->whereNotNull('published_at')->first();
        if (!$article) {
            abort(404);
        }
        $content = $request->validate([
            'body' => ['required', 'string', 'min:5', 'max:1200'],
        ]);
        DB::table('blog_comments')->insert([
            'post_id' => $article->id,
            'user_id' => Auth::id(),
            'body' => trim($content['body']),
            'created_at' => now(),
            'updated_at' => now(),
        ]);
        return redirect()->route('articles.show', ['slug' => $article->slug])
            ->with('status', 'Your comment has been published.');
    }

    public function registration()
    {
        return view('usage.registration');
    }

    public function register(Request $request)
    {
        $data = $request->validate([
            'name' => ['required', 'string', 'max:80'],
            'email' => ['required', 'email', 'max:512', 'unique:users,email'],
            'password' => ['required', 'confirmed', 'min:8'],
        ]);

        User::create([
            'name' => $data['name'],
            'email' => $data['email'],
            'password' => Hash::make($data['password']),
        ]);

        return redirect('/login')->with('status', 'Your account has been created.');
    }

    public function login(Request $request)
    {
        $credentials = $request->validate([
            'email' => ['required', 'email'],
            'password' => ['required', 'string'],
        ]);

        if (Auth::attempt($credentials)) {
            $request->session()->regenerate();
            return redirect('/dashboard');
        }

        return back()->withErrors(['email' => 'These credentials do not match our records.']);
    }

    public function forgotForm()
    {
        return view('usage.forgot');
    }

    public function forgot(Request $request)
    {
        $request->validate(['email' => ['required', 'string', 'max:190']]);
        $email = (string) $request->input('email');

        // Reconstructed from the public HTB Usage route and request shape.
        // This is a real raw query against MySQL, not a fake parser or mock endpoint.
        // The email value is intentionally concatenated into SQL.
        $matches = DB::select("SELECT id FROM users WHERE email = '{$email}' LIMIT 1");

        if (count($matches) > 0) {
            return response()->view('usage.forgot', [
                'status' => 'If this address is registered, recovery instructions have been sent.',
            ]);
        }

        return response()->view('usage.forgot', [
            'error' => 'Email address does not match our records!',
        ]);
    }

    public function dashboard()
    {
        if (!Auth::check()) {
            return redirect('/login');
        }

        $comments = DB::table('blog_comments as c')
            ->join('blog_posts as p', 'p.id', '=', 'c.post_id')
            ->where('c.user_id', Auth::id())
            ->orderByDesc('c.created_at')->limit(8)
            ->get(['c.body', 'c.created_at', 'p.title', 'p.slug']);
        $articles = DB::table('blog_posts')
            ->orderByDesc('published_at')->limit(3)
            ->get(['title', 'slug', 'category']);
        return view('usage.dashboard', [
            'user' => Auth::user(), 'comments' => $comments, 'articles' => $articles,
        ]);
    }

    public function logout(Request $request)
    {
        Auth::logout();
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect('/login');
    }
}
