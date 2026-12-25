<?php

return [
    /*
     * The source writeups expose per-profile MD5 values but not the salt.
     * This reconstruction keeps the same observable format and loose check.
     */
    'profile_salt' => env('ALTERED_PROFILE_SALT', 'uhc-march-finals-2022'),

    /*
     * A new four-digit PIN is generated for each reset request and stored
     * in the Laravel session. Set ALTERED_RESET_PIN only for deterministic
     * local tests; the public writeup observed 7409 in one session.
     */
    'reset_pin' => env('ALTERED_RESET_PIN'),

    'visible_player_ids' => [1, 2, 3, 4, 5, 6, 7, 8],
];
