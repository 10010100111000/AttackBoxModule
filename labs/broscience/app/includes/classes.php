<?php
interface AvatarInterface {}
class Avatar implements AvatarInterface {
  public $source;
  public $destination;
  public function __construct($source = '', $destination = '') {
    $this->source = $source; $this->destination = $destination;
  }
  public function save() {
    $data = file_get_contents($this->source);
    if ($data !== false) { file_put_contents($this->destination, $data); }
  }
}
class UserPreferences {
  public $avatar;
  public function __wakeup() {
    if ($this->avatar instanceof AvatarInterface) { $this->avatar->save(); }
  }
}
