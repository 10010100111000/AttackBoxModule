<?php

namespace App\Http\Controllers;

use App\Models\User;

class DashboardController extends Controller
{
    public function index()
    {
        $players = User::whereIn('id', config('altered.visible_player_ids'))
            ->orderBy('id')
            ->get();

        return view('dashboard', compact('players'));
    }
}
