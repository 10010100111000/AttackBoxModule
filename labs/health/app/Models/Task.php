<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Concerns\HasUuids;
use Illuminate\Database\Eloquent\Model;

class Task extends Model
{
    use HasUuids;

    protected $fillable = ['webhookUrl', 'monitoredUrl', 'frequency', 'onlyError'];
    protected $casts = ['onlyError' => 'boolean'];
    public $incrementing = false;
    protected $keyType = 'string';
}
